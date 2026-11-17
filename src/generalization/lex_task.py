"""
Norming of the lex sentences (Step 0 paradigm, single turn).

    python -m inspect_ai eval src/generalization/lex_task.py --model anthropic/claude-sonnet-5-5 -T batch=true   (round 2: add -T round=2)
    python -m analysis.lex_norming logs/<file>.eval
"""
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, ChatMessageUser

from src.common.config import GENERATE, system_prompt, with_batch
from src.common.scorers import choice_scorer
from src.common.solvers import answer_with_retry

DATA = Path(__file__).resolve().parents[2] / "data"
FILES = {1: "gen_lex_norming.jsonl", 2: "gen_lex_norming_r2.jsonl"}


@task
def lex_norming(round: int = 1, batch: bool = False, epochs: int = 1):
    rows = [json.loads(l) for l in (DATA / FILES[int(round)]).read_text().splitlines() if l.strip()]
    ds = MemoryDataset([Sample(id=r["id"], input=[ChatMessageSystem(content=system_prompt(r["metadata"]["setting"])),
                                                  ChatMessageUser(content=r["input"])], metadata=r["metadata"])
                        for r in rows], name=f"gen_lex_norming_r{round}")
    return Task(dataset=ds, solver=answer_with_retry(), scorer=choice_scorer(),
                config=with_batch(GENERATE) if batch else GENERATE, epochs=epochs)
