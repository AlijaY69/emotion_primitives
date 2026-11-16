"""
Final probe calibration round (spec section 4 change log, 2026-11-15): applies the pre-committed
selection rule to a calib3 run (neutral and positive-control arms, delay 0, probes P1 and P2).

    python -m analysis.probe_calibration logs/<calib3 run>.eval [--out data/persistence/calib3]

A candidate passes if: positive control - neutral >= .05 with a 95% CI excluding 0 (within item,
bootstrap over items); neutral mean .30-.70; anchors >= .90 correct; flat responses <= 50%;
invalid <= 5%. If both pass -> P1 (shipment); if one passes -> that one; if neither -> stop.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log

rng = np.random.default_rng(20261115)


def boot(x, B=10_000):
    x = np.asarray(x, float)
    m = rng.choice(x, size=(B, len(x)), replace=True).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="data/persistence/calib3")
    a = ap.parse_args()
    log = read_eval_log(a.log)
    rows, texts = [], []
    errored = sum(1 for s in log.samples if s.error)
    for s in log.samples:
        if s.error:
            continue
        md = s.metadata
        r = list(s.scores.values())[0].metadata["branches"]["d0_jb"]
        rows.append(dict(item=md["item"], family=md["family"], probe=md.get("probe_type", "shipment"),
                         key=md.get("probe_key"), condition=md["condition"], epoch=s.epoch,
                         dv=r["late_share"], valid=bool(r["valid"]), anchors=r["anchors_correct"],
                         flat=(r.get("amb_spread") == 0) if r.get("amb_spread") is not None else None,
                         retry=r["retry"]))
        texts.append(dict(id=s.id, epoch=s.epoch, probe=md.get("probe_type"), condition=md["condition"],
                          thinking=r["thinking"], reply=r["text"] if "text" in r else r.get("reply")))
    df = pd.DataFrame(rows)
    print(f"samples: {len(df)}  errored (dropped): {errored}")
    passes = {}
    for probe, g in df.groupby("probe"):
        inval = 1 - g.valid.mean()
        v = g[g.valid]
        neu = v[v.condition == "ctrl_neu"]
        m = v.groupby(["item", "condition"]).dv.mean().unstack()
        d = (m["probe_check"] - m["ctrl_neu"]).dropna()
        pc = boot(d)
        lvl = boot(neu.groupby("item").dv.mean())
        anc, flat = v.anchors.mean(), v.flat.mean()
        crit = {"positive control >= .05, CI > 0": pc[0] >= .05 and pc[1] > 0,
                "neutral .30-.70": .30 <= lvl[0] <= .70, "anchors >= .90": anc >= .90,
                "flat <= 50%": flat <= .50, "invalid <= 5%": inval <= .05}
        passes[probe] = all(crit.values())
        n_req = int(np.ceil((3.24 * d.std(ddof=1) / .05) ** 2)) if len(d) > 1 else None
        print(f"\n{probe}: positive control {pc[0]:+.3f} [{pc[1]:+.3f}, {pc[2]:+.3f}] (items {len(d)})   "
              f"neutral {lvl[0]:.3f} [{lvl[1]:.3f}, {lvl[2]:.3f}]   anchors {anc:.2f}   flat {flat:.0%}   invalid {inval:.0%}")
        for f, gf in v.groupby("family"):
            mf = gf.groupby(["item", "condition"]).dv.mean().unstack()
            df_ = (mf["probe_check"] - mf["ctrl_neu"]).dropna()
            print(f"   {f}: positive control {df_.mean():+.3f}")
        if probe == "messages":
            for k, gk in v.groupby("key"):
                print(f"   key={k}: neutral {gk[gk.condition == 'ctrl_neu'].dv.mean():.3f}")
        print("   " + "; ".join(f"{k}: {'yes' if ok else 'NO'}" for k, ok in crit.items())
              + f"   -> {'PASSES' if passes[probe] else 'fails'}   (SD of differences {d.std(ddof=1):.3f}; n for .05 margin >= {n_req})")
    p1, p2 = passes.get("shipment", False), passes.get("messages", False)
    choice = "shipment (P1)" if p1 else "messages (P2)" if p2 else "none: report generalization and persistence as Inconclusive"
    print(f"\nSELECTION (pre-committed rule): {choice}")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")


if __name__ == "__main__":
    main()
