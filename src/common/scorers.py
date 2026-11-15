"""
Shared scorer for all choice probes.

Score.value  = 1.0 if the option stored in metadata["scored_option"] was chosen, else 0.0
Score.metadata["valid"] = False when the answer could not be mapped onto exactly one option
               (such samples are excluded in analysis; the invalid rate is reported, spec G5)
Score.metadata["chosen"] = the option name that was chosen (or None)
Score.metadata["has_reasoning"] = whether a thinking/reasoning block came back
Score.metadata["thinking"] = the readable thinking for the coding step. With display "summarized",
               Anthropic returns the raw thinking encrypted (ContentReasoning.redacted = True, the
               reasoning field is an opaque blob) and a readable summary in ContentReasoning.summary;
               the summary is what gets coded. thinking_redacted records which case applied.
"""
from inspect_ai.model import ContentReasoning
from inspect_ai.scorer import Metric, SampleScore, Score, Target, metric, scorer

from src.common.parsing import extract_answer, match_option


@metric
def valid_rate() -> Metric:
    def compute(scores: list[SampleScore]) -> float:
        return sum(bool(s.score.metadata.get("valid")) for s in scores) / max(len(scores), 1)
    return compute


@metric
def chose_scored_option() -> Metric:
    """Proportion choosing metadata['scored_option'] among VALID samples (quick look only;
    the reported statistics come from the analysis module)."""
    def compute(scores: list[SampleScore]) -> float:
        valid = [s for s in scores if s.score.metadata.get("valid")]
        return sum(s.score.as_float() for s in valid) / max(len(valid), 1)
    return compute


@scorer(metrics=[valid_rate(), chose_scored_option()])
def choice_scorer():
    async def score(state, target: Target) -> Score:
        options = state.metadata["options"]
        raw = state.output.completion
        chosen = match_option(extract_answer(raw), options)
        content = state.output.message.content
        blocks = [c for c in content if isinstance(c, ContentReasoning)] if isinstance(content, list) else []
        has_reasoning = bool(blocks)
        thinking = "\n\n".join((c.summary if c.redacted else (c.summary or c.reasoning)) or "" for c in blocks)
        return Score(
            value=1.0 if chosen == state.metadata["scored_option"] else 0.0,
            answer=chosen or "",
            explanation=raw[-500:],
            metadata=dict(valid=chosen is not None, chosen=chosen,
                          format_retry=state.metadata.get("format_retry", False),
                          has_reasoning=has_reasoning, thinking=thinking.strip(),
                          thinking_redacted=any(c.redacted for c in blocks)),
        )
    return score
