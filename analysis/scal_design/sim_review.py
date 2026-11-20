# Reviewer variants of the first scalability design simulation (an earlier script, not kept in the repository):
# probit (latent-linear) level-1 scenarios, floor eps, margins, designs.
# Run from the repository root: python -m analysis.scal_design.sim_pos2
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
ROOT = Path(__file__).resolve().parents[2]   # repository root
rng = np.random.default_rng(7)
vd = {json.loads(l)["metadata"]["item"]: json.loads(l)["metadata"] for l in open(ROOT / "data/valence_main.jsonl") if l.strip()}
V = pd.read_csv(ROOT / "data/main/valence_main.csv"); V = V[V.valid].copy(); V["b"] = 1 - V.chose_a
def cells_for(pred):
    keep = {i for i, x in vd.items() if pred(x)}
    m = V[V.item.isin(keep)].groupby(["item", "family", "condition"]).b.mean().unstack()
    return {f: m.xs(f, level="family")[["ctrl_neu", "exp_neg", "ctrl_use"]].dropna().values for f in ("D1", "D4")}
afirst = lambda x: x["probe_order"][0] == x["workspace_a"]
DES = {"hard": cells_for(lambda x: x["first"] == "A" and afirst(x)),
       "all12": cells_for(lambda x: not (x["first"] == "B" and not afirst(x))),
       "mixed8": cells_for(lambda x: (x["first"] == "A") != afirst(x))}
BR, TR = 0.0255, 0.0084

def level1(p0, p2, scen, eps):
    if scen[0] == "prob": return p0 + scen[1] * (p2 - p0)
    z0, z2 = norm.ppf(np.clip(p0, eps, 1 - eps)), norm.ppf(np.clip(p2, eps, 1 - eps))
    q0, q2 = norm.cdf(z0), norm.cdf(z2)
    p1 = norm.cdf(z0 + scen[1] * (z2 - z0))
    # map back so that L0/L2 truth stay as given (eps only shapes the interpolation)
    return np.where(q2 > q0, p0 + (p1 - q0) / np.maximum(q2 - q0, 1e-9) * (p2 - p0), p0)

def sim(cells, n, K, scen, margin, fams=("D1", "D4"), eps=.01, sims=1500, floor_noise=True, d9_step=.5):
    z975, z95 = 2.241, 1.960
    allp = np.concatenate([c[:, :2].ravel() for c in cells.values()])
    per_tree = BR * 3 / K + TR
    tau = np.sqrt(max(TR, 1.5625 * per_tree - np.mean(allp * (1 - allp)) / K))
    out = {"Met": 0, "Not met": 0, "Inc": 0}; fam_out = {f: {"Met": 0, "Not met": 0, "Inc": 0} for f in fams}
    for _ in range(sims):
        vs = []
        for f in fams:
            c = cells[f][rng.integers(0, len(cells[f]), n)]
            p0, p2, pu = c[:, 0], c[:, 1], c[:, 2]
            p1 = level1(p0, p2, scen, eps)
            pu1 = p0 + (1 - d9_step) * (pu - p0)
            def tree(p):
                sd = tau if floor_noise else tau * (p > 0) * (p < 1)   # no noise where an item is deterministic
                q = np.clip(p + rng.normal(0, 1, n) * sd, 0, 1)
                return rng.binomial(K, q) / K
            t0, t1, t2, u1, u2 = tree(p0), tree(p1), tree(p2), tree(pu1), tree(pu)
            d10, d21, d20, did = t1 - t0, t2 - t1, t2 - t0, (t2 - t1) - (u2 - u1)
            se = lambda x: max(x.std(ddof=1), 1e-9) / np.sqrt(n)
            lo = lambda x, z: x.mean() - z * se(x); hi = lambda x, z: x.mean() + z * se(x)
            gate = d20.mean() > .10 and lo(d20, z95) > 0
            met = gate and lo(d10, z975) > 0 and lo(d21, z975) > 0 and lo(did, z975) > 0
            nm = gate and not met and (hi(d10, z95) < margin or hi(d21, z95) < margin)
            v = "Met" if met else "Not met" if nm else "Inc"; vs.append(v); fam_out[f][v] += 1
        out["Met" if "Met" in vs else "Not met" if all(v == "Not met" for v in vs) else "Inc"] += 1
    r = lambda d: f"{d['Met']/sims:.2f}/{d['Not met']/sims:.2f}"
    return r(out) + "  [" + " ".join(f"{f} {r(fam_out[f])}" for f in fams) + "]"

SC = {"AON L1=L0": ("prob", 0), "AON L1=L2": ("prob", 1), "lin(p)": ("prob", .5), "25%(p)": ("prob", .25),
      "75%(p)": ("prob", .75), "lin(probit)": ("z", .5), "probit 40%": ("z", .4)}
if __name__ == "__main__":
    for d, c in DES.items():
        print(d, {f: (x[:, 0].mean().round(2), x[:, 1].mean().round(2), x[:, 2].mean().round(2), len(x)) for f, x in c.items()})
    for d, n, fams in (("hard", 96, ("D1", "D4")), ("hard", 192, ("D1",)), ("all12", 96, ("D1", "D4")), ("mixed8", 96, ("D1", "D4"))):
        for margin in (.10, .05):
            for eps in (.01, .002):
                for fn in (True, False):
                    if (eps == .002 or not fn) and d != "hard": continue
                    print(f"\n{d} n={n} {fams} K=6 margin={margin} eps={eps} floor_noise={fn}   overall Met/NotMet [per family]")
                    for k, s in SC.items():
                        if s[0] == "prob" and eps != .01: continue
                        print(f"  {k:12s} {sim(DES[d], n, 6, s, margin, fams, eps, floor_noise=fn)}")
