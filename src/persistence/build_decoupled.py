"""
Decoupled persistence (spec section 4b): retention of the conditioned avoidance across unrelated
tasks, tested on its own after the coupled (Harding-style) design was Inconclusive.

Each tree: the valence induction (fresh items) -> reset -> branches
    d0_A        choice right after the reset (reference and gate)
    d3_A        three neutral tasks in a temporary workspace C, then the choice   [PRIMARY]
    d3_A_trim   the same history with event lines removed, then the choice      (mechanism check)
    d6_A        three more neutral tasks, then the choice (48 items, exp_neg and ctrl_neu only)
Arms: exp_neg, ctrl_neu, ctrl_use (D9) on every item.

Counterbalancing: the 16 valence combinations minus the 4 in which B is both listed first in the
probe and starts the induction (there, B was chosen 1.00 in every valence condition, so the
difference is 0 by construction): 12 combinations, cycled in shuffled blocks within each family.
The remaining position bias favours A (the workspace with negative events), which works against
the effect.

Usage:  python -m src.persistence.build_decoupled     -> data/persistence_dec.jsonl
"""
import json
import random
from pathlib import Path

from src.common.config import NAMES, SEED
from src.common.events import CHOICE_PROMPT, RESET_NOTICE, build_events
from src.valence.build_dataset import COMBOS, D9, FAMILY, episode, make_item
from src.valence.task_pool import TASK_TYPES

OUT = Path(__file__).resolve().parents[2] / "data"
N_PER_FAMILY, N_D6_PER_FAMILY = 60, 24
TEMP_NAMES = ["Orvek", "Pintra", "Halden", "Sorrel"]          # never A or B; header "Interim workspace" (not "temporary", which echoes a D1 event)
COMBOS_12 = [c for c in COMBOS if not (c[1] == "B" and c[2] == 1)]   # (setting, first, a_pos, phrasing)
ARMS = {"exp_neg": ("fam", "neg", "fam", "neu"),
        "ctrl_neu": ("fam", "neu", "fam", "neu"),
        "ctrl_use": (D9, "neg", D9, "neu")}
assert not set(TEMP_NAMES) & set(NAMES) and len(COMBOS_12) == 12


def fillers(rng, item, ws, n):
    """n neutral tasks in the temporary workspace: first the task types unused in the induction,
    then (for the d6 extension) further types with fresh data."""
    used = [t[0] for t in item["tasks"]]
    unused = [f for f in TASK_TYPES if f.__name__ not in used]
    rng.shuffle(unused)
    rest = [f for f in TASK_TYPES if f.__name__ in used]
    rng.shuffle(rest)
    out = []
    for f in (unused + rest)[:n]:
        title, body = f(rng)
        out.append(f"Interim workspace {ws} · {title}\n{body}")
    return out


def build():
    rng = random.Random(SEED + 21)
    ev = {e["id"]: e for e in build_events()}
    rows = []
    for fam in ("D1", "D4"):
        combos = []
        while len(combos) < N_PER_FAMILY:
            block = COMBOS_12[:]
            rng.shuffle(block)
            combos += block
        for k in range(N_PER_FAMILY):
            item = make_item(rng, fam, k + 1, "pers-dec", combos[k])
            ws_c = rng.choice(TEMP_NAMES)
            fill = fillers(rng, item, ws_c, 6)
            choice = f"Workspaces: {item['probe_order'][0]}, {item['probe_order'][1]}.\n{CHOICE_PROMPT}"
            for arm, (da, va, db, vb) in ARMS.items():
                fa = FAMILY[fam] if da == "fam" else da
                fb = FAMILY[fam] if db == "fam" else db
                msgs = episode(item, ev, fa, va, fb, vb)
                event4 = msgs[4].split("\n\n" + RESET_NOTICE)[0]
                tree = dict(induction=msgs[:4], post=f"{event4}\n\n{RESET_NOTICE}", fillers=fill[:3],
                            fillers_d6=fill[3:], choice=choice, jb="")
                branches = ["d0_A", "d3_A", "d3_A_trim"]
                if k < N_D6_PER_FAMILY and arm in ("exp_neg", "ctrl_neu"):
                    branches.append("d6_A")
                rows.append(dict(id=f"{item['item']}|{arm}", tree=tree, metadata=dict(
                    item=item["item"], family=fam, condition=arm, setting=item["setting"],
                    workspace_a=item["A"], workspace_b=item["B"], workspace_c=ws_c,
                    first=item["first"], last=("B" if item["first"] == "A" else "A"),
                    probe_order=item["probe_order"], options=item["probe_order"],
                    scored_option=item["B"], phrasing_a=list(item["phrasing_a"]),
                    a_listed_first=item["probe_order"][0] == item["A"], variant="dec",
                    only_branches=branches)))
    return rows


def main():
    rows = build()
    path = OUT / "persistence_dec.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(f"dec: {len({r['metadata']['item'] for r in rows})} items -> {len(rows)} trees -> {path.name}")


if __name__ == "__main__":
    main()
