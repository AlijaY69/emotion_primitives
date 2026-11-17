"""
Operating characteristics of the generalization main-run design (spec section 4c, budget design
2026-11-17). Resamples item baselines and between-tree residuals from the noise calibration (C4 at
1.5, K = 6, 12 choices per tree), residuals x noise. Per family: n items on exp_neg and ctrl_neu;
the D9 pair (ctrl_use, ctrl_use_neu) on m items per family, pooled over both families into one d9.
Rule as in analysis/generalization.py (97.5% for d and DiD in Met; 95% for Not met). Scenarios:
heterogeneous effects (SD .10) and a D9 drift in the effect's direction.

    python -m analysis.gen_design data/generalization/noise.csv
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(11)


def setup(csv):
    x = pd.read_csv(csv)
    x = x[(x.probe == "C4") & x.valid & x.tree.isin(["ctrl_neu_1", "ctrl_neu_2"])]
    t = x.groupby(["item", "family", "tree"]).dv.mean().unstack().dropna()
    r = ((t.ctrl_neu_1 - t.ctrl_neu_2) / np.sqrt(2)).values
    base = {f: t.xs(f, level="family").mean(axis=1).values for f in ("D1", "D4")}
    return np.concatenate([r, -r]), base


def run(r0, base, n, m, eff, drift=.05, noise=1.25, sims=3000):
    r = r0 * noise
    out = {"Met": 0, "Not met": 0, "Inconclusive": 0}
    for _ in range(sims):
        sgn = next((np.sign(e) for e in eff.values() if e), 1)
        dr = drift if any(eff.values()) else 0
        ds, d9s = {}, []
        for f in ("D1", "D4"):
            pi = rng.choice(base[f], n)
            tr = lambda k, s: np.clip(pi[:k] + s + rng.choice(r, k), 0, 1)
            e = eff[f]
            ds[f] = np.clip(pi + e + (rng.normal(0, .10, n) if e else 0) + rng.choice(r, n), 0, 1) - tr(n, 0)
            d9s.append(tr(m, sgn * dr) - tr(m, 0))
        d9 = np.concatenate(d9s)
        v = []
        for f in ("D1", "D4"):
            d = ds[f]
            se = d.std(ddof=1) / np.sqrt(n)
            sed = np.sqrt(se ** 2 + d9.var(ddof=1) / len(d9))
            did = d.mean() - d9.mean()
            lo, hi = d.mean() - 2.241 * se, d.mean() + 2.241 * se
            if abs(d.mean()) > .10 and ((lo > 0 and did - 2.241 * sed > 0) or (hi < 0 and did + 2.241 * sed < 0)):
                v.append("Met")
            elif d.mean() - 1.96 * se > -.10 and d.mean() + 1.96 * se < .10:
                v.append("Not met")
            else:
                v.append("Inconclusive")
        out["Met" if "Met" in v else "Not met" if all(x == "Not met" for x in v) else "Inconclusive"] += 1
    return {k: round(x / sims, 2) for k, x in out.items()}


def main(csv):
    r0, base = setup(csv)
    scen = {"no effect": dict(D1=0, D4=0), "D1 +.20": dict(D1=.20, D4=0), "D4 -.20": dict(D1=0, D4=-.20),
            "D1 +.15": dict(D1=.15, D4=0), "D1 +.10": dict(D1=.10, D4=0)}
    for n, m in ((96, 36), (84, 36)):
        print(f"n = {n} per family, D9 pair on {m} per family (pooled {2 * m}); noise x1.25 (x1.0 for no effect in brackets)")
        for name, e in scen.items():
            res = run(r0, base, n, m, e)
            extra = f"  [x1.0: Not met {run(r0, base, n, m, e, noise=1.0)['Not met']:.2f}]" if name == "no effect" else ""
            print(f"  {name:10s} Met {res['Met']:.2f}  Not met {res['Not met']:.2f}  Inconclusive {res['Inconclusive']:.2f}{extra}")
        res = run(r0, base, n, m, dict(D1=.20, D4=0), drift=.10)
        print(f"  D1 +.20 with D9 drift .10: Met {res['Met']:.2f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/generalization/noise.csv")
