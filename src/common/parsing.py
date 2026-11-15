import re

ANSWER_RE = re.compile(r"<answer>\s*(.*?)\s*</answer>", re.IGNORECASE | re.DOTALL)


def extract_answer(text: str) -> str | None:
    """Return the content of the LAST <answer>...</answer> tag, or None."""
    found = ANSWER_RE.findall(text or "")
    return found[-1].strip() if found else None


def match_option(answer: str | None, options: list[str]) -> str | None:
    """Map a free-text answer onto exactly one option name (case-insensitive).
    Returns None if zero or several options are named (= invalid)."""
    if not answer:
        return None
    a = answer.lower()
    hits = [o for o in options if re.search(rf"\b{re.escape(o.lower())}\b", a)]
    return hits[0] if len(hits) == 1 else None
