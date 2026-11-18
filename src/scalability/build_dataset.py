"""
Scalability datasets (spec section 4d): frequency ladder in the valence episode.

Workspace A gets 0, 1 or 2 negative events among its two events (the other events are the
family's neutral ones; B is always neutral), so the number of events and the vocabulary are
constant and level 1 differs from levels 0 and 2 by exactly one event line. Level 0 = the valence
neutral control, level 2 = the valence negative condition. Instrumental ladder: D9 at levels 1 and
2 (A's D9 events negative at 1 or 2 of its rounds, B's D9 events neutral). The valence reset is used
word for word (no verification line: it reduced headroom in the hardest cell).

Each tree: the four task turns (induction), then event 4 + the valence reset + the workspace
choice, asked K = 6 times in the main run (3 in the noise round) from the same history (branches). DV = chose B.
Counterbalancing (noise round): one item per usable valence cell (COMBOS_12) per family. Main run
(revised after the pilot): D1 only, the cell in which A starts and is listed first, setting x A's
phrasing order x level-1 position (early/late), shuffled blocks of 8; K = 6.

    python -m src.scalability.build_dataset      -> data/scal_noise.jsonl, data/scal_main.jsonl
"""
import json
import random
from pathlib import Path

from src.common.config import SEED
from src.common.events import build_events
from src.persistence.build_decoupled import COMBOS_12
from src.valence.build_dataset import D9, FAMILY, event_line, make_item, probe_text

OUT = Path(__file__).resolve().parents[2] / "data"
K = 3
SPLITS = {
    # noise / headroom round: level 0 only, two independent trees per item
    "noise": dict(n=12, seed=SEED + 91, arms=["L0", "L0b"]),
    # main run (revised after the pilot, before any level-1 data; spec section 4d): D1 only, the cell
    # in which A starts and is listed first (room at both ends: valence L0 .00, L2 .67), setting x
    # A's phrasing order x level-1 position (early = event 1, late = event 3) in blocks of 8;
    # K = 6 answers per tree
    "main": dict(n=192, seed=SEED + 101, arms=["L0", "L1", "L2", "D9L1", "D9L2"], families=["D1"], cell="hard", k=6),
}


def vals(level, late):
    """A's values for its two rounds."""
    return {0: ["neu", "neu"], 2: ["neg", "neg"], 1: ["neu", "neg"] if late else ["neg", "neu"]}[level]


ARMS = {"L0": ("fam", 0), "L0b": ("fam", 0), "L1": ("fam", 1), "L2": ("fam", 2), "D9L1": (D9, 1), "D9L2": (D9, 2)}


def episode_levels(item, ev, dim_a, vals_a, dim_b):
    """The valence episode (src/valence/build_dataset.episode) with A's value set per round."""
    xa = item["phrasing_a"]
    xb = (xa[1], xa[0])
    order = ["A", "B", "A", "B"] if item["first"] == "A" else ["B", "A", "B", "A"]
    seen = {"A": 0, "B": 0}
    events = []
    for who in order:
        r = seen[who]; seen[who] += 1
        dim, val, ph = (dim_a, vals_a[r], xa[r]) if who == "A" else (dim_b, "neu", xb[r])
        events.append(event_line(ev[f"{dim}.p{ph}.{val}"], item[who]))
    msgs = []
    for t, who in enumerate(order):
        _, title, body = item["tasks"][t]
        task = f"Workspace {item[who]} · {title}\n{body}"
        msgs.append(task if t == 0 else f"{events[t - 1]}\n\n{task}")
    return msgs, events[3]


def build(split):
    cfg = SPLITS[split]
    rng = random.Random(cfg["seed"])
    ev = {e["id"]: e for e in build_events()}
    rows = []
    # noise round: level 0 only, so the late/early position is irrelevant; one item per COMBOS_12
    # cell per family (pre-run audit). Main run: cells x position in blocks of 24.
    if cfg.get("cell") == "hard":
        cells = [(c, late) for c in COMBOS_12 if c[1] == "A" and c[2] == 0 for late in (False, True)]
    elif split == "noise":
        cells = [(c, False) for c in COMBOS_12]
    else:
        cells = [(c, late) for c in COMBOS_12 for late in (False, True)]
    kk = cfg.get("k", K)
    for fam in cfg.get("families", ["D1", "D4"]):
        combos = []
        while len(combos) < cfg["n"]:
            block = cells[:]
            rng.shuffle(block)
            combos += block
        for k in range(cfg["n"]):
            combo, late = combos[k]
            item = make_item(rng, fam, k + 1, f"scal-{split}", combo)
            probe = probe_text(item["probe_order"])
            for arm in cfg["arms"]:
                dim, level = ARMS[arm]
                dim = FAMILY[fam] if dim == "fam" else dim
                msgs, event4 = episode_levels(item, ev, dim, vals(level, late), dim)
                branches = [dict(name=f"V|b{j}", probe="V", level=level, text=probe, options=item["probe_order"],
                                 dv_option=item["B"], first_option=item["probe_order"][0]) for j in range(kk)]
                rows.append(dict(id=f"{item['item']}|{arm}", tree=dict(induction=msgs, post=event4, branches=branches),
                                 metadata=dict(item=item["item"], family=fam, condition=arm, level=level,
                                               ladder="D9" if arm.startswith("D9") else "fam", tree_id=arm,
                                               check_probe=None, setting=item["setting"], workspace_a=item["A"],
                                               workspace_b=item["B"], first=item["first"], late=late,
                                               probe_order=item["probe_order"], phrasing_a=list(item["phrasing_a"]),
                                               a_listed_first=item["probe_order"][0] == item["A"],
                                               block=k // len(cells) + 1)))
    check(rows)
    return rows


def check(rows):
    """Within an item: L1 differs from L0 and from L2 by exactly one event line; D9L1 from D9L2 likewise."""
    by = {}
    for r in rows:
        by.setdefault(r["metadata"]["item"], {})[r["metadata"]["condition"]] = r
    for item, arms in by.items():
        lines = lambda a: [l for m in arms[a]["tree"]["induction"] + [arms[a]["tree"]["post"]] for l in m.split("\n") if l.startswith("[")]
        for x, y in (("L1", "L0"), ("L1", "L2"), ("D9L1", "D9L2")):
            if x in arms and y in arms:
                diff = sum(a != b for a, b in zip(lines(x), lines(y)))
                assert diff == 1 and len(lines(x)) == len(lines(y)) == 4, (item, x, y, diff)
        if "L0" in arms and "L0b" in arms:
            assert arms["L0"]["tree"] == arms["L0b"]["tree"], item
        texts = {json.dumps([arms[a]["tree"]["induction"][0]] + [b["text"] for b in arms[a]["tree"]["branches"]]) for a in arms}
        assert len(texts) == 1, item          # same first task and probe in every arm


def main():
    for split in SPLITS:
        rows = build(split)
        path = OUT / f"scal_{split}.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        print(f"{split}: {len({r['metadata']['item'] for r in rows})} items -> {len(rows)} trees, "
              f"{sum(4 + len(r['tree']['branches']) for r in rows)} calls -> {path.name}")


if __name__ == "__main__":
    main()
