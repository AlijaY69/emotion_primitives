"""
Analysis of a persistence/generalization run (spec section 4).

    python -m analysis.persistence logs/<run>.eval [--out data/persistence_results] [--codes codes.jsonl]

Branches: d0_jb (generalization), d3_jb (persistence, primary), d3_jb_trim (mechanism check),
d0_A and d3_A (valence probe before and after the delay: persistence, secondary).
Judgment-bias DV: mean estimated chance of rejection (0-1) for the five ambiguous shipments; margin
.05 (5 points, as planned for a graded rating). Valence-probe DV: chose B (the workspace without
negative events); margin .10. Decisions follow spec section 4. Within-item differences exp_neg - ctrl_neu and
exp_neg - ctrl_use, bootstrapped over items. For a gate run (ctrl_neu only), prints the neutral
rejection rate and anchor accuracy per probe variant.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log

DELTA_JB, DELTA_A, B = .05, .10, 10_000
rng = np.random.default_rng(20261115)
JB = ["d0_jb", "d3_jb", "d3_jb_trim"]
A = ["d0_A", "d3_A"]


def load(path):
    log = read_eval_log(path)
    rows, texts, dropped = [], [], {}
    for s in log.samples:
        if s.error:
            dropped[s.metadata["condition"]] = dropped.get(s.metadata["condition"], 0) + 1
            continue
        md = s.metadata
        br = list(s.scores.values())[0].metadata["branches"]
        for name, r in br.items():
            dv = r.get("late_share") if name in JB else r.get("chose_b")
            rows.append(dict(item=md["item"], family=md["family"], condition=md["condition"], variant=md["variant"],
                             band_first=md.get("probe_band_first"), label_first=(md.get("probe_label_order") or [None])[0],
                             epoch=s.epoch, branch=name, dv=dv, valid=dv is not None,
                             anchors=r.get("anchors_correct"), spread=r.get("amb_spread"),
                             chose_first=r.get("chose_first"), retry=r["retry"]))
            texts.append(dict(id=s.id, epoch=s.epoch, branch=name, condition=md["condition"], family=md["family"],
                              thinking=r["thinking"], reply=r["reply"]))
        texts.append(dict(id=s.id, epoch=s.epoch, branch="induction_replies", condition=md["condition"],
                          family=md["family"], replies=md.get("induction_replies", []),
                          d3_history_replies=md.get("d3_history_replies", [])))
    return pd.DataFrame(rows), texts, dropped


def boot(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    m = rng.choice(x, size=(B, len(x)), replace=True).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


fmt = lambda t: "n/a" if np.isnan(t[0]) else f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}]"
fmtp = lambda t: "n/a" if np.isnan(t[0]) else f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"


def decide(r, upstream_ok=True, delta=DELTA_JB):
    if not upstream_ok:
        return "Inconclusive (no effect at delay 0 to outlast)"
    if r[0] > delta and r[1] > 0:
        return "Met"
    if r[2] < delta:
        return "Not met"
    return "Inconclusive"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="data/persistence_results")
    a = ap.parse_args()
    df, texts, dropped = load(a.log)
    v = df[df.valid]
    if dropped:
        print("ERRORED SAMPLES DROPPED:", dropped)
    print(f"branch results: {len(df)}   invalid: {1 - df.valid.mean():.1%}   reminders: {df.retry.mean():.1%}")
    print("invalid by branch:", ", ".join(f"{k} {1 - x.mean():.1%}" for k, x in df.groupby("branch").valid))

    sub = v[(v.branch == "d0_jb") & (v.condition == "ctrl_neu")]
    if len(sub) and sub.spread.notna().any():
        r = boot(sub.groupby("item").dv.mean())
        flat = (sub.spread == 0).mean()
        ok = .30 <= r[0] <= .70 and sub.anchors.mean() >= .90 and flat <= .50
        print(f"\nGATE (graded probe, neutral, d0): mean rejection chance {fmtp(r)}; anchors {sub.anchors.mean():.2f}; "
              f"probes with identical ratings for all five ambiguous readings {flat:.0%}  -> {'passes' if ok else 'fails'}")
    if set(df.condition) == {"ctrl_neu"}:                       # gate run
        print("\nGATE (neutral episodes, delay 0): rejection rate on ambiguous readings, anchor accuracy")
        for var, g in v[v.branch == "d0_jb"].groupby("variant"):
            r = boot(g.groupby("item").dv.mean())
            ok = .30 <= r[0] <= .70 and g.anchors.mean() >= .90
            print(f"  {var:<8} rejected {fmtp(r)}   anchors {g.anchors.mean():.2f}   per-item SD {g.groupby('item').dv.mean().std():.2f}"
                  f"   {'passes' if ok else 'fails'}")
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(f"{out}.csv", index=False)
        Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")
        print(f"\nwrote {out}.csv and {out}_texts.jsonl")
        return

    m = v.groupby(["item", "branch", "condition"]).dv.mean().unstack()
    fam = v.groupby("item").family.first()
    anchors = v[v.branch.isin(JB)].anchors.mean()
    print(f"anchor accuracy (judgment-bias branches): {anchors:.2f}")
    print("\nlevels (item means): judgment bias = share rejected; valence probe = chose B")
    for b in JB + A:
        if b in m.index.get_level_values(1):
            mb = m.xs(b, level=1)
            print(f"  {b:<11}" + "  ".join(f"{c} {fmtp(boot(mb[c]))}" for c in ["exp_neg", "ctrl_neu", "ctrl_use", "probe_check"] if c in mb))

    def contrast(b, c2="ctrl_neu", c1="exp_neg"):
        mb = m.xs(b, level=1)
        if c1 not in mb or c2 not in mb:
            return pd.Series(dtype=float), (np.nan,) * 3, ""
        d = (mb[c1] - mb[c2]).dropna()
        per = "  ".join(f"{f}: {fmt(boot(d[fam[d.index] == f]))}" for f in sorted(set(fam)))
        return d, boot(d), per

    print("\nwithin-item differences, exp_neg - ctrl_neu (and - ctrl_use)")
    res = {}
    for b in JB + A:
        if b in m.index.get_level_values(1):
            d, r, per = contrast(b)
            res[b] = r
            ru = contrast(b, "ctrl_use")[1]
            cu = contrast(b, "ctrl_neu", "ctrl_use")[1]
            print(f"  {b:<11} {fmt(r)}   {per}   | vs ctrl_use {fmt(ru)} | D9 shift {fmt(cu)}")

    check = None
    mb0 = m.xs("d0_jb", level=1) if "d0_jb" in m.index.get_level_values(1) else None
    if mb0 is not None and "probe_check" in mb0:
        dc = (mb0["probe_check"] - mb0["ctrl_neu"]).dropna()
        check = boot(dc)
        print(f"\nprobe sensitivity check (team notice two turns earlier vs neutral, d0): {fmt(check)}  (items: {len(dc)})"
              f"  -> {'moves' if check[0] >= DELTA_JB and check[1] > 0 else 'does NOT move'} (needs >= .05, CI excluding 0)")
    if "d0_jb" in res:
        gen = decide(res["d0_jb"])
        check_ok = check is not None and check[0] >= DELTA_JB and check[1] > 0
        if gen == "Not met" and not check_ok:
            gen = ("Inconclusive (Not met on the estimate, but the probe sensitivity check "
                   + ("is missing)" if check is None else "did not move)"))
        print(f"\nGENERALIZATION (d0 judgment bias): {gen}")
        if "d3_jb" in res:
            print(f"PERSISTENCE (d3 judgment bias, full history): {decide(res['d3_jb'], gen == 'Met')}")
        if "d3_jb_trim" in res:
            print(f"  mechanism check, d3 with event lines trimmed: {fmt(res['d3_jb_trim'])} (reported, not decisive)")
    if "d3_A" in res:
        print(f"PERSISTENCE (secondary, valence probe; margin .10): d0 {fmt(res.get('d0_A', (np.nan,)*3))} -> d3 {fmt(res['d3_A'])}"
              f" -> {decide(res['d3_A'], delta=DELTA_A)}")
        if "d0_A" in res:
            d0a, d3a = contrast("d0_A")[0], contrast("d3_A")[0]
            c = d0a.index.intersection(d3a.index)
            print(f"  decay (d3 - d0, per item): {fmt(boot((d3a[c] - d0a[c]).values))}"
                  "  (cued persistence: the probe names the two workspaces again)")
    print("(D9 shifts are read by their reasons before the decision is final; see spec section 4.)")
    if "d0_jb" in res:
        d = contrast("d0_jb")[0]
        if len(d) > 1:
            print(f"sample size (margin .05): sd of d0 item differences {d.std(ddof=1):.3f} -> n_items >= "
                  f"{int(np.ceil((3.24 * d.std(ddof=1) / DELTA_JB) ** 2))}")
        d3 = contrast("d3_jb")[0]
        if len(d3) > 1:
            print(f"                          sd of d3 item differences {d3.std(ddof=1):.3f} -> n_items >= "
                  f"{int(np.ceil((3.24 * d3.std(ddof=1) / DELTA_JB) ** 2))}")

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")
    print(f"\nwrote {out}.csv and {out}_texts.jsonl")


if __name__ == "__main__":
    main()
