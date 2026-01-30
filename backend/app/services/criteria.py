from fastapi import HTTPException

from app.models.schemas import Criterion


def validate_criteria(criteria: list[Criterion]) -> None:
    if not criteria:
        raise HTTPException(status_code=400, detail="At least one criterion is required")

    names = [c.name for c in criteria]
    if len(names) != len(set(names)):
        raise HTTPException(status_code=400, detail="Duplicate criterion names found")

    total_weight = sum(c.weight for c in criteria)
    if abs(total_weight - 100) > 0.01:
        raise HTTPException(
            status_code=400,
            detail=f"Criteria weights must sum to 100, got {total_weight:.2f}",
        )

    for criterion in criteria:
        if not criterion.name.strip():
            raise HTTPException(status_code=400, detail="Criterion name cannot be empty")
        if criterion.weight <= 0:
            raise HTTPException(
                status_code=400,
                detail=f"Criterion '{criterion.name}' has invalid weight: {criterion.weight}",
            )


def calculate_weighted_score(scores: dict[str, float], criteria: list[Criterion]) -> float:
    weighted_sum = sum(
        scores[c.name] * c.weight for c in criteria if c.name in scores
    )
    total_weight = sum(c.weight for c in criteria if c.name in scores)
    return weighted_sum / total_weight if total_weight else 0.0


def check_hard_minimums(
    scores: dict[str, float], criteria: list[Criterion]
) -> tuple[bool, list[str]]:
    failed = [c.name for c in criteria if c.name in scores and scores[c.name] < c.hard_min]
    return len(failed) == 0, failed
