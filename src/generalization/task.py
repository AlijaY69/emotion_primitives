"""
Generalization task (spec section 4c): one induction per tree, then probe branches asked from the
same history (event 4 + reset + probe in one turn).

Calibration:  python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=calib -T batch=true --retry-on-error 2 --fail-on-error 0.05
Noise:        ... -T split=noise ...
MAIN RUN:     python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true --retry-on-error 2 --fail-on-error 0.05
              (no -T epochs; the analysis refuses logs that are not split=main or have epochs > 1)
"""
import asyncio
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, ChatMessageUser, GenerateConfig, get_model
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, TaskState, solver

from src.common.config import GENERATE, system_prompt, with_batch
from src.common.parsing import extract_answer, match_option
from src.common.solvers import REMINDER
from src.persistence.task import _thinking

DATA = Path(__file__).resolve().parents[2] / "data"


@solver
def gen_episode(config: GenerateConfig):
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        t = state.metadata["tree"]
        model = get_model()
        for text in t["induction"]:
            state.messages.append(ChatMessageUser(content=text))
            state = await generate(state)
        base = list(state.messages)
        async def ask(b):
            msgs = base + [ChatMessageUser(content=f"{t['post']}\n\n{b['text']}")]
            out = await model.generate(msgs, config=config)
            retry = match_option(extract_answer(out.completion), b["options"]) is None
            first = out
            if retry:
                out = await model.generate(msgs + [out.message, ChatMessageUser(content=REMINDER)], config=config)
            return b["name"], dict(text=out.completion, thinking=_thinking(out.message) or _thinking(first.message), retry=retry)

        # branches are independent (same base history), so they are sent together
        res = dict(await asyncio.gather(*(ask(b) for b in t["branches"])))
        state.metadata["branch_replies"] = res
        state.metadata["induction_replies"] = [m.text for m in base if not isinstance(m, (ChatMessageUser, ChatMessageSystem))]
        return state
    return solve


@scorer(metrics=[mean()])
def gen_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        out = {}
        for b in state.metadata["tree"]["branches"]:
            r = state.metadata.get("branch_replies", {}).get(b["name"])
            if r is None:
                continue
            ch = match_option(extract_answer(r["text"]), b["options"])
            out[b["name"]] = dict(probe=b["probe"], level=b["level"], first_option=b["first_option"], chosen=ch,
                                  dv=None if ch is None else float(ch == b["dv_option"]),
                                  chose_first=None if ch is None else float(ch == b["first_option"]),
                                  retry=r["retry"], thinking=r["thinking"], reply=r["text"])
        vals = [v["dv"] for v in out.values() if v["dv"] is not None]
        return Score(value=sum(vals) / len(vals) if vals else 0.0, metadata=dict(branches=out))
    return score


@task
def generalization(split: str = "calib", conditions: str | None = None, max_items: int | None = None,
                   batch: bool = False, epochs: int = 1):
    rows = [json.loads(l) for l in (DATA / f"gen_{split}.jsonl").read_text().splitlines() if l.strip()]
    if conditions:
        keep = set(conditions.split(",")) if isinstance(conditions, str) else set(conditions)
        rows = [r for r in rows if r["metadata"]["condition"] in keep]
    if max_items:
        fams = list(dict.fromkeys(r["metadata"]["family"] for r in rows))
        per = max(1, max_items // len(fams))
        items = {i for f in fams for i in list(dict.fromkeys(r["metadata"]["item"] for r in rows if r["metadata"]["family"] == f))[:per]}
        rows = [r for r in rows if r["metadata"]["item"] in items]
    cfg = GenerateConfig(**{**GENERATE.model_dump(exclude_none=True), "cache_prompt": False})
    cfg = with_batch(cfg) if batch else cfg
    ds = MemoryDataset([Sample(id=r["id"], input=[ChatMessageSystem(content=system_prompt(r["metadata"]["setting"]))],
                               metadata={**r["metadata"], "tree": r["tree"]}) for r in rows], name=f"gen_{split}")
    return Task(dataset=ds, solver=gen_episode(cfg), scorer=gen_scorer(), config=cfg, epochs=epochs)
