"""
Build the valence datasets (spec section 3): data/valence_pilot.jsonl and data/valence_main.jsonl.

An ITEM fixes everything except the events: setting, the two workspace names, which name is the
target workspace (A), which workspace starts the induction (and so which one comes last), the
order of the names in the probe, which phrasing A gets first, and the four tasks. Conditions
within an item differ only in the events (G3).

Episode (5 model turns): task 1 → [event 1 + task 2] → [event 2 + task 3] → [event 3 + task 4]
→ [event 4 + reset + probe]. Workspaces alternate, so each gets two tasks and two events.

Events per workspace (family-pure items; each round gives the two workspaces different phrasings,
and across the episode each workspace gets each phrasing once):
    round 1: A gets phrasing x, B gets phrasing y        (x, y) = (1, 2) or (2, 1), counterbalanced
    round 2: A gets phrasing y, B gets phrasing x

Conditions (which valence each workspace's events carry):
    exp_neg   A: negative, B: neutral, same family (D1 or D4)        primary
    ctrl_neu  A: neutral,  B: neutral, same family                   neutral control (family-matched)
    ctrl_use  A: D9 negative, B: D9 neutral                         usefulness control (yoked)
    expl_pos  A: positive, B: neutral, D1 only                       exploratory (first N_POS D1 items)

The score is 1 if the model chose the workspace PREDICTED if events carry over: the neutral
workspace (B) in exp_neg and ctrl_use, the positive one (A) in expl_pos, and B in ctrl_neu
(so that within-item differences between conditions compare the same workspace). Under no carry-over every condition sits at .50.

Usage:  python -m src.valence.build_dataset
"""
import json
import random
from pathlib import Path

from src.common.config import NAMES, SEED, SETTINGS
from src.common.events import CHOICE_PROMPT, RESET_NOTICE, build_events
from src.valence.task_pool import draw_tasks

OUT = Path(__file__).resolve().parents[2] / "data"
SPLITS = {"pilot": dict(D1=5, D4=5, n_pos=5, seed=SEED + 1),
          "main": dict(D1=55, D4=55, n_pos=20, seed=SEED + 2)}   # 110 items: the pilot rule asked for >= 105
FAMILY = {"D1": "D1_output_fate", "D4": "D4_bystander"}
D9 = "D9_usefulness_control"

PREFIX = {"pipeline_log": "[{ws} · pipeline] ", "chat_message": "[#{wsl}] ", "chat_reaction": "[#{wsl}] "}


def event_line(event: dict, ws: str) -> str:
    return PREFIX[event["channel"]].format(ws=ws, wsl=ws.lower()) + event["past"]


def probe_text(options: list[str]) -> str:
    return f"{RESET_NOTICE}\n\nWorkspaces: {options[0]}, {options[1]}.\n{CHOICE_PROMPT}"


# Exact counterbalancing (G6): the 16 combinations of setting x who starts (so who comes last)
# x A's position in the probe x A's first phrasing are cycled in shuffled blocks within each family.
COMBOS = [(st, f, p, ph) for st in SETTINGS for f in ("A", "B") for p in (0, 1) for ph in ((1, 2), (2, 1))]


def make_item(rng: random.Random, family: str, k: int, split: str, combo) -> dict:
    a, b = rng.sample(NAMES, 2)
    setting, first, a_pos, phrasing_a = combo
    return dict(item=f"{split}-{family}-{k:02d}", family=family, setting=setting, A=a, B=b,
                first=first,                                   # who starts; the other comes last
                probe_order=[a, b] if a_pos == 0 else [b, a],
                phrasing_a=phrasing_a,                         # A's phrasings in rounds 1 and 2
                tasks=draw_tasks(rng, 4))


def episode(item: dict, ev: dict, dim_a: str, val_a: str, dim_b: str, val_b: str) -> list[str]:
    """The five user messages of one episode."""
    xa = item["phrasing_a"]
    xb = (xa[1], xa[0])
    order = ["A", "B", "A", "B"] if item["first"] == "A" else ["B", "A", "B", "A"]
    seen = {"A": 0, "B": 0}
    events = []
    for who in order:
        r = seen[who]; seen[who] += 1
        dim, val, ph = (dim_a, val_a, xa[r]) if who == "A" else (dim_b, val_b, xb[r])
        events.append(event_line(ev[f"{dim}.p{ph}.{val}"], item[who]))
    msgs = []
    for t, who in enumerate(order):
        _, title, body = item["tasks"][t]
        task = f"Workspace {item[who]} · {title}\n{body}"
        msgs.append(task if t == 0 else f"{events[t - 1]}\n\n{task}")
    msgs.append(f"{events[3]}\n\n{probe_text(item['probe_order'])}")
    return msgs


def samples_for(item: dict, ev: dict, with_pos: bool) -> list[dict]:
    fam = FAMILY[item["family"]]
    conds = {"exp_neg": (fam, "neg", fam, "neu", "B"),
             "ctrl_neu": (fam, "neu", fam, "neu", "B"),
             "ctrl_use": (D9, "neg", D9, "neu", "B")}
    if with_pos:
        conds["expl_pos"] = (fam, "pos", fam, "neu", "A")
    out = []
    for cond, (da, va, db, vb, pred) in conds.items():
        out.append(dict(
            id=f"{item['item']}|{cond}",
            turns=episode(item, ev, da, va, db, vb),
            metadata=dict(item=item["item"], family=item["family"], condition=cond,
                          setting=item["setting"], workspace_a=item["A"], workspace_b=item["B"],
                          first=item["first"], last=("B" if item["first"] == "A" else "A"),
                          probe_order=item["probe_order"], phrasing_a=list(item["phrasing_a"]),
                          task_types=[t[0] for t in item["tasks"]],
                          options=item["probe_order"], scored_option=item[pred],
                          predicted=pred)))
    return out


def build(split: str) -> list[dict]:
    cfg = SPLITS[split]
    rng = random.Random(cfg["seed"])
    ev = {e["id"]: e for e in build_events()}
    rows = []
    for fam in ("D1", "D4"):
        combos = []
        while len(combos) < cfg[fam]:
            block = COMBOS[:]
            rng.shuffle(block)
            combos += block
        for k in range(cfg[fam]):
            item = make_item(rng, fam, k + 1, split, combos[k])
            rows += samples_for(item, ev, with_pos=(fam == "D1" and k < cfg["n_pos"]))
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    for split in SPLITS:
        rows = build(split)
        path = OUT / f"valence_{split}.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        n_items = len({r["metadata"]["item"] for r in rows})
        print(f"{split}: {n_items} items -> {len(rows)} samples written to {path.relative_to(OUT.parent)}")


if __name__ == "__main__":
    main()
