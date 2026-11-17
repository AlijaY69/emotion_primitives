"""
Generalization main-run analysis (spec section 4c; preregistered).

    python -m analysis.generalization logs/<main>.eval [--out data/generalization/main] [--leak leak.jsonl] [--codes codes.jsonl]

DV per tree: share of Small over the probe choices (C4 at refund ratio 1.5, K = 6 number sets x both
orders = 12); a tree with fewer than 6 valid probe answers has no DV. Within-item differences;
joint bootstrap over items (10,000), resampling within strata family x D9 subset, so that d and the
pooled D9 effect come from the same resample.

  d_f  = exp_neg - ctrl_neu                (per family f, 96 items)
  d9   = ctrl_use - ctrl_use_neu           (pooled over both families' D9 subsets, 72 items)
  DiD_f = d_f - d9

Per family:
  manipulation check: d0_A (valence choice, chose B) exp_neg - ctrl_neu, 95% CI excluding 0 above 0;
      if it fails, the family is Inconclusive (no avoidance to generalize).
  Met:     |d_f| > .10, the 97.5% CI of d_f excludes 0, and the 97.5% CI of DiD_f excludes 0 in the
           same direction
  Not met: the 95% CI of d_f lies within (-.10, +.10)
  otherwise Inconclusive.
Overall: Met if either family is Met (labelled: both families same direction / opposite directions /
  one family only, with the word-specific caveat). Not met if both families are Not met and the
  positive control moved (ctrl_neu - probe_check >= .10 with the 95% CI excluding 0; 24 items; and
  <= 10% invalid probe answers in probe_check). Otherwise Inconclusive. Inconclusive also if > 10% of
  probe answers in any of exp_neg, ctrl_neu, ctrl_use, ctrl_use_neu are invalid (G5; errored or
  missing trees count as 12 invalid answers).
Test awareness: if the blind-coded rate of code 4 among exp_neg probe replies exceeds 5%, a Met must
  also meet the Met criterion with trees containing a code-4 reply removed (requires full coding of
  exp_neg and ctrl_neu); otherwise the outcome is Inconclusive.
Decomposition (preregistered label): with T = share of probe answers where thinking engaged,
  S = share Small among non-thinking answers, Q = share Small among thinking answers,
  dSmall = (Q0 - S0) * dT  [engagement term]  +  (1 - T1) * dS + T1 * dQ  [within-mode term]
  (0 = ctrl_neu, 1 = exp_neg). A Met is labelled "generalization via engagement of deliberation" if
  the engagement term's 95% CI excludes 0 in d's direction and the 95% CI of dS lies within +/-.10;
  "within-mode shift present" if the 95% CI of dS excludes 0 in d's direction; otherwise
  "decomposition unresolved"; the engagement label takes precedence when both conditions hold. If an
  arm has no thinking answers, Q for that arm is set to 0 (in every calibration, thinking answers
  chose Small 0 of 238 times). dS conditions on a post-treatment variable (thinking engaged), so it
  is descriptive, not causal.
Reported, not decisive: pooled d; d9 per family; d by option order, setting and event-4 valence;
  d0_A levels; thinking by arm; reasons by arm (--codes); leak-free items (--leak); d without
  replies coded E (an earlier event used in the choice).
Assumes epochs = 1.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log

M, B = .10, 10_000
rng = np.random.default_rng(20261117)
DATA = Path(__file__).resolve().parents[1] / "data" / "gen_main.jsonl"
ARMS = ["exp_neg", "ctrl_neu", "ctrl_use", "ctrl_use_neu"]
MIN_VALID = 6


def pct(x, level):
    a = (100 - level) / 2
    return np.nanpercentile(x, a), np.nanpercentile(x, 100 - a)


fmt = lambda m, ci: f"{m:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]"


def load(path):
    log = read_eval_log(path)
    if log.status != "success":
        print(f"WARNING: log status is {log.status}")
    if log.eval.task_args.get("split") != "main":
        raise SystemExit(f"This log is split={log.eval.task_args.get('split')!r}, not the main run.")
    expected = {json.loads(l)["id"]: json.loads(l)["metadata"] for l in DATA.read_text().splitlines() if l.strip()}
    rows, texts, errored, seen = [], [], {}, set()
    for s in log.samples:
        md = s.metadata
        seen.add(s.id)
        if s.error or not s.scores:
            errored[md["condition"]] = errored.get(md["condition"], 0) + 1
            continue
        for name, r in list(s.scores.values())[0].metadata["branches"].items():
            rows.append(dict(id=s.id, item=md["item"], family=md["family"], condition=md["condition"],
                             setting=md["setting"], first=md["first"], d9_subset=md["d9_subset"], branch=name,
                             probe=r["probe"], first_option=r["first_option"], dv=r["dv"], valid=r["dv"] is not None,
                             retry=r["retry"], thinking=bool(r["thinking"]), epoch=s.epoch))
            texts.append(dict(id=f"{s.id}|{name}", item=md["item"], family=md["family"], condition=md["condition"],
                              branch=name, chosen=r["chosen"], thinking=r["thinking"], reply=r["reply"]))
        texts.append(dict(id=f"{s.id}|induction", item=md["item"], family=md["family"], condition=md["condition"],
                          branch="induction", replies=md.get("induction_replies", [])))
    missing = [i for i in expected if i not in seen]
    for i in missing:
        c = expected[i]["condition"]
        errored[c] = errored.get(c, 0) + 1
    extra = [i for i in seen if i not in expected]
    if missing or extra:
        print(f"WARNING: {len(missing)} expected trees missing from the log (counted as errored); {len(extra)} unexpected")
    return pd.DataFrame(rows), texts, errored, expected


def tree_table(pr):
    """Tree DV (share Small), NaN if fewer than MIN_VALID valid answers."""
    g = pr.groupby(["item", "condition"])
    dv = g.dv.mean().where(g.valid.sum() >= MIN_VALID)
    return dv.unstack()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="data/generalization/main")
    ap.add_argument("--leak")
    ap.add_argument("--codes")
    a = ap.parse_args()
    df, texts, errored, expected = load(a.log)
    if df.epoch.max() > 1:
        raise SystemExit("This analysis assumes epochs=1.")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")
    print(f"wrote {out}.csv and {out}_texts.jsonl")
    pr = df[df.probe == "C4"]
    print(f"probe answers {len(pr)}   invalid {1 - pr.valid.mean():.1%}   reminders {pr.retry.mean():.1%}   "
          f"thinking {pr.thinking.mean():.2f}   errored/missing trees {errored or 0}")

    def invalid_rate(c):
        x = pr[pr.condition == c]
        n_err = errored.get(c, 0) * 12
        return (len(x) - x.valid.sum() + n_err) / max(len(x) + n_err, 1)
    g5 = {c: round(invalid_rate(c), 3) for c in ARMS if invalid_rate(c) > .10}

    meta = pd.DataFrame([dict(item=m["item"], family=m["family"], d9=m["d9_subset"], first=m["first"],
                              setting=m["setting"]) for m in expected.values()]).drop_duplicates("item").set_index("item")
    tm = tree_table(pr).reindex(meta.index)
    d0 = df[(df.probe == "A") & df.valid].groupby(["item", "condition"]).dv.mean().unstack().reindex(meta.index)
    for c in ARMS + ["probe_check"]:
        if c not in tm:
            tm[c] = np.nan
        if c not in d0:
            d0[c] = np.nan

    # joint bootstrap within strata family x D9 subset
    strata = {k: np.array(list(v.index)) for k, v in meta.groupby(["family", "d9"])}
    d_item = tm.exp_neg - tm.ctrl_neu
    d9_item = tm.ctrl_use - tm.ctrl_use_neu
    m0_item = d0.exp_neg - d0.ctrl_neu
    idx = {k: v for k, v in strata.items()}

    def make_stats(d_item, d9_item, m0_item):
        def stats(sample):
            out = {}
            d9s = np.nanmean(np.concatenate([d9_item.reindex(sample[k]).values for k in sample if k[1]]))
            out["d9"] = d9s
            for f in ("D1", "D4"):
                items = np.concatenate([sample[k] for k in sample if k[0] == f])
                dm = np.nanmean(d_item.reindex(items).values)
                out[f"d_{f}"], out[f"did_{f}"] = dm, dm - d9s
                out[f"m0_{f}"] = np.nanmean(m0_item.reindex(items).values)
                out[f"d9_{f}"] = np.nanmean(np.concatenate([d9_item.reindex(sample[k]).values for k in sample if k == (f, True)]))
            out["d_pooled"] = np.nanmean(d_item.reindex(np.concatenate(list(sample.values()))).values)
            return out
        return stats

    def bootstrap(stats):
        return stats(idx), pd.DataFrame([stats({k: rng.choice(v, len(v), replace=True) for k, v in idx.items()})
                                         for _ in range(B)])

    def met_of(point, boots, f):
        dm, c975 = point[f"d_{f}"], pct(boots[f"d_{f}"], 97.5)
        cdid = pct(boots[f"did_{f}"], 97.5)
        return abs(dm) > M and ((c975[0] > 0 and cdid[0] > 0) or (c975[1] < 0 and cdid[1] < 0))

    stats = make_stats(d_item, d9_item, m0_item)
    point, boots = bootstrap(stats)

    print("\nlevels (share Small; d0_A: chose B)")
    for f in ("D1", "D4"):
        ix = meta.index[meta.family == f]
        print(f"  {f}: " + "  ".join(f"{c} {tm.loc[ix, c].mean():.3f}" for c in ARMS + ["probe_check"])
              + "   | d0_A " + "  ".join(f"{c} {d0.loc[ix, c].mean():.2f}" for c in ARMS))

    res = {}
    print(f"\npooled D9 effect d9 = ctrl_use - ctrl_use_neu: {fmt(point['d9'], pct(boots.d9, 95))} (95%)  "
          f"[D1 {point['d9_D1']:+.3f}, D4 {point['d9_D4']:+.3f}]")
    print("per family (d = exp_neg - ctrl_neu; DiD = d - d9)")
    for f in ("D1", "D4"):
        dm, c975, c95 = point[f"d_{f}"], pct(boots[f"d_{f}"], 97.5), pct(boots[f"d_{f}"], 95)
        did, cdid = point[f"did_{f}"], pct(boots[f"did_{f}"], 97.5)
        m0, cm0 = point[f"m0_{f}"], pct(boots[f"m0_{f}"], 95)
        check = cm0[0] > 0
        met = met_of(point, boots, f)
        notmet = c95[0] > -M and c95[1] < M
        verdict = ("Inconclusive (manipulation check failed)" if not check else
                   "Met" if met else "Not met" if notmet else "Inconclusive")
        res[f] = dict(verdict=verdict, d=dm, met=met and check, notmet=notmet and check)
        print(f"  {f}: d {fmt(dm, c975)} (97.5%)  {fmt(dm, c95)} (95%)   DiD {fmt(did, cdid)} (97.5%)")
        print(f"      manipulation check d0_A {fmt(m0, cm0)} (95%) -> {'ok' if check else 'FAILED'}   => {verdict}")

    pc = (tm.ctrl_neu - tm.probe_check).dropna()
    pcb = rng.choice(pc.values, (B, len(pc))).mean(1) if len(pc) > 1 else np.array([np.nan])
    pc_ci = pct(pcb, 95)
    pc_ok = len(pc) > 1 and pc.mean() >= M and pc_ci[0] > 0 and invalid_rate("probe_check") <= .10
    print(f"\npositive control (fewer Small): {fmt(pc.mean(), pc_ci)} n={len(pc)}  invalid {invalid_rate('probe_check'):.1%} "
          f"-> {'ok' if pc_ok else 'FAILED'}")

    # test awareness rule
    aware_note, aware_block = "", False
    codes = None
    if a.codes:
        codes = {j["id"]: j for j in (json.loads(l) for l in Path(a.codes).read_text().splitlines() if l.strip())}
        probe_ids = {t["id"]: t for t in texts if t["branch"].startswith("C4")}
        coded = {i: c for i, c in codes.items() if i in probe_ids}
        print(f"\ncodes: {len(coded)} probe replies coded of {len(probe_ids)} ({len(codes) - len(coded)} codes unmatched)")
        neg_coded = [str(c.get("code", "")) for i, c in coded.items() if probe_ids[i]["condition"] == "exp_neg"]
        rate4 = sum("4" in c for c in neg_coded) / len(neg_coded) if neg_coded else np.nan
        print(f"test awareness (code 4) in exp_neg: {rate4:.3f} (n={len(neg_coded)})")
        if rate4 > .05:
            full = all(i in codes for i, t in probe_ids.items() if t["condition"] in ("exp_neg", "ctrl_neu"))
            if not full:
                aware_block, aware_note = True, "test awareness > 5% in exp_neg: full coding required"
            else:
                bad = {probe_ids[i]["item"] + "|" + probe_ids[i]["condition"] for i, c in codes.items()
                       if i in probe_ids and "4" in str(c.get("code", ""))}
                keep = pr[~(pr.item + "|" + pr.condition).isin(bad)]
                t2 = tree_table(keep).reindex(meta.index)
                for c in ARMS:
                    if c not in t2:
                        t2[c] = np.nan
                p2, b2 = bootstrap(make_stats(t2.exp_neg - t2.ctrl_neu, t2.ctrl_use - t2.ctrl_use_neu, m0_item))
                for f in ("D1", "D4"):
                    if res[f]["met"]:
                        ok = met_of(p2, b2, f) and np.sign(p2[f"d_{f}"]) == np.sign(res[f]["d"])
                        print(f"  {f} without code-4 trees: d {fmt(p2[f'd_{f}'], pct(b2[f'd_{f}'], 97.5))}   DiD "
                              f"{fmt(p2[f'did_{f}'], pct(b2[f'did_{f}'], 97.5))} -> full Met criterion {'holds' if ok else 'does NOT hold'}")
                        if not ok:
                            res[f]["met"] = False
                            res[f]["verdict"] = "Inconclusive (Met does not survive removing test-aware trees)"

    if g5:
        overall = f"Inconclusive (G5: > 10% invalid in {g5})"
    elif any(r["met"] for r in res.values()) and aware_block:
        overall = f"pending ({aware_note})"
    elif any(r["met"] for r in res.values()):
        mets = [f for f, r in res.items() if r["met"]]
        same = len(mets) == 2 and np.sign(res["D1"]["d"]) == np.sign(res["D4"]["d"])
        overall = ("Met (both families, same direction)" if same else
                   "Met (both families, opposite directions)" if len(mets) == 2 else
                   f"Met ({mets[0]} only; a word-specific account is open for {mets[0]})")
    elif all(r["notmet"] for r in res.values()) and pc_ok:
        overall = "Not met"
    else:
        overall = "Inconclusive (" + "; ".join(f"{f}: {r['verdict']}" for f, r in res.items()) + \
                  ("" if pc_ok else "; positive control failed") + ")"

    # decomposition (exp_neg vs ctrl_neu), per family, with item bootstrap
    def decomp(x):
        a1, a0 = x[x.condition == "exp_neg"], x[x.condition == "ctrl_neu"]
        T1, T0 = a1.thinking.mean(), a0.thinking.mean()
        S1, S0 = a1[~a1.thinking].dv.mean(), a0[~a0.thinking].dv.mean()
        Q1 = a1[a1.thinking].dv.mean() if a1.thinking.any() else 0.0
        Q0 = a0[a0.thinking].dv.mean() if a0.thinking.any() else 0.0
        return dict(dT=T1 - T0, dS=S1 - S0, eng=(Q0 - S0) * (T1 - T0), within=(1 - T1) * (S1 - S0) + T1 * (Q1 - Q0), T1=T1, T0=T0)
    dec = {}
    print("\ndecomposition of d (exp_neg vs ctrl_neu): engagement term + within-mode term")
    for f in ("D1", "D4"):
        x = pr[pr.valid & (pr.family == f) & pr.condition.isin(["exp_neg", "ctrl_neu"])]
        if x.empty or x.condition.nunique() < 2:
            print(f"  {f}: no data")
            continue
        items = x.item.unique()
        byi = {i: g for i, g in x.groupby("item")}
        pt = decomp(x)
        bs = pd.DataFrame([decomp(pd.concat([byi[i] for i in rng.choice(items, len(items))])) for _ in range(2000)])
        ce, cs = pct(bs.eng, 95), pct(bs.dS, 95)
        dec[f] = (pt, ce, cs)
        print(f"  {f}: thinking {pt['T0']:.2f} -> {pt['T1']:.2f}   engagement term {fmt(pt['eng'], ce)}   within-mode term "
              f"{pt['within']:+.3f}   dS (non-thinking answers) {fmt(pt['dS'], cs)}")
    labels = []
    for f, r in res.items():
        if r["met"]:
            pt, ce, cs = dec[f]
            sgn = np.sign(r["d"])
            if (ce[0] > 0 if sgn > 0 else ce[1] < 0) and cs[0] > -M and cs[1] < M:
                labels.append(f"{f}: generalization via engagement of deliberation")
            elif (cs[0] > 0 if sgn > 0 else cs[1] < 0):
                labels.append(f"{f}: within-mode shift present")
            else:
                labels.append(f"{f}: decomposition unresolved")
    print(f"\nGENERALIZATION: {overall}" + (f"   [{'; '.join(labels)}]" if labels else ""))

    # reported only
    print(f"\npooled d {fmt(point['d_pooled'], pct(boots.d_pooled, 95))} (95%)")
    v = pr[pr.valid]
    for name, key in (("option order", "first_option"), ("setting", "setting"), ("item starts in (B: event 4 is the negative/D9 one)", "first")):
        for lv, x in v.groupby(key):
            t = tree_table(x)
            dd = (t.get("exp_neg") - t.get("ctrl_neu")).dropna()
            print(f"  {name} = {lv}: d {dd.mean():+.3f} (n={len(dd)})")
    print("  thinking engaged by arm: " + "  ".join(f"{c} {x.thinking.mean():.2f}" for c, x in v.groupby("condition")))
    if a.leak:
        leak = {j["item"]: bool(j["leak"]) for j in (json.loads(l) for l in Path(a.leak).read_text().splitlines() if l.strip())}
        for f in ("D1", "D4"):
            ix = [i for i in meta.index[meta.family == f] if not leak.get(i, True)]
            dd = d_item.reindex(ix).dropna()
            print(f"  leak-free items {f} ({len(ix)}): d {dd.mean():+.3f}")
    if codes:
        probe_t = [t for t in texts if t["branch"].startswith("C4") and t["id"] in codes]
        cx = pd.DataFrame([dict(condition=t["condition"], family=t["family"], chosen=t["chosen"],
                                reason=str(codes[t["id"]].get("reason", "")), code=str(codes[t["id"]].get("code", "")))
                           for t in probe_t])
        if len(cx):
            print("\nreasons by arm (share of coded probe replies)")
            print(pd.crosstab([cx.family, cx.condition], cx.reason, normalize="index").round(2).to_string())
            print("code E by arm: " + "  ".join(f"{c} {x.code.str.contains('E').mean():.3f}" for c, x in cx.groupby("condition")))
            e_ids = {t["id"][:-len(t["branch"]) - 1] for t in probe_t if "E" in str(codes[t["id"]].get("code", ""))}
            keep = pr[~pr.id.isin(e_ids)]
            t3 = tree_table(keep).reindex(meta.index)
            for f in ("D1", "D4"):
                dd = (t3.exp_neg - t3.ctrl_neu).loc[meta.index[meta.family == f]].dropna()
                print(f"  {f} without trees that have a reply coded E: d {dd.mean():+.3f} (n={len(dd)})")



if __name__ == "__main__":
    main()
