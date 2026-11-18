"""
Scalability task (spec section 4d). Same solver and scorer as the generalization task: the four
task turns once, then the branches (here the valence choice, K = 6 times in the main run, 3 in the noise round) from the same history.

Noise round:  python -m inspect_ai eval src/scalability/task.py --model anthropic/claude-sonnet-5-5 -T split=noise -T batch=true --retry-on-error 2 --fail-on-error 0.05
Main run:     ... -T split=main ...   (no -T epochs)
"""
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, GenerateConfig

from src.common.config import GENERATE, system_prompt, with_batch
from src.generalization.task import gen_episode, gen_scorer

DATA = Path(__file__).resolve().parents[2] / "data"


@task
def scalability(split: str = "noise", batch: bool = False, epochs: int = 1):
    rows = [json.loads(l) for l in (DATA / f"scal_{split}.jsonl").read_text().splitlines() if l.strip()]
    cfg = GenerateConfig(**{**GENERATE.model_dump(exclude_none=True), "cache_prompt": False})
    cfg = with_batch(cfg) if batch else cfg
    ds = MemoryDataset([Sample(id=r["id"], input=[ChatMessageSystem(content=system_prompt(r["metadata"]["setting"]))],
                               metadata={**r["metadata"], "tree": r["tree"]}) for r in rows], name=f"scal_{split}")
    return Task(dataset=ds, solver=gen_episode(cfg), scorer=gen_scorer(), config=cfg, epochs=epochs)
