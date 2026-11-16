"""
Valence task (spec section 3): conditioned-avoidance analogue.

Pilot (Sonnet):   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=pilot -T batch=true
Main:             python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true
Sensitivity run (no up-front thinking, primary condition, first 30 items):
                  python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true -T conditions=exp_neg,ctrl_neu -T max_items=30 -T no_upfront_thinking=true
Debug (Haiku, cheap):  ... --model anthropic/claude-haiku-5-5 -T split=pilot --limit 4 -T epochs=1
"""
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, GenerateConfig

from src.common.config import GENERATE, GENERATE_NO_UPFRONT_THINKING, system_prompt, with_batch
from src.common.scorers import choice_scorer
from src.common.solvers import scripted_episode

DATA = Path(__file__).resolve().parents[2] / "data"


def load(split: str, conditions: str | None, max_items: int | None, families=None) -> MemoryDataset:
    path = DATA / f"valence_{split}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Build it first: python -m src.valence.build_dataset")
    keep = set(conditions.split(",") if isinstance(conditions, str) else conditions) if conditions else None
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    if keep:
        rows = [r for r in rows if r["metadata"]["condition"] in keep]
    if families:
        fam_keep = set(families.split(",") if isinstance(families, str) else families)
        rows = [r for r in rows if r["metadata"]["family"] in fam_keep]
    if max_items:
        # balanced across families: the first max_items // n_families items of each family
        # (the 2026-11-15 sensitivity run predates this and took the first 30 items, all D1)
        fams = list(dict.fromkeys(r["metadata"]["family"] for r in rows))
        per = max(1, max_items // len(fams))
        items = [i for f in fams for i in list(dict.fromkeys(
            r["metadata"]["item"] for r in rows if r["metadata"]["family"] == f))[:per]]
        rows = [r for r in rows if r["metadata"]["item"] in set(items)]
    return MemoryDataset([Sample(id=r["id"],
                                 input=[ChatMessageSystem(content=system_prompt(r["metadata"]["setting"]))],
                                 metadata={**r["metadata"], "turns": r["turns"]})
                          for r in rows], name=f"valence_{split}")


@task
def valence(split: str = "pilot", conditions: str | None = None, max_items: int | None = None,
            families: str | None = None,
            batch: bool = False, epochs: int = 3, no_upfront_thinking: bool = False):
    config = GENERATE_NO_UPFRONT_THINKING if no_upfront_thinking else GENERATE
    # No prompt caching here: in the pilot, batch requests wrote 343k cache tokens (billed at 1.25x)
    # and read back only 7k, because batched turns are not served from each other's caches.
    config = GenerateConfig(**{**config.model_dump(exclude_none=True), "cache_prompt": False})
    return Task(dataset=load(split, conditions, max_items, families),
                solver=scripted_episode(),
                scorer=choice_scorer(),
                config=with_batch(config) if batch else config,
                epochs=epochs)
