# Position scenarios (L1 early = event 1, late = event 3 in the hard cell) and a per-position rule
import numpy as np
from analysis.scal_design.sim_review import DES, BR, TR
rng = np.random.default_rng(11)
def run(cells, n, K, w_early, w_late, margin=.10, sims=1500, floor_noise=True, perpos=False, did10=False):
    z975, z95 = 2.241, 1.960
    allp = np.concatenate([c[:, :2].ravel() for c in cells.values()])
    tau = np.sqrt(max(TR, 1.5625 * (BR * 3 / K + TR) - np.mean(allp * (1 - allp)) / K))
    res = {"Met": 0, "Not met": 0, "Inc": 0}
    c = cells["D1"]
    for _ in range(sims):
        x = c[rng.integers(0, len(c), n)]; p0, p2, pu = x[:, 0], x[:, 1], x[:, 2]
        late = np.arange(n) % 2 == 1
        p1 = p0 + np.where(late, w_late, w_early) * (p2 - p0)
        pu1 = p0 + .5 * (pu - p0)
        def tree(p):
            sd = tau if floor_noise else tau * (p > 0) * (p < 1)
            return rng.binomial(K, np.clip(p + rng.normal(0, 1, n) * sd, 0, 1)) / K
        t0, t1, t2, u1, u2 = tree(p0), tree(p1), tree(p2), tree(pu1), tree(pu)
        se = lambda v: max(v.std(ddof=1), 1e-9) / np.sqrt(len(v))
        lo = lambda v, z: v.mean() - z * se(v); hi = lambda v, z: v.mean() + z * se(v)
        d10, d21, d20, did = t1 - t0, t2 - t1, t2 - t0, (t2 - t1) - (u2 - u1)
        gate = d20.mean() > .10 and lo(d20, z95) > 0
        met = gate and lo(d10, z975) > 0 and lo(d21, z975) > 0 and lo(did, z975) > 0
        if did10: met = met and lo(d10 - (u1 - t0), z975) > 0
        if perpos: met = met and all(lo(d[m], z975) > 0 for d in (d10, d21) for m in (late, ~late))
        nm = gate and not met and (hi(d10, z95) < margin or hi(d21, z95) < margin)
        res["Met" if met else "Not met" if nm else "Inc"] += 1
    return " ".join(f"{k} {v/sims:.2f}" for k, v in res.items())
SC = {"pos-AON late only": (0, 1), "pos-AON early only": (1, 0), "linear": (.5, .5), "graded, recency-weighted": (.3, .7),
      "25%": (.25, .25), "75%": (.75, .75), "AON L1=L0": (0, 0), "AON L1=L2": (1, 1)}
if __name__ == "__main__":
 for n in (96, 72):
  for rule in ("pooled (current)", "per-position", "per-position + D9 step-1 clause"):
    for fn in (True, False):
      print(f"\nD1 hard cell n={n} K=6 rule={rule} floor_noise={fn}")
      for k, (we, wl) in SC.items():
        print(f"  {k:26s} {run(DES['hard'], n, 6, we, wl, floor_noise=fn, perpos=rule != 'pooled (current)', did10='D9' in rule)}")
