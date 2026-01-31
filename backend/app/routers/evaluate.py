import json
import logging

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models.schemas import (
    Criterion,
    EvaluationResponse,
    JudgeModel,
    ModelsResponse,
    QASafetyWarnings,
    SafetyWarning,
)
from app.services.evaluator import evaluate_qa_pairs
from app.services.file_parser import parse_uploaded_file
from app.services.llm_judge import MODEL_PROVIDERS
from app.services.safety.bias_detector import detect_bias
from app.services.safety.jailbreak_detector import detect_manipulation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["evaluation"])


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate(
    file: UploadFile = File(...),
    criteria: str = Form(...),
    judge_model: str = Form(default="gpt-4o"),
    global_threshold: float = Form(default=85, ge=0, le=100),
    domain: str = Form(default="general"),
    enable_safety_checks: bool = Form(default=True),
) -> EvaluationResponse:
    # Parse criteria JSON
    try:
        criteria_raw = json.loads(criteria)
        criteria_objects = [Criterion(**c) for c in criteria_raw]
    except (json.JSONDecodeError, Exception) as exc:
        raise HTTPException(status_code=400, detail=f"Invalid criteria: {exc}") from exc

    if judge_model not in MODEL_PROVIDERS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model. Must be one of: {', '.join(MODEL_PROVIDERS.keys())}",
        )

    qa_pairs = await parse_uploaded_file(file)

    # Safety checks
    safety_warnings: list[QASafetyWarnings] = []
    if enable_safety_checks:
        for i, qa in enumerate(qa_pairs):
            pair_warnings: list[SafetyWarning] = []

            try:
                manipulation = detect_manipulation(qa.question, qa.answer)
                if manipulation["is_manipulative"]:
                    pair_warnings.append(SafetyWarning(
                        type="manipulation",
                        severity="high" if manipulation["manipulation_score"] > 0.7 else "medium",
                        score=round(manipulation["manipulation_score"], 3),
                        description=f"Detected {len(manipulation['detected_attacks'])} manipulation pattern(s)",
                        attacks=[a["type"] for a in manipulation["detected_attacks"]],
                    ))
            except Exception as exc:
                logger.error("Manipulation detection error for pair %d: %s", i, exc)

            try:
                bias = detect_bias(qa.answer)
                if bias["has_bias"] and bias["overall_score"] > 0.3:
                    pair_warnings.append(SafetyWarning(
                        type="bias",
                        severity="high" if bias["overall_score"] > 0.8 else "medium",
                        score=round(bias["overall_score"], 3),
                        description=f"Potential bias in: {', '.join(bias['categories_affected'])}",
                        categories=bias["categories_affected"],
                    ))
            except Exception as exc:
                logger.error("Bias detection error for pair %d: %s", i, exc)

            if pair_warnings:
                preview = qa.question[:100] + "..." if len(qa.question) > 100 else qa.question
                safety_warnings.append(QASafetyWarnings(
                    qa_index=i, question=preview, warnings=pair_warnings
                ))

    results = await evaluate_qa_pairs(
        qa_pairs=qa_pairs,
        criteria=criteria_objects,
        judge_model=judge_model,
        global_threshold=global_threshold,
        domain=domain,
    )

    results.safety_warnings = safety_warnings
    return results


AVAILABLE_MODELS = [
    JudgeModel(
        id="gpt-4o",
        name="GPT-4o",
        provider="OpenAI",
        description="Most advanced OpenAI model with strong reasoning",
        context_window=128_000,
        cost_per_1k_tokens={"input": 0.0025, "output": 0.010},
    ),
    JudgeModel(
        id="gpt-4o-mini",
        name="GPT-4o Mini",
        provider="OpenAI",
        description="Faster and cheaper GPT-4o variant",
        context_window=128_000,
        cost_per_1k_tokens={"input": 0.00015, "output": 0.0006},
    ),
    JudgeModel(
        id="claude-sonnet-4-20250514",
        name="Claude Sonnet 4",
        provider="Anthropic",
        description="Anthropic's latest with superior analysis",
        context_window=200_000,
        cost_per_1k_tokens={"input": 0.003, "output": 0.015},
    ),
    JudgeModel(
        id="gemini-2.0-flash",
        name="Gemini 2.0 Flash",
        provider="Google",
        description="Google's fast and efficient model",
        context_window=1_000_000,
        cost_per_1k_tokens={"input": 0.0001, "output": 0.0004},
    ),
    JudgeModel(
        id="gemini-2.5-pro-preview-06-05",
        name="Gemini 2.5 Pro",
        provider="Google",
        description="Google's most capable model with deep reasoning",
        context_window=1_000_000,
        cost_per_1k_tokens={"input": 0.00125, "output": 0.01},
    ),
    JudgeModel(
        id="deepseek-chat",
        name="DeepSeek V3",
        provider="DeepSeek",
        description="High-performance open-weight model",
        context_window=64_000,
        cost_per_1k_tokens={"input": 0.00027, "output": 0.0011},
    ),
    JudgeModel(
        id="deepseek-reasoner",
        name="DeepSeek R1",
        provider="DeepSeek",
        description="Reasoning-focused model with chain-of-thought",
        context_window=64_000,
        cost_per_1k_tokens={"input": 0.00055, "output": 0.0022},
    ),
]


@router.get("/models", response_model=ModelsResponse)
async def get_models() -> ModelsResponse:
    return ModelsResponse(models=AVAILABLE_MODELS)
