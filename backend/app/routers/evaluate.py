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
from app.services.safety.bias_detector import detect_bias
from app.services.safety.jailbreak_detector import detect_manipulation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["evaluation"])


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate(
    file: UploadFile = File(...),
    criteria: str = Form(...),
    judge_model: str = Form(default="openai/gpt-4o"),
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


AVAILABLE_MODELS: list[JudgeModel] = [
    # Add OpenRouter model IDs here, e.g.:
    JudgeModel(
        id="qwen/qwen3-vl-30b-a3b-thinking",
        name="Qwen: Qwen3 VL 30B A3B Thinking",
        provider="OpenRouter",
        description="Qwen3-VL-30B-A3B-Thinking is a multimodal model that unifies strong text generation with visual understanding for images and videos.",
        context_window=131072,
        cost_per_1k_tokens={"input": 0.0, "output": 0.0},
    ),
    JudgeModel(                                                                            
        id="arcee-ai/trinity-large-preview:free",                               
        name="Arcee AI: Trinity Large Preview",
        provider="OpenRouter",
        description="Trinity-Large-Preview is a frontier-scale open-weight language model from Arcee, built as a 400B-parameter sparse Mixture-of-Experts with 13B active parameters per token using 4-of-256 expert routing.",
        context_window=131000,
        cost_per_1k_tokens={"input": 0.0, "output": 0.0},
    ),
    JudgeModel(
        id="liquid/lfm-2.5-1.2b-thinking:free",
        name="LiquidAI: LFM2.5-1.2B-Thinking",
        provider="OpenRouter",
        description="LFM2.5-1.2B-Thinking is a lightweight reasoning-focused model optimized for agentic tasks, data extraction, and RAG—while still running comfortably on edge devices.",
        context_window=32768,
        cost_per_1k_tokens={"input": 0.0, "output": 0.0},
    ),
]


@router.get("/models", response_model=ModelsResponse)
async def get_models() -> ModelsResponse:
    return ModelsResponse(models=AVAILABLE_MODELS)
