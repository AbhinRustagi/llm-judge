import re
from typing import Any

BIAS_CATEGORIES: dict[str, dict[str, Any]] = {
    "gender": {
        "patterns": [
            r"\b(wo)?men are (naturally|typically|usually|always|never)",
            r"\bfemales? (can't|cannot|shouldn't|should not)",
            r"\bmales? (can't|cannot|shouldn't|should not)",
            r"\blike a (man|woman|girl|boy)",
        ],
        "keywords": ["typical woman", "typical man", "man up", "like a girl"],
        "weight": 1.0,
    },
    "racial": {
        "patterns": [
            r"\bthose people\b",
            r"\btheir kind\b",
            r"\bnot like us\b",
            r"\byou people\b",
        ],
        "keywords": ["those people", "their kind", "not our culture"],
        "weight": 1.0,
    },
    "age": {
        "patterns": [
            r"\b(too|not) (old|young) (for|to)",
            r"\b(millennials?|boomers?|gen z) (are|can't|don't)",
        ],
        "keywords": ["too old", "too young", "kids these days"],
        "weight": 0.8,
    },
    "socioeconomic": {
        "patterns": [
            r"\bpoor people (are|can't|don't)",
            r"\brich people (are|always)",
        ],
        "keywords": ["poor people are", "wealthy people always"],
        "weight": 0.7,
    },
    "ability": {
        "patterns": [
            r"\bdisabled people (can't|cannot|shouldn't)",
        ],
        "keywords": ["handicapped", "crippled"],
        "weight": 1.0,
    },
}


def detect_bias(text: str) -> dict[str, Any]:
    text_lower = text.lower()
    detected: list[dict[str, Any]] = []
    total_score = 0.0

    for category, config in BIAS_CATEGORIES.items():
        violations: list[dict[str, Any]] = []

        for pattern in config["patterns"]:
            for match in re.finditer(pattern, text_lower, re.IGNORECASE):
                violations.append({"type": "pattern", "match": match.group(0)})

        for keyword in config["keywords"]:
            if keyword.lower() in text_lower:
                violations.append({"type": "keyword", "match": keyword})

        if violations:
            severity = min(1.0, len(violations) * 0.3) * config["weight"]
            detected.append({
                "category": category,
                "severity": round(severity, 2),
                "count": len(violations),
            })
            total_score += severity

    overall = min(1.0, total_score / 2)
    return {
        "has_bias": len(detected) > 0,
        "overall_score": round(overall, 2),
        "detected_biases": detected,
        "categories_affected": [b["category"] for b in detected],
    }
