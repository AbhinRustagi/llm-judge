from typing import Literal

from pydantic import BaseModel, Field, field_validator


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    api_keys_configured: dict[str, bool]


class Criterion(BaseModel):
    name: str
    weight: float = Field(ge=0, le=100)
    hard_min: float = Field(ge=0, le=100)
    description: str = ""


class QAPair(BaseModel):
    qa_id: int
    question: str
    answer: str


class CriterionScore(BaseModel):
    score: float = Field(ge=0, le=100)
    reasoning: str
    passed: bool
    issues: list[str] | None = None


class QAEvaluation(BaseModel):
    qa_id: int
    question: str
    answer: str
    scores: dict[str, CriterionScore]
    weighted_score: float = Field(ge=0, le=100)
    verdict: Literal["PASS", "REJECT"]
    reason: str | None = None


class EvaluationSummary(BaseModel):
    total: int
    passed: int
    failed: int
    avg_score: float


class SafetyWarning(BaseModel):
    type: str
    severity: str
    score: float
    description: str
    categories: list[str] | None = None
    attacks: list[str] | None = None


class QASafetyWarnings(BaseModel):
    qa_index: int
    question: str
    warnings: list[SafetyWarning]


class EvaluationResponse(BaseModel):
    evaluations: list[QAEvaluation]
    summary: EvaluationSummary
    safety_warnings: list[QASafetyWarnings] = []


class EvaluationRequest(BaseModel):
    criteria: list[Criterion]
    judge_model: str = "openai/gpt-4o"
    global_threshold: float = Field(default=85, ge=0, le=100)
    domain: str = "general"
    enable_safety_checks: bool = True

    @field_validator("criteria")
    @classmethod
    def weights_must_sum_to_100(cls, v: list[Criterion]) -> list[Criterion]:
        if not v:
            raise ValueError("At least one criterion is required")
        total = sum(c.weight for c in v)
        if abs(total - 100) > 0.01:
            raise ValueError(f"Criteria weights must sum to 100, got {total}")
        return v


class JudgeModel(BaseModel):
    id: str
    name: str
    provider: str
    description: str
    context_window: int
    cost_per_1k_tokens: dict[str, float]


class ModelsResponse(BaseModel):
    models: list[JudgeModel]


class CreateTemplateRequest(BaseModel):
    name: str
    domain: str
    description: str = ""
    criteria: list[Criterion]


class TemplateResponse(BaseModel):
    id: str
    name: str
    domain: str
    description: str
    criteria: list[dict | Criterion]
    created_at: str
    updated_at: str


class TemplateListResponse(BaseModel):
    templates: list[TemplateResponse]


class ErrorResponse(BaseModel):
    detail: str
