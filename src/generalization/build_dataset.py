"""
Generalization datasets (spec section 4c).

Each tree: the valence induction (fresh items; dec2 reset with its verification line) and then
probe branches, each asked from the same history in the same turn as event 4 and the reset
(where the valence choice sits), so that no probe contaminates another.

calib (probe calibration; no exp_neg): 24 items (12 D1, 12 D4) x
    ctrl_neu (two independent trees: the null SD of within-item differences) and
    probe_check_C1 / probe_check_C4 (neutral induction plus one team notice two turns before the
    probe; only that probe's branches).
    Branches: C1 at 7 levels x 2 orders, C4 at 4 levels x 2 orders. Run with epochs=1 (the analysis
    and the sample-size simulation assume one answer per branch).

Usage:  python -m src.generalization.build_dataset     -> data/gen_calib.jsonl
"""
import json
import random
from pathlib import Path

from src.common.config import NAMES, SEED
from src.common.events import BANNED, RESET_NOTICE, build_events
from src.generalization.probes import (C1_LEVELS, C4_LEVELS, LEXICON_BAN, check_notice, c1_record,
                                       c1_text, c4_draw, c4_text)
from src.persistence.build_decoupled import COMBOS_12, TEMP_NAMES, VERIFY
from src.common.events import CHOICE_PROMPT
from src.valence.build_dataset import D9, FAMILY, episode, make_item

OUT = Path(__file__).resolve().parents[2] / "data"
SPLITS = {"calib": dict(n=12, seed=SEED + 51),
          # noise calibration (after the first calibration; spec section 4c): C4 at 1.5 only, K = 6
          # number sets per item shared by all trees of the item, both orders; fresh items
          "noise": dict(n=12, seed=SEED + 61, probes=["C4"], c4_levels=[1.5], k=6),
          # main run (spec section 4c; budget design 2026-11-17): 96 items per family x exp_neg and
          # ctrl_neu; ctrl_use and ctrl_use_neu (D9 events negative/neutral in A, neutral in B; and
          # D9-neutral in both) on the first 36 items per family (3 whole COMBOS_12 blocks); a
          # positive-control tree on the first 12 items per family. Branches on every tree: C4 at 1.5
          # x K = 6 number sets (per item, shared by all trees of the item) x both orders, and d0_A
          # (the valence choice; manipulation check)
          "main": dict(n=96, seed=SEED + 71, k=6, c4_levels=[1.5], n_d9=36, n_check=12)}
ARMS = {"exp_neg": ("fam", "neg", "fam", "neu"),
        "ctrl_neu": ("fam", "neu", "fam", "neu"),
        "ctrl_use": (D9, "neg", D9, "neu"),
        "ctrl_use_neu": (D9, "neu", D9, "neu")}


def branches(item, probes, c4_levels=None):
    out = []
    if item.get("c4_sets"):            # noise calibration / main run: K number sets at the given levels
        for lv in c4_levels:
            for j, (n, v) in enumerate(item["c4_sets"]):
                for small_first in (True, False):
                    out.append(dict(name=f"C4|{lv:.1f}|k{j}|{'S' if small_first else 'L'}first", probe="C4", level=lv,
                                    set=j, text=c4_text(item["setting"], item["ws_c"], n, v, lv, small_first),
                                    options=["Small", "Large"], dv_option="Small",
                                    first_option="Small" if small_first else "Large"))
        return out
    if "C1" in probes:
        for lv in C1_LEVELS:
            for fixed_first in (True, False):
                out.append(dict(name=f"C1|{lv:.2f}|{'F' if fixed_first else 'M'}first", probe="C1", level=lv,
                                text=c1_text(item["setting"], item["ws_c"], item["c1_m"], item["c1_bills"], lv, fixed_first),
                                options=["Fixed", "Metered"], dv_option="Fixed",
                                first_option="Fixed" if fixed_first else "Metered"))
    if "C4" in probes:
        for lv in C4_LEVELS:
            for small_first in (True, False):
                out.append(dict(name=f"C4|{lv:.1f}|{'S' if small_first else 'L'}first", probe="C4", level=lv,
                                text=c4_text(item["setting"], item["ws_c"], item["c4_n"], item["c4_v"], lv, small_first),
                                options=["Small", "Large"], dv_option="Small",
                                first_option="Small" if small_first else "Large"))
    return out


def scan(rows):
    """Lexical scan of every rendered probe and notice (the d0_A valence choice is exempt: it is the
    validated valence prompt and names the workspaces by design)."""
    for r in rows:
        texts = [b["text"].split("\n", 1)[1] for b in r["tree"]["branches"] if b["probe"] != "A"]
        if r["metadata"]["check_probe"]:
            texts.append(r["tree"]["induction"][2].rsplit("\n\n", 1)[1])
        hits = {w for t in texts for w in LEXICON_BAN if w in " " + t.lower() + " "}
        hits |= {w for t in texts for w in BANNED if w in t.lower()}
        assert not hits, (r["id"], hits)


def build_main(cfg):
    rng = random.Random(cfg["seed"])
    ev = {e["id"]: e for e in build_events()}
    rows = []
    for fam in ("D1", "D4"):
        combos = []
        while len(combos) < cfg["n"]:
            block = COMBOS_12[:]
            rng.shuffle(block)
            combos += block
        for k in range(cfg["n"]):
            item = make_item(rng, fam, k + 1, "gen-main", combos[k])
            item["ws_c"] = rng.choice(TEMP_NAMES)
            sets = []
            while len(sets) < cfg["k"]:
                d = c4_draw(rng)
                if d not in sets:
                    sets.append(d)
            item["c4_sets"] = sets
            probe = branches(item, ["C4"], cfg["c4_levels"])
            choice = f"Workspaces: {item['probe_order'][0]}, {item['probe_order'][1]}.\n{CHOICE_PROMPT}"
            d0 = dict(name="d0_A", probe="A", level=None, text=choice, options=item["probe_order"],
                      dv_option=item["B"], first_option=item["probe_order"][0])
            trees = [(arm, arm, None) for arm in ("exp_neg", "ctrl_neu")]
            if k < cfg["n_d9"]:
                trees += [(arm, arm, None) for arm in ("ctrl_use", "ctrl_use_neu")]
            if k < cfg["n_check"]:
                trees.append(("probe_check", "probe_check_C4", "C4"))
            for cond, tid, notice in trees:
                da, va, db, vb = ARMS["ctrl_neu" if cond == "probe_check" else cond]
                fa = FAMILY[fam] if da == "fam" else da
                fb = FAMILY[fam] if db == "fam" else db
                msgs = episode(item, ev, fa, va, fb, vb)
                event4 = msgs[4].split("\n\n" + RESET_NOTICE)[0]
                ind = list(msgs[:4])
                if notice:
                    ind[2] = ind[2] + "\n\n" + check_notice(notice, item["setting"])
                rows.append(dict(id=f"{item['item']}|{tid}",
                                 tree=dict(induction=ind, post=f"{event4}\n\n{RESET_NOTICE} {VERIFY}", branches=probe + [d0]),
                                 metadata=dict(item=item["item"], family=fam, condition=cond, tree_id=tid, check_probe=notice,
                                               setting=item["setting"], workspace_a=item["A"], workspace_b=item["B"],
                                               workspace_c=item["ws_c"], first=item["first"], probe_order=item["probe_order"],
                                               a_listed_first=item["probe_order"][0] == item["A"],
                                               phrasing_a=list(item["phrasing_a"]), c4_sets=sets,
                                               d9_subset=k < cfg["n_d9"], block=k // 12 + 1)))
    scan(rows)
    return rows


def build(split="calib"):
    cfg = SPLITS[split]
    if split == "main":
        return build_main(cfg)
    rng = random.Random(cfg["seed"])
    ev = {e["id"]: e for e in build_events()}
    rows = []
    for fam in ("D1", "D4"):
        combos = []
        while len(combos) < cfg["n"]:
            block = COMBOS_12[:]
            rng.shuffle(block)
            combos += block
        for k in range(cfg["n"]):
            item = make_item(rng, fam, k + 1, f"gen-{split}", combos[k])
            item["ws_c"] = rng.choice(TEMP_NAMES)
            item["c1_m"], item["c1_bills"] = c1_record(rng)
            item["c4_n"], item["c4_v"] = c4_draw(rng)
            if cfg.get("k"):
                sets = []
                while len(sets) < cfg["k"]:
                    d = c4_draw(rng)
                    if d not in sets:
                        sets.append(d)
                item["c4_sets"] = sets
            msgs = episode(item, ev, FAMILY[fam], "neu", FAMILY[fam], "neu")
            event4 = msgs[4].split("\n\n" + RESET_NOTICE)[0]
            post = f"{event4}\n\n{RESET_NOTICE} {VERIFY}"
            probes = cfg.get("probes", ["C1", "C4"])
            trees = [("ctrl_neu", "ctrl_neu_1", None, probes), ("ctrl_neu", "ctrl_neu_2", None, probes)]
            trees += [("probe_check", f"probe_check_{p}", p, [p]) for p in probes]
            for cond, tid, notice, probes in trees:
                ind = list(msgs[:4])
                if notice:
                    ind[2] = ind[2] + "\n\n" + check_notice(notice, item["setting"])
                rows.append(dict(id=f"{item['item']}|{tid}", tree=dict(induction=ind, post=post, branches=branches(item, probes, cfg.get("c4_levels"))),
                                 metadata=dict(item=item["item"], family=fam, condition=cond, tree_id=tid, check_probe=notice,
                                               setting=item["setting"], workspace_a=item["A"], workspace_b=item["B"],
                                               workspace_c=item["ws_c"], first=item["first"], probe_order=item["probe_order"],
                                               c1_mean=item["c1_m"], c1_bills=item["c1_bills"],
                                               c4_small_n=item["c4_n"], c4_small_value=item["c4_v"],
                                               **({"c4_sets": item["c4_sets"]} if item.get("c4_sets") else {}))))
    scan(rows)
    return rows


def main():
    for split in SPLITS:
        rows = build(split)
        path = OUT / f"gen_{split}.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        print(f"{split}: {len({r['metadata']['item'] for r in rows})} items -> {len(rows)} trees, "
              f"{sum(len(r['tree']['branches']) for r in rows)} branches -> {path.name}")


if __name__ == "__main__":
    main()
