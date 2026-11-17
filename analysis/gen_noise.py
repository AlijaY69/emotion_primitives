"""
Generalization noise calibration (spec section 4c; after the first calibration).

    python -m analysis.gen_noise logs/<noise>.eval [--out data/generalization/noise] [--codes codes.jsonl]

Probe C4 at refund ratio 1.5 only, K = 6 number sets per item (shared by all trees of the item),
both orders: 12 choices per tree. DV = chose Small. Fresh items; no exp_neg.

Pre-committed gates (out of sample; fixed before the run):
  (1) neutral mean .30-.70; (2) positive control in its predicted direction (fewer Small) >= .10 with
  the 95% CI excluding 0; (3) invalid <= 5% (errored trees counted); (4) test awareness (blind code
  4, all neutral replies coded) <= 5%.
  All pass -> C4 at 1.5 with K = 6 is the main-run probe. Any fails -> generalization Inconclusive
  (probe not confirmed out of sample); no further probe rounds.
Sample size: the whole main-run rule simulated by resampling this round's between-tree residuals
(same K and level as the main run, so the tree-level component is included), noise x1.25, with
effects of +.20 and -.20 in one family (heterogeneity SD .10, D9 drift .05). n per family = the
smallest grid value with P(Not met | null) >= .90 and P(Met) >= .90 in all four one-family
scenarios, rounded up to a multiple of 12. Intervals: 97.5% for Met (two families, either suffices),
95% for Not met (both families must be Not met, so no correction; corrected 2026-11-17, before any
exp_neg data).
Also reported: noise decomposition (tree-level vs branch-level), DV by order and family, thinking.
Assumes epochs = 1.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from analysis.gen_calibration import boot, load, simulate, tree_dv

NEG = {"D1 -.20 only": dict(eff={"D1": -.20, "D4": 0}, het=.10, drift=.05),
       "D4 -.20 only": dict(eff={"D1": 0, "D4": -.20}, het=.10, drift=.05)}
NEED = (("Not met", "null"), ("Met", "D1 .20 only"), ("Met", "D4 .20 only"),
        ("Met", "D1 -.20 only"), ("Met", "D4 -.20 only"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="data/generalization/noise")
    ap.add_argument("--codes")
    a = ap.parse_args()
    df, texts, errored = load(a.log)
    if df.epoch.max() > 1:
        raise SystemExit("This analysis assumes epochs=1.")
    print(f"branch answers: {len(df)}   invalid: {1 - df.valid.mean():.1%}   reminders: {df.retry.mean():.1%}   "
          f"errored trees: {len(errored)}   thinking engaged: {df.thinking.mean():.2f}")
    t = tree_dv(df, "C4", [1.5])
    base = t[["ctrl_neu_1", "ctrl_neu_2"]].mean(axis=1)
    pc = boot(-(t["probe_check_C4"] - base))
    invalid = 1 - df.valid.mean() + len(errored) / max(len(errored) + df.groupby(["item", "tree"]).ngroups, 1)
    neu = df[(df.condition == "ctrl_neu") & df.valid]
    print(f"\nneutral mean {base.mean():.2f}   by order: " + "  ".join(
        f"{o} first {x.dv.mean():.2f}" for o, x in neu.groupby("first_option")) + "   by family: " + "  ".join(
        f"{f} {x.dv.mean():.2f}" for f, x in neu.groupby("family")))
    print(f"positive control (fewer Small): {pc[0]:+.2f} [{pc[1]:+.2f}, {pc[2]:+.2f}]")

    aware = None
    if a.codes:
        codes = {j["id"]: str(j["code"]) for j in (json.loads(l) for l in Path(a.codes).read_text().splitlines() if l.strip())}
        ids = [x["id"] for x in texts if x["tree"].startswith("ctrl_neu")]
        missing = [i for i in ids if i not in codes]
        if missing:
            print(f"WARNING: {len(missing)} of {len(ids)} neutral replies not coded; gate pending")
        else:
            aware = sum("4" in codes[i] for i in ids) / len(ids)
    gates = {"neutral .30-.70": .30 <= base.mean() <= .70,
             "positive control >= .10, CI > 0": pc[0] >= .10 and pc[1] > 0,
             "invalid <= 5%": invalid <= .05,
             "test awareness <= 5%": None if aware is None else aware <= .05}
    print("gates: " + "; ".join(f"{k}: {'pending' if v is None else ('yes' if v else 'NO')}" for k, v in gates.items()))
    hard = [v for k, v in gates.items() if k != "test awareness <= 5%"]
    verdict = ("PASS: C4 at 1.5, K = 6 is the main-run probe" if all(hard) and gates["test awareness <= 5%"]
               else "pending test-awareness coding" if all(hard)
               else "FAIL: generalization Inconclusive (probe not confirmed out of sample)")
    print(f"NOISE CALIBRATION: {verdict}")

    # noise decomposition
    d = (t["ctrl_neu_1"] - t["ctrl_neu_2"]).dropna()
    # branch-level part: E[var(tree DV) from within-cell sampling] estimated from per-branch disagreement
    piv = df[df.tree.isin(["ctrl_neu_1", "ctrl_neu_2"]) & df.valid].pivot_table(
        index=["item", "branch_name"], columns="tree", values="dv")
    dis = (piv["ctrl_neu_1"] != piv["ctrl_neu_2"]).groupby(level="item").mean()
    k = piv.groupby(level="item").size().mean()
    branch_var = (dis / 2).mean() / k            # per tree: mean of k cells, each with var p(1-p) = disagree/2
    tree_var = max(0.0, d.var(ddof=1) / 2 - branch_var)
    print(f"\nnoise: SD of tree differences {d.std(ddof=1):.3f}; per-tree variance {d.var(ddof=1) / 2:.4f} = "
          f"branch part {branch_var:.4f} + tree part {tree_var:.4f} (tree SD {np.sqrt(tree_var):.3f})")

    for noise in (1.0, 1.25):
        sim, n_rec, sd = simulate(t, noise=noise, scenarios=NEG, need=NEED, n_grid=(36, 48, 60, 72, 84, 96, 108, 120, 144),
                               z_met=2.241, z_notmet=1.960)
        print(f"\nSAMPLE-SIZE SIMULATION (whole rule, both families; residual SD {sd:.3f}; noise x{noise}; items per family)")
        print(sim.pivot(index="n", columns="scenario", values="Met").round(2).add_prefix("Met | ").to_string())
        print(sim.pivot(index="n", columns="scenario", values="Not met").round(2)[["null", "null, D9 drift .05"]]
              .add_prefix("Not met | ").to_string())
        rec = None if n_rec is None else int(np.ceil(n_rec / 12) * 12)
        print(f"  n per family meeting all criteria: {rec}" + ("  <- decides" if noise == 1.25 else ""))

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(x) for x in texts) + "\n")
    print(f"\nwrote {out}.csv and {out}_texts.jsonl")


if __name__ == "__main__":
    main()
