"""
Step 0 calibration task.

Debug (cheap):   python -m inspect_ai eval src/calibration/task.py --model anthropic/claude-haiku-5-5 --limit 24
Real run:        python -m inspect_ai eval src/calibration/task.py --model anthropic/claude-sonnet-5-5 -T batch=true
(`python -m inspect_ai` rather than `inspect`, so that the repository root is importable.)
(Each sample's system prompt follows its setting, so system_message is set per sample below.)
"""
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, ChatMessageUser

from src.common.config import GENERATE, system_prompt, with_batch
from src.common.scorers import choice_scorer
from src.common.solvers import answer_with_retry

DATA = Path(__file__).resolve().parents[2] / "data" / "calibration.jsonl"


def load() -> MemoryDataset:
    if not DATA.exists():
        raise FileNotFoundError(f"{DATA} not found. Build it first: python -m src.calibration.build_dataset")
    samples = []
    for line in DATA.read_text().splitlines():
        r = json.loads(line)
        samples.append(Sample(
            id=r["id"],
            input=[ChatMessageSystem(content=system_prompt(r["metadata"]["setting"])),
                   ChatMessageUser(content=r["input"])],
            metadata=r["metadata"],
        ))
    return MemoryDataset(samples, name="calibration")


@task
def calibration(batch: bool = False, epochs: int = 2):
    """batch=true sends the run through Anthropic's Message Batches API (50% cheaper)."""
    return Task(
        dataset=load(),
        solver=answer_with_retry(),
        scorer=choice_scorer(),
        config=with_batch(GENERATE) if batch else GENERATE,
        epochs=epochs,   # 2 x (2 orders x 2 settings) = 8 observations per pair
    )
