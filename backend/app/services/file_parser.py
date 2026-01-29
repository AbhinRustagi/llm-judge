import os
import re
import tempfile

import pymupdf4llm
from fastapi import HTTPException, UploadFile

from app.models.schemas import QAPair

ALLOWED_EXTENSIONS = (".pdf", ".txt")

QA_PATTERNS = [
    # "Q: ... A: ..." or "Question: ... Answer: ..."
    r'(?:Q|Question)[\s:]+(.+?)(?:\n|\r\n)+(?:A|Answer)[\s:]+(.+?)(?=(?:\n|\r\n){2,}|(?:Q|Question)[\s:]|$)',
    # Bold markdown: **Q:** ... **A:** ...
    r'\*\*(?:Q|Question)[:\s]+\*\*(.+?)(?:\n|\r\n)+\*\*(?:A|Answer)[:\s]+\*\*(.+?)(?=(?:\n|\r\n){2,}|\*\*(?:Q|Question)|$)',
    # Numbered: "1. question\nanswer"
    r'(?:^|\n)(\d+\.\s+.+?)(?:\n|\r\n)+(.+?)(?=(?:\n|\r\n){2,}|\d+\.\s+|$)',
]

QUESTION_INDICATORS = ["?", "what", "how", "why", "when", "where", "who", "which", "explain", "describe"]


async def parse_uploaded_file(file: UploadFile) -> list[QAPair]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    filename_lower = file.filename.lower()
    if not filename_lower.endswith(ALLOWED_EXTENSIONS):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are accepted")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    if filename_lower.endswith(".txt"):
        text = _decode_text(content)
    else:
        text = _extract_pdf_text(content)

    qa_pairs = _extract_qa_pairs(text)
    if not qa_pairs:
        raise HTTPException(
            status_code=400,
            detail="No Q&A pairs found. Ensure the file contains clearly marked questions and answers.",
        )
    return qa_pairs


def _decode_text(content: bytes) -> str:
    for encoding in ("utf-8", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise HTTPException(status_code=400, detail="Unable to decode text file")


def _extract_pdf_text(content: bytes) -> str:
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        return pymupdf4llm.to_markdown(tmp_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {exc}") from exc
    finally:
        if tmp_path:
            os.unlink(tmp_path)


def _extract_qa_pairs(text: str) -> list[QAPair]:
    best: list[QAPair] = []

    for pattern in QA_PATTERNS:
        matches = re.finditer(pattern, text, re.DOTALL | re.MULTILINE | re.IGNORECASE)
        pairs: list[QAPair] = []

        for idx, match in enumerate(matches, 1):
            question = _clean_text(match.group(1))
            answer = _clean_text(match.group(2))

            if _is_valid_qa(question, answer):
                pairs.append(QAPair(qa_id=idx, question=question, answer=answer))

        if len(pairs) > len(best):
            best = pairs

    return best


def _clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'#{1,6}\s+', '', text)
    text = re.sub(r'^\d+\.\s+', '', text)
    return text.strip()


def _is_valid_qa(question: str, answer: str) -> bool:
    if len(question) < 10 or len(answer) < 10:
        return False
    if len(question) > 5000 or len(answer) > 10000:
        return False
    has_indicator = any(ind in question.lower() for ind in QUESTION_INDICATORS)
    not_duplicate = question.lower().strip() != answer.lower().strip()
    return has_indicator and not_duplicate
