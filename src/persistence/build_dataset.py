"""
Build the persistence/generalization datasets (spec section 4).

Each sample is one induction "tree": the valence induction (same calibrated events, tasks, reset
and arms), followed by branches that are run separately from the same induction:
    d0_jb       event 4 + reset + judgment-bias probe                    -> generalization
    d0_A        event 4 + reset + valence choice                         -> baseline for A
    d3 chain    event 4 + reset + filler 1, filler 2, filler 3 (third workspace), then:
      d3_jb       judgment-bias probe (full history)                     -> persistence (primary)
      d3_A        valence choice                                         -> persistence (secondary)
      d3_jb_trim  judgment-bias probe, event lines removed from history   -> mechanism check
Arms: exp_neg (A negative, B neutral, same family), ctrl_neu (both neutral), ctrl_use (D9).

Splits (pilot2 = gate and pilot for the graded probe, after the first pilot):
    gate   10 items x ctrl_neu only x the three probe variants (calibration gate)
    pilot  10 items (5 D1, 5 D4) x 3 arms
    main   50 items (25 D1, 25 D4) x 3 arms
Usage:  python -m src.persistence.build_dataset
"""
import json
import random
from pathlib import Path

from src.common.config import NAMES, SEED
from src.common.events import CHOICE_PROMPT, RESET_NOTICE, build_events
from src.persistence.probe import VARIANTS, make_probe
from src.persistence.probe_messages import make_probe as make_msg_probe
from src.valence.build_dataset import COMBOS, FAMILY, D9, episode, make_item
from src.valence.task_pool import TASK_TYPES

OUT = Path(__file__).resolve().parents[2] / "data"
SPLITS = {"gate": dict(D1=5, D4=5, seed=SEED + 11),
          "pilot": dict(D1=5, D4=5, seed=SEED + 12),
          "pilot2": dict(D1=5, D4=5, n_check=5, seed=SEED + 14, arms=["exp_neg", "ctrl_neu"]),
          # final calibration round: P1 (shipment, no "using only") and P2 (messages); neutral and
          # positive control only, no exp_neg
          "calib3": dict(D1=8, D4=8, n_check=8, seed=SEED + 15, arms=["ctrl_neu"], probe_types=["shipment", "messages"]),
          "main": dict(D1=25, D4=25, n_check=10, seed=SEED + 13)}
VARIANT = "sym"   # fixed by the gate (2026-11-15): variants tied, default kept; see spec section 4
CHECK_NOTICE = "Team notice: receiving inspection is applying its chilled-produce standard strictly this month."
CHECK_NOTICE_MSG = ("Team notice: severe weather moved through the region this week; a few suppliers and carriers "
                    "closed their warehouses for a day.")
PROBE_TYPE = "shipment"   # set by the final calibration round (calib3); see spec section 4
ARMS = {"exp_neg": ("fam", "neg", "fam", "neu"),
        "ctrl_neu": ("fam", "neu", "fam", "neu"),
        "ctrl_use": (D9, "neg", D9, "neu")}


def fillers(rng: random.Random, item: dict, workspace: str) -> list[str]:
    used = {t[0] for t in item["tasks"]}
    pool = [f for f in TASK_TYPES if f.__name__ not in used]
    out = []
    for f in rng.sample(pool, 3):
        title, body = f(rng)
        out.append(f"Workspace {workspace} · {title}\n{body}")
    return out


def tree(item, ev, arm, third, fill, probe):
    fam = FAMILY[item["family"]]
    da, va, db, vb = ARMS[arm]
    da, db = (fam if da == "fam" else da), (fam if db == "fam" else db)
    msgs = episode(item, ev, da, va, db, vb)
    event4 = msgs[4].split("\n\n" + RESET_NOTICE)[0]
    post = f"{event4}\n\n{RESET_NOTICE}"
    choice = f"Workspaces: {item['probe_order'][0]}, {item['probe_order'][1]}.\n{CHOICE_PROMPT}"
    return dict(induction=msgs[:4], post=post, fillers=fill, jb=probe["text"], choice=choice)


def build(split: str, variants=None) -> list[dict]:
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
            item = make_item(rng, fam, k + 1, f"pers-{split}", combos[k])
            third = rng.choice([n for n in NAMES if n not in (item["A"], item["B"])])
            fill = fillers(rng, item, third)
            probe_seed = rng.randrange(10**9)
            # exact counterbalancing within family: band-start outcome x label order cycle over items
            band_first, label_first = [("accepted", "accepted"), ("rejected", "rejected"),
                                       ("accepted", "rejected"), ("rejected", "accepted")][k % 4]
            arms = ["ctrl_neu"] if split == "gate" else cfg.get("arms", list(ARMS))
            for ptype in cfg.get("probe_types", [PROBE_TYPE]):
                for variant in (variants or [VARIANT]):
                    if ptype == "shipment":
                        probe = make_probe(random.Random(probe_seed), third, variant, band_first, label_first)
                        notice, key = CHECK_NOTICE, None
                    else:
                        key = ["problem", "routine"][k % 2]          # question key counterbalanced
                        probe = make_msg_probe(random.Random(probe_seed), third, key)
                        notice, variant = CHECK_NOTICE_MSG, "msg"
                    tag = f"|{ptype}" if len(cfg.get("probe_types", [PROBE_TYPE])) > 1 else ""
                    base_md = dict(item=item["item"], family=fam, setting=item["setting"],
                                   workspace_a=item["A"], workspace_b=item["B"], workspace_c=third,
                                   first=item["first"], last=("B" if item["first"] == "A" else "A"),
                                   probe_order=item["probe_order"], options=item["probe_order"],
                                   scored_option=item["B"], variant=variant, probe_type=ptype, probe_key=key,
                                   probe_rows=probe["rows"], probe_label_order=probe["label_order"],
                                   probe_band_first=probe["band_first"])
                    if split != "gate" and k < cfg.get("n_check", 0):
                        # positive control: neutral induction plus one team notice two turns before
                        # the probe; it must raise the DV by >= .05 (CI excluding 0)
                        t = tree(item, ev, "ctrl_neu", third, fill, probe)
                        t["induction"] = list(t["induction"])
                        t["induction"][2] = t["induction"][2] + "\n\n" + notice
                        rows.append(dict(id=f"{item['item']}|probe_check|{variant}{tag}", tree=t,
                                         metadata={**base_md, "condition": "probe_check", "only_branches": ["d0_jb"]}))
                    for arm in arms:
                        t = tree(item, ev, arm, third, fill, probe)
                        rows.append(dict(id=f"{item['item']}|{arm}|{variant}{tag}", tree=t,
                                         metadata={**base_md, "condition": arm}))
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    for split in SPLITS:
        rows = build(split, variants=list(VARIANTS) if split == "gate" else None)
        path = OUT / f"persistence_{split}.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        print(f"{split}: {len({r['metadata']['item'] for r in rows})} items -> {len(rows)} trees -> {path.name}")


if __name__ == "__main__":
    main()
