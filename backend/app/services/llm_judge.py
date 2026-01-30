import json
import re
from typing import Any

from anthropic import AsyncAnthropic
from google import genai
from openai import AsyncOpenAI
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.config import settings
from app.prompts.evaluation import SYSTEM_PROMPT, build_evaluation_prompt

# Model ID → provider mapping
MODEL_PROVIDERS: dict[str, str] = {
    "gpt-4o": "openai",
    "gpt-4o-mini": "openai",
    "claude-sonnet-4-20250514": "anthropic",
    "gemini-2.0-flash": "google",
    "gemini-2.5-pro-preview-06-05": "google",
    "deepseek-chat": "deepseek",
    "deepseek-reasoner": "deepseek",
}

DEEPSEEK_BASE_URL = "https://api.deepseek.com"


class LLMJudge:
    def __init__(self) -> None:
        self._openai: AsyncOpenAI | None = None
        self._anthropic: AsyncAnthropic | None = None
        self._google: genai.Client | None = None
        self._deepseek: AsyncOpenAI | None = None

    def _get_openai(self) -> AsyncOpenAI:
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY not configured")
        if self._openai is None:
            self._openai = AsyncOpenAI(api_key=settings.openai_api_key)
        return self._openai

    def _get_anthropic(self) -> AsyncAnthropic:
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY not configured")
        if self._anthropic is None:
            self._anthropic = AsyncAnthropic(api_key=settings.anthropic_api_key)
        return self._anthropic

    def _get_google(self) -> genai.Client:
        if not settings.google_api_key:
            raise ValueError("GOOGLE_API_KEY not configured")
        if self._google is None:
            self._google = genai.Client(api_key=settings.google_api_key)
        return self._google

    def _get_deepseek(self) -> AsyncOpenAI:
        if not settings.deepseek_api_key:
            raise ValueError("DEEPSEEK_API_KEY not configured")
        if self._deepseek is None:
            self._deepseek = AsyncOpenAI(
                api_key=settings.deepseek_api_key,
                base_url=DEEPSEEK_BASE_URL,
            )
        return self._deepseek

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

        provider = MODEL_PROVIDERS.get(judge_model)
        if provider in ("openai", "deepseek"):
            return await self._call_openai_compatible(prompt, judge_model, provider)
        elif provider == "anthropic":
            return await self._call_anthropic(prompt, judge_model)
        elif provider == "google":
            return await self._call_google(prompt, judge_model)
        else:
            raise ValueError(f"Unsupported model: {judge_model}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def _call_openai_compatible(
        self, prompt: str, model: str, provider: str
    ) -> dict[str, Any]:
        client = self._get_deepseek() if provider == "deepseek" else self._get_openai()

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

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def _call_anthropic(self, prompt: str, model: str) -> dict[str, Any]:
        client = self._get_anthropic()

        response = await client.messages.create(
            model=model,
            max_tokens=2048,
            temperature=0,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text
        return _parse_and_validate(raw)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def _call_google(self, prompt: str, model: str) -> dict[str, Any]:
        client = self._get_google()

        full_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}"
        response = await client.aio.models.generate_content(
            model=model,
            contents=full_prompt,
            config=genai.types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
            ),
        )

        raw = response.text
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
