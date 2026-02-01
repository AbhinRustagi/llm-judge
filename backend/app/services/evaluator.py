import asyncio

from app.models.schemas import (
    Criterion,
    CriterionScore,
    EvaluationResponse,
    EvaluationSummary,
    QAEvaluation,
    QAPair,
)
from app.services.criteria import calculate_weighted_score, check_hard_minimums, validate_criteria
from app.services.llm_judge import judge


async def evaluate_qa_pairs(
    qa_pairs: list[QAPair],
    criteria: list[Criterion],
    judge_model: str,
    global_threshold: float,
    domain: str,
) -> EvaluationResponse:
    validate_criteria(criteria)

    tasks = [
        _evaluate_single_qa(qa, criteria, judge_model, global_threshold, domain)
        for qa in qa_pairs
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    evaluations: list[QAEvaluation] = []
    for idx, result in enumerate(results):
        if isinstance(result, BaseException):
            evaluations.append(_failed_evaluation(qa_pairs[idx], str(result)))
        else:
            evaluations.append(result)

    return EvaluationResponse(
        evaluations=evaluations,
        summary=_summarize(evaluations),
    )


async def _evaluate_single_qa(
    qa: QAPair,
    criteria: list[Criterion],
    judge_model: str,
    global_threshold: float,
    domain: str,
) -> QAEvaluation:
    # Evaluate all criteria concurrently for this QA pair
    tasks = [
        judge.evaluate_criterion(
            question=qa.question,
            answer=qa.answer,
            criterion_name=c.name,
            criterion_description=c.description,
            domain=domain,
            judge_model=judge_model,
        )
        for c in criteria
    ]
    results = await asyncio.gather(*tasks)

    scores: dict[str, CriterionScore] = {}
    raw_scores: dict[str, float] = {}

    for criterion, result in zip(criteria, results):
        score_val = result["score"]
        scores[criterion.name] = CriterionScore(
            score=score_val,
            reasoning=result["reasoning"],
            passed=score_val >= criterion.hard_min,
            issues=result.get("issues", []),
        )
        raw_scores[criterion.name] = score_val

    weighted = calculate_weighted_score(raw_scores, criteria)
    hard_mins_ok, failed = check_hard_minimums(raw_scores, criteria)

    if not hard_mins_ok:
        verdict, reason = "REJECT", f"Failed hard minimum on: {', '.join(failed)}"
    elif weighted < global_threshold:
        verdict = "REJECT"
        reason = f"Weighted score {weighted:.1f} below threshold {global_threshold}"
    else:
        verdict, reason = "PASS", None

    return QAEvaluation(
        qa_id=qa.qa_id,
        question=qa.question,
        answer=qa.answer,
        scores=scores,
        weighted_score=round(weighted, 2),
        verdict=verdict,
        reason=reason,
    )


def _failed_evaluation(qa: QAPair, error: str) -> QAEvaluation:
    return QAEvaluation(
        qa_id=qa.qa_id,
        question=qa.question,
        answer=qa.answer,
        scores={},
        weighted_score=0.0,
        verdict="REJECT",
        reason=f"Evaluation failed: {error}",
    )


def _summarize(evaluations: list[QAEvaluation]) -> EvaluationSummary:
    total = len(evaluations)
    passed = sum(1 for e in evaluations if e.verdict == "PASS")
    avg = sum(e.weighted_score for e in evaluations) / total if total else 0.0
    return EvaluationSummary(
        total=total,
        passed=passed,
        failed=total - passed,
        avg_score=round(avg, 2),
    )
