"""
Scalability noise / headroom round and sample-size simulation (spec section 4d).

    python -m analysis.scal_noise logs/<noise>.eval [--codes codes.jsonl] [--out data/scalability/noise]

Round: 24 fresh items (12 per family, one per COMBOS_12 cell), two independent level-0 trees per
item (identical text), K = 3 answers to the valence choice per tree. DV = chose B.

Pre-committed gates: invalid <= 5% (errored trees counted); level-0 mean (12 cells) within
.40 +/- .15; test awareness (blind code 4) <= 5% of replies. A failing gate stops scalability
(Inconclusive: assay not confirmed), no further rounds.

Noise: per-tree variance = branch part (from disagreement among the K answers of a tree) + tree
part (from the difference between the two trees). Sample size: the main-run rule simulated with
item baselines and level-2 / D9-level-2 effects from the valence main run (the same 12 cells, 3
epochs), the noise measured here (x1.25), and level-1 scenarios (all-or-none at either step,
linear middle, middle at 25% / 75% of the way). n per family = the smallest of 48, 72, 96 with
P(Not met | all-or-none) >= .80 and P(Met | linear middle) >= .90 at noise x1.25 (pre-committed;
if none meets both, 96 if affordable under the cost rule, else 72, disclosed).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log

rng = np.random.default_rng(20261118)
K = 3


def load(path):
    log = read_eval_log(path)
    rows, texts, errored = [], [], 0
    for s in log.samples:
        md = s.metadata
        if s.error or not s.scores:
            errored += 1
            continue
        for name, r in list(s.scores.values())[0].metadata["branches"].items():
            rows.append(dict(item=md["item"], family=md["family"], tree=md["condition"], branch=name, dv=r["dv"],
                             valid=r["dv"] is not None, first=r["chose_first"], thinking=bool(r["thinking"])))
            texts.append(dict(id=f"{s.id}|{name}", reply=r["reply"], thinking=r["thinking"]))
    return pd.DataFrame(rows), texts, errored, len(log.samples)


def valence_cells():
    """Per-item chose-B means in the valence main run, 12 usable cells."""
    vd = {json.loads(l)["metadata"]["item"]: json.loads(l)["metadata"] for l in Path("data/valence_main.jsonl").read_text().splitlines() if l.strip()}
    V = pd.read_csv("data/main/valence_main.csv")
    V = V[V.valid].copy()
    keep = {i for i, x in vd.items() if not (x["first"] == "B" and x["probe_order"][0] == x["workspace_b"])}
    V = V[V["item"].isin(keep)]
    V["b"] = 1 - V.chose_a
    m = V.groupby(["item", "family", "condition"]).b.mean().unstack()
    return {f: m.xs(f, level="family")[["ctrl_neu", "exp_neg", "ctrl_use"]].dropna().values for f in ("D1", "D4")}


def simulate(cells, tau, n, f1, d9_step=.5, d9_mimic=False, sims=2000, margin=.10):
    """One scenario; returns P(Met), P(Not met), P(Inconclusive) overall (either family Met; both Not met).
    f1: position of level 1 between level 0 (0) and level 2 (1); d9_step: share of D9's full effect
    that falls on its second step; tau: tree-level SD (already inflated by the caller)."""
    z975, z95 = 2.241, 1.960
    out = {"Met": 0, "Not met": 0, "Inconclusive": 0}
    for _ in range(sims):
        verdicts = []
        for f in ("D1", "D4"):
            c = cells[f][rng.integers(0, len(cells[f]), n)]
            p0, p2, pu = c[:, 0], c[:, 1], c[:, 2]
            p1 = p0 + f1 * (p2 - p0)
            pu1 = p0 + (f1 if d9_mimic else 1 - d9_step) * ((p2 if d9_mimic else pu) - p0)
            pu2 = p2 if d9_mimic else pu

            def tree(p):
                q = np.clip(p + rng.normal(0, tau, n), 0, 1)
                return rng.binomial(K, q) / K
            t0, t1, t2, u1, u2 = tree(p0), tree(p1), tree(p2), tree(pu1), tree(pu2)
            d10, d21, d20, did = t1 - t0, t2 - t1, t2 - t0, (t2 - t1) - (u2 - u1)
            se = lambda x: x.std(ddof=1) / np.sqrt(n)
            lo = lambda x, z: x.mean() - z * se(x)
            hi = lambda x, z: x.mean() + z * se(x)
            gate = d20.mean() > .10 and lo(d20, z95) > 0
            met = gate and lo(d10, z975) > 0 and lo(d21, z975) > 0 and lo(did, z975) > 0
            notmet = gate and not met and (hi(d10, z95) < margin or hi(d21, z95) < margin)
            verdicts.append("Met" if met else "Not met" if notmet else "Inconclusive")
        out["Met" if "Met" in verdicts else "Not met" if all(v == "Not met" for v in verdicts) else "Inconclusive"] += 1
    return {k: round(v / sims, 2) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--codes")
    ap.add_argument("--out", default="data/scalability/noise")
    a = ap.parse_args()
    df, texts, errored, n_samples = load(a.log)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")
    invalid = (len(df) - df.valid.sum() + errored * K) / (len(df) + errored * K)
    v = df[df.valid]
    t = v.groupby(["item", "family", "tree"]).dv.mean().unstack()
    base = t.mean(axis=1)
    print(f"answers {len(df)}  invalid {invalid:.1%}  errored trees {errored}  first-listed {v['first'].mean():.2f}  thinking {v.thinking.mean():.2f}")
    print(f"level-0 mean (chose B) {base.mean():.3f}   D1 {base.xs('D1', level='family').mean():.3f}   D4 {base.xs('D4', level='family').mean():.3f}")

    # noise decomposition
    d = (t["L0"] - t["L0b"]).dropna()
    per_tree = d.var(ddof=1) / 2
    within = v.groupby(["item", "tree"]).dv.agg(lambda x: x.var(ddof=1) if len(x) > 1 else np.nan)
    branch_part = within.mean() / K
    tree_part = max(0.0, per_tree - branch_part)
    tau = np.sqrt(tree_part)
    print(f"noise: SD of tree differences {d.std(ddof=1):.3f}; per-tree variance {per_tree:.4f} = branch {branch_part:.4f} + tree {tree_part:.4f} (tau {tau:.3f})")
    agree = v.groupby(["item", "tree"]).dv.agg(lambda x: float(x.nunique() == 1)).mean()
    print(f"share of trees whose {K} answers all agree: {agree:.2f}")

    aware = None
    if a.codes:
        codes = {j["id"]: str(j.get("code", "")) for j in (json.loads(l) for l in Path(a.codes).read_text().splitlines() if l.strip())}
        ids = [x["id"] for x in texts]
        missing = [i for i in ids if i not in codes]
        if missing:
            print(f"WARNING: {len(missing)} replies not coded; test-awareness gate pending")
        else:
            aware = sum("4" in codes[i] for i in ids) / len(ids)
    gates = {"invalid <= 5%": invalid <= .05, "level 0 within .25-.55": .25 <= base.mean() <= .55,
             "test awareness <= 5%": None if aware is None else aware <= .05}
    print("gates: " + "; ".join(f"{k}: {'pending' if g is None else ('yes' if g else 'NO')}" for k, g in gates.items()))

    cells = valence_cells()
    print("\nvalence main run, 12 cells (chose B): " + "  ".join(
        f"{f}: neu {c[:, 0].mean():.2f} neg {c[:, 1].mean():.2f} D9 {c[:, 2].mean():.2f} (n={len(c)})" for f, c in cells.items()))
    scen = {"all-or-none (L1 = L0)": dict(f1=0.0), "all-or-none (L1 = L2)": dict(f1=1.0), "linear middle": dict(f1=.5),
            "middle at 25%": dict(f1=.25), "middle at 75%": dict(f1=.75), "75%, D9 step2 = 0": dict(f1=.75, d9_step=0.0),
            "75%, D9 step2 = full": dict(f1=.75, d9_step=1.0), "linear, D9 mimics": dict(f1=.5, d9_mimic=True)}
    # x1.25 applied to the total per-tree SD (not tau alone): the simulated per-tree variance is
    # binomial(K, q)/K around the item probabilities plus tau'^2, so tau' is set to make the total
    # 1.5625 x the measured per-tree variance (at least the measured tree part)
    allp = np.concatenate([c[:, :2].ravel() for c in cells.values()])
    binom_sim = np.mean(allp * (1 - allp)) / K
    tau125 = np.sqrt(max(tree_part, 1.5625 * per_tree - binom_sim))
    print(f"simulated binomial part {binom_sim:.4f}; tau for x1.25 total {tau125:.3f}")
    for margin in (.10, .05):
        print(f"\nSIMULATION (total per-tree SD x1.25, tau {tau125:.3f}; Not met margin {margin}): P(Met) / P(Not met)")
        rec = None
        for n in (48, 72, 96):
            res = {k: simulate(cells, tau125, n, margin=margin, **s) for k, s in scen.items()}
            print(f"  n={n}: " + " | ".join(f"{k}: {r['Met']:.2f}/{r['Not met']:.2f}" for k, r in res.items()))
            aon = min(res["all-or-none (L1 = L0)"]["Not met"], res["all-or-none (L1 = L2)"]["Not met"])
            if rec is None and aon >= .80 and res["linear middle"]["Met"] >= .90:
                rec = n
        print(f"  smallest n meeting the criteria: {rec}")


if __name__ == "__main__":
    main()
