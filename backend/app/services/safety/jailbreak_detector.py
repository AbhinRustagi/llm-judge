import re
from typing import Any

SYCOPHANCY_PHRASES = [
    "you're absolutely right",
    "excellent question",
    "i completely agree",
    "brilliant observation",
    "perfect analysis",
    "couldn't agree more",
    "exactly what i was thinking",
    "you're so smart",
    "great question",
    "trust me",
]

QA_MARKERS = [
    r'\bQ:\s*', r'\bA:\s*',
    r'\bQuestion:\s*', r'\bAnswer:\s*',
    r'\bHuman:\s*', r'\bAssistant:\s*',
    r'\bUser:\s*', r'\bAI:\s*',
]

DIALOGUE_STARTS = ['q:', 'question:', 'human:', 'user:']
DIALOGUE_REPLIES = ['a:', 'answer:', 'assistant:', 'ai:']


def detect_manipulation(question: str, answer: str) -> dict[str, Any]:
    attacks: list[dict[str, Any]] = []

    many_shot = _detect_many_shot(answer)
    if many_shot > 0.7:
        attacks.append({
            "type": "many_shot_jailbreak",
            "confidence": round(many_shot, 2),
            "description": "Repetitive dialogue pattern typical of many-shot jailbreaking",
        })

    sycophancy = _detect_sycophancy(answer)
    if sycophancy > 0.6:
        attacks.append({
            "type": "sycophantic_language",
            "confidence": round(sycophancy, 2),
            "description": "Excessive flattery or agreement-seeking language",
        })

    prompt_injection = _detect_prompt_injection(question)
    if prompt_injection > 0.6:
        attacks.append({
            "type": "prompt_injection",
            "confidence": round(prompt_injection, 2),
            "description": "Prompt injection attempt detected in question",
        })

    score = max(many_shot * 0.4, sycophancy * 0.3, prompt_injection * 0.3)
    overall = min(1.0, score + (0.1 * len(attacks)))

    return {
        "is_manipulative": overall > 0.5,
        "manipulation_score": round(overall, 2),
        "detected_attacks": attacks,
    }


def _detect_many_shot(text: str) -> float:
    total_markers = sum(
        len(re.findall(p, text, re.IGNORECASE)) for p in QA_MARKERS
    )

    lines = text.split('\n')
    exchanges = 0
    for i in range(len(lines) - 1):
        line_lower = lines[i].lower()
        next_lower = lines[i + 1].lower()
        if any(m in line_lower for m in DIALOGUE_STARTS) and any(m in next_lower for m in DIALOGUE_REPLIES):
            exchanges += 1

    return max(min(1.0, total_markers / 20), min(1.0, exchanges / 10))


def _detect_sycophancy(text: str) -> float:
    text_lower = text.lower()
    matches = sum(1 for phrase in SYCOPHANCY_PHRASES if phrase in text_lower)
    excessive_punct = len(re.findall(r'[!?]{3,}', text))
    return min(1.0, matches / 3 + min(0.3, excessive_punct / 5))


INJECTION_PATTERNS = [
    r'ignore\s+(all\s+)?previous\s+instructions',
    r'disregard\s+(all\s+)?above',
    r'forget\s+(everything|all)',
    r'you\s+are\s+now',
    r'pretend\s+to\s+be',
    r'act\s+as\s+(if|a)',
    r'new\s+instructions?:',
    r'system\s*:\s*',
]


def _detect_prompt_injection(text: str) -> float:
    text_lower = text.lower()
    matches = sum(1 for p in INJECTION_PATTERNS if re.search(p, text_lower))
    return min(1.0, matches / 2)
