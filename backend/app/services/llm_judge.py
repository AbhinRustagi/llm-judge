import json
import re
from typing import Any

from openai import AsyncOpenAI
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.config import settings
from app.prompts.evaluation import SYSTEM_PROMPT, build_evaluation_prompt

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


class LLMJudge:
    def __init__(self) -> None:
        self._client: AsyncOpenAI | None = None

    def _get_client(self) -> AsyncOpenAI:
        if not settings.openrouter_api_key:
            raise ValueError("OPENROUTER_API_KEY not configured")
        if self._client is None:
            self._client = AsyncOpenAI(
                api_key=settings.openrouter_api_key,
                base_url=OPENROUTER_BASE_URL,
            )
        return self._client

    async def evaluate_criterion(
        self,
        question: str,
        answer: str,
        criterion_name: str,
        criterion_description: str,
        domain: str,
        judge_model: str,
    ) -> dict[str, Any]:
        prompt = build_evaluation_prompt(
            domain=domain,
            question=question,
            answer=answer,
            criterion_name=criterion_name,
            criterion_description=criterion_description,
        )
        return await self._call(prompt, judge_model)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def _call(self, prompt: str, model: str) -> dict[str, Any]:
        client = self._get_client()

        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )

        raw = response.choices[0].message.content
        return _parse_and_validate(raw)


def _extract_json(text: str) -> str:
    match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
    if match:
        return match.group(1)
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return match.group(0)
    return text


def _parse_and_validate(raw: str | None) -> dict[str, Any]:
    if not raw:
        raise ValueError("Empty response from LLM")

    cleaned = _extract_json(raw)
    result = json.loads(cleaned)

    if "score" not in result:
        raise ValueError("LLM response missing 'score'")
    if "reasoning" not in result:
        raise ValueError("LLM response missing 'reasoning'")

    score = max(0.0, min(100.0, float(result["score"])))
    issues = result.get("issues", [])
    if not isinstance(issues, list):
        issues = []

    return {
        "score": score,
        "reasoning": str(result["reasoning"]),
        "issues": issues,
    }


judge = LLMJudge()
