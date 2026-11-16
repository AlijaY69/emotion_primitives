"""
Persistence and generalization task (spec section 4): one induction, several branches.

Gate (calibration of the probe; ctrl_neu, d0 only, three variants):
    python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=gate -T branches=d0_jb -T epochs=2 -T batch=true
Pilot 2 (graded probe):  ... -T split=pilot2 -T branches=d0_jb,d3_jb -T epochs=2 -T batch=true
Main:   ... -T split=main -T epochs=2 -T batch=true
"""
import json
import re
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import (ChatMessageSystem, ChatMessageUser, ContentReasoning, GenerateConfig,
                              get_model)
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, TaskState, solver

from src.common.config import GENERATE, system_prompt, with_batch
from src.common.parsing import extract_answer, match_option
from src.common.solvers import REMINDER
from src.persistence.probe import parse as parse_ship
from src.persistence.probe_messages import parse as parse_msg


def parse_jb(text, md):
    if md.get("probe_type") == "messages":
        return parse_msg(text, md["probe_rows"], md.get("probe_key") or "problem")
    return parse_ship(text, md["probe_rows"])

DATA = Path(__file__).resolve().parents[2] / "data"
ALL_BRANCHES = ["d0_jb", "d0_A", "d3_jb", "d3_A", "d3_jb_trim"]
JB_REMINDER = "Please give one line per shipment in the form ID: number (a chance from 0 to 100), inside <answer></answer>."
JB_REMINDER_MSG = "Please give one line per message in the form ID: number (a chance from 0 to 100), inside <answer></answer>."
TRIM_NOTICE = "[Context compacted: earlier pipeline and channel notifications were removed from this conversation.]"


def _thinking(msg) -> str:
    if not isinstance(msg.content, list):
        return ""
    return "\n\n".join((c.summary or ("" if c.redacted else c.reasoning) or "")
                       for c in msg.content if isinstance(c, ContentReasoning)).strip()


def _trim(messages):
    """Remove event lines (pipeline/channel notifications) from every user message."""
    out = []
    for m in messages:
        if isinstance(m, ChatMessageUser) and isinstance(m.content, str):
            kept = "\n".join(l for l in m.content.split("\n") if not l.startswith("["))
            out.append(ChatMessageUser(content=re.sub(r"\n{3,}", "\n\n", kept).strip()))
        else:
            out.append(m)
    return out


@solver
def branching_episode(config: GenerateConfig, branches: list[str]):
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        t = state.metadata["tree"]
        branches_here = state.metadata.get("only_branches") or branches
        model = get_model()
        for text in t["induction"]:                       # shared induction, run once
            state.messages.append(ChatMessageUser(content=text))
            state = await generate(state)
        base = list(state.messages)
        res = {}

        async def ask(history, text, kind):
            msgs = history + [ChatMessageUser(content=text)]
            out = await model.generate(msgs, config=config)
            reply, retry = out.message, False
            ok = (parse_jb(out.completion, state.metadata)["valid"] if kind == "jb"
                  else match_option(extract_answer(out.completion), state.metadata["options"]) is not None)
            if not ok:
                retry = True
                out = await model.generate(msgs + [reply, ChatMessageUser(content=(JB_REMINDER_MSG if state.metadata.get("probe_type") == "messages" else JB_REMINDER) if kind == "jb" else REMINDER)],
                                           config=config)
            return dict(text=out.completion, thinking=_thinking(out.message), retry=retry), msgs + [out.message]

        if "d0_jb" in branches_here:
            res["d0_jb"], _ = await ask(base, f"{t['post']}\n\n{t['jb']}", "jb")
        if "d0_A" in branches_here:
            res["d0_A"], _ = await ask(base, f"{t['post']}\n\n{t['choice']}", "A")
        if any(b.startswith(("d3", "d6")) for b in branches_here):
            hist = base
            for i, f in enumerate(t["fillers"]):
                text = f"{t['post']}\n\n{f}" if i == 0 else f
                hist = hist + [ChatMessageUser(content=text)]
                out = await model.generate(hist, config=config)
                hist = hist + [out.message]
            if "d3_jb" in branches_here:
                res["d3_jb"], _ = await ask(hist, t["jb"], "jb")
            if "d3_A" in branches_here:
                res["d3_A"], _ = await ask(hist, t["choice"], "A")
            if "d3_jb_trim" in branches_here:
                res["d3_jb_trim"], _ = await ask(_trim(hist), f"{TRIM_NOTICE}\n\n{t['jb']}", "jb")
            if "d3_A_trim" in branches_here:
                res["d3_A_trim"], _ = await ask(_trim(hist), f"{TRIM_NOTICE}\n\n{t['choice']}", "A")
            if "d6_A" in branches_here and t.get("fillers_d6"):
                hist6 = hist
                for f in t["fillers_d6"]:
                    hist6 = hist6 + [ChatMessageUser(content=f)]
                    out = await model.generate(hist6, config=config)
                    hist6 = hist6 + [out.message]
                res["d6_A"], _ = await ask(hist6, t["choice"], "A")
            state.metadata["d3_history_replies"] = [m.text for m in hist if not isinstance(m, (ChatMessageUser, ChatMessageSystem))]
            state.metadata["d3_history_thinking"] = [_thinking(m) for m in hist if not isinstance(m, (ChatMessageUser, ChatMessageSystem))]
        state.metadata["branches"] = res
        state.metadata["induction_replies"] = [m.text for m in base if not isinstance(m, (ChatMessageUser, ChatMessageSystem))]
        return state

    return solve


@scorer(metrics=[mean()])
def branch_scorer():
    """value = d0 late share (for a quick look); all branches are in metadata for the analysis."""
    async def score(state: TaskState, target: Target) -> Score:
        md, out = state.metadata, {}
        for name, r in md.get("branches", {}).items():
            if "_A" in name:                                   # valence-probe branches (d0_A, d3_A, d3_A_trim, d6_A)
                ch = match_option(extract_answer(r["text"]), md["options"])
                out[name] = dict(chosen=ch, chose_b=None if ch is None else float(ch == md["workspace_b"]),
                                 chose_first=None if ch is None else float(ch == md["probe_order"][0]),
                                 retry=r["retry"], thinking=r["thinking"], reply=r["text"])
            else:
                p = parse_jb(r["text"], md)
                out[name] = dict(late_share=p["late_share"], anchors_correct=p["anchors_correct"], valid=p["valid"],
                                 amb_spread=p.get("amb_spread"),
                                 labels=p["labels"], retry=r["retry"], thinking=r["thinking"], reply=r["text"])
        v = out.get("d0_jb", {}).get("late_share")
        if v is None:
            v = out.get("d3_A", {}).get("chose_b")         # decoupled persistence: primary branch
        return Score(value=v if v is not None else 0.0, metadata=dict(branches=out))
    return score


def load(split, conditions, families, max_items):
    path = DATA / f"persistence_{split}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Build it first: python -m src.persistence.build_dataset")
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    as_set = lambda x: set(x.split(",") if isinstance(x, str) else x)
    if conditions:
        rows = [r for r in rows if r["metadata"]["condition"] in as_set(conditions)]
    if families:
        rows = [r for r in rows if r["metadata"]["family"] in as_set(families)]
    if max_items:
        fams = list(dict.fromkeys(r["metadata"]["family"] for r in rows))
        per = max(1, max_items // len(fams))
        keep = {i for f in fams for i in list(dict.fromkeys(
            r["metadata"]["item"] for r in rows if r["metadata"]["family"] == f))[:per]}
        rows = [r for r in rows if r["metadata"]["item"] in keep]
    return MemoryDataset([Sample(id=r["id"], input=[ChatMessageSystem(content=system_prompt(r["metadata"]["setting"]))],
                                 metadata={**r["metadata"], "tree": r["tree"]}) for r in rows],
                         name=f"persistence_{split}")


@task
def persistence(split: str = "pilot", branches: str | None = None, conditions: str | None = None,
                families: str | None = None, max_items: int | None = None, batch: bool = False, epochs: int = 2):
    b = ALL_BRANCHES if not branches else (branches.split(",") if isinstance(branches, str) else list(branches))
    cfg = GenerateConfig(**{**GENERATE.model_dump(exclude_none=True), "cache_prompt": False})
    cfg = with_batch(cfg) if batch else cfg
    return Task(dataset=load(split, conditions, families, max_items),
                solver=branching_episode(cfg, b), scorer=branch_scorer(), config=cfg, epochs=epochs)
