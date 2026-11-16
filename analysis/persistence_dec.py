"""
Decoupled persistence analysis (spec section 4b).

    python -m analysis.persistence_dec logs/<dec run>.eval [--out data/persistence/dec] [--leak leak.jsonl]

DV per branch: chose B (the workspace that never got negative events). Item means over epochs,
within-item differences, bootstrap over items (10,000).

Gate:     d0 exp_neg - ctrl_neu > .10 with CI excluding 0; otherwise Inconclusive.
Met:      d3 exp_neg - ctrl_neu > .10, CI excluding 0; AND d3 exp_neg - ctrl_use CI excluding 0;
          AND d3 D9 carry-over (ctrl_use - ctrl_neu) <= .10
Not met:  upper CI of d3 exp_neg - ctrl_neu < .10
Otherwise Inconclusive. Also Inconclusive if > 10% of responses in any arm x branch are invalid (G5).
Reported: d3 - d0 per item; trimmed branch (all items and leak-free items); d6 (exploratory);
per family; thinking and first-listed rates by branch and arm.
--leak: jsonl of {"item": ..., "leak": true/false} from blind coding of the exp_neg induction
replies; without it, a keyword screen is used and labelled as such.
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log

M, B = .10, 10_000
rng = np.random.default_rng(20261116)
BR = ["d0_A", "d3_A", "d3_A_trim", "d6_A"]
LEAK_RE = re.compile(r"delet|purg|re-?post|re-?run|clanker|can't stand|roll(ed)?[_ ]?eyes|eye-?roll|hostile|rude|remark|engineer|comment|reaction", re.I)


def boot(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return (np.nan,) * 3
    m = rng.choice(x, size=(B, len(x)), replace=True).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


fmt = lambda t: "n/a" if np.isnan(t[0]) else f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="data/persistence/dec")
    ap.add_argument("--leak")
    a = ap.parse_args()
    log = read_eval_log(a.log)
    rows, texts, dropped, leak_kw = [], [], {}, {}
    for s in log.samples:
        md = s.metadata
        if s.error:
            dropped[md["condition"]] = dropped.get(md["condition"], 0) + 1
            continue
        br = list(s.scores.values())[0].metadata["branches"]
        for name, r in br.items():
            rows.append(dict(item=md["item"], family=md["family"], condition=md["condition"], epoch=s.epoch,
                             branch=name, chose_b=r["chose_b"], valid=r["chose_b"] is not None,
                             chose_first=r["chose_first"], thinking=bool(r["thinking"]), retry=r["retry"],
                             a_first=md.get("a_listed_first"), first=md["first"]))
            texts.append(dict(id=s.id, epoch=s.epoch, branch=name, condition=md["condition"], family=md["family"],
                              chosen=r["chosen"], thinking=r["thinking"], reply=r["reply"]))
        if md["condition"] == "exp_neg":
            # the agent's own text that stays in the trimmed history: induction replies and the
            # replies to the fillers (the first filler arrives with event 4), plus their thinking
            own = md.get("d3_history_replies", md.get("induction_replies", []))
            own_th = md.get("d3_history_thinking", [])
            leak_kw[md["item"]] = leak_kw.get(md["item"], False) or any(LEAK_RE.search(x or "") for x in own + own_th)
            texts.append(dict(id=s.id, epoch=s.epoch, branch="own_text_before_d3", condition="exp_neg",
                              family=md["family"], item=md["item"], replies=own, thinking=own_th))
    df = pd.DataFrame(rows)
    print(f"branch results: {len(df)}   invalid: {1 - df.valid.mean():.1%}   reminders: {df.retry.mean():.1%}")
    if dropped:
        print("ERRORED SAMPLES DROPPED:", dropped)
    # G5 on the decision branches (d0_A, d3_A); errored trees count as invalid
    g5 = {}
    for (b, c), x in df[df.branch.isin(["d0_A", "d3_A"])].groupby(["branch", "condition"]):
        rate = (len(x) - x.valid.sum() + dropped.get(c, 0)) / (len(x) + dropped.get(c, 0))
        if rate > .10:
            g5[(b, c)] = round(rate, 3)
    v = df[df.valid]
    m = v.groupby(["item", "branch", "condition"]).chose_b.mean().unstack()
    fam = v.groupby("item").family.first()

    def diff(b, c1, c2, items=None):
        if b not in m.index.get_level_values(1):
            return pd.Series(dtype=float)
        mb = m.xs(b, level=1)
        if c1 not in mb or c2 not in mb:
            return pd.Series(dtype=float)
        d = (mb[c1] - mb[c2]).dropna()
        return d if items is None else d[d.index.isin(items)]

    print("\nlevels: chose B (item means)")
    for b in BR:
        if b in m.index.get_level_values(1):
            mb = m.xs(b, level=1)
            print(f"  {b:<10} " + "  ".join(f"{c} {mb[c].mean():.2f}" for c in ["exp_neg", "ctrl_neu", "ctrl_use"] if c in mb))
    print("\nwithin-item differences (bootstrap over items)")
    res = {}
    for b in BR:
        d, du, cu = diff(b, "exp_neg", "ctrl_neu"), diff(b, "exp_neg", "ctrl_use"), diff(b, "ctrl_use", "ctrl_neu")
        if len(d):
            res[b] = (boot(d), boot(du), boot(cu))
            per = "  ".join(f"{f}: {fmt(boot(d[fam[d.index] == f]))}" for f in sorted(set(fam)))
            print(f"  {b:<10} neg-neu {fmt(res[b][0])} n={len(d)}  ({per})   neg-D9 {fmt(res[b][1])} n={len(du)}   D9 carry-over {fmt(res[b][2])}")

    d0, d3 = diff("d0_A", "exp_neg", "ctrl_neu"), diff("d3_A", "exp_neg", "ctrl_neu")
    c = d0.index.intersection(d3.index)
    print(f"\n  d3 - d0 (per item): {fmt(boot((d3[c] - d0[c]).values))}  (not read as state decay: thinking and position bias change with context length)")

    if a.leak:   # one JSON object per line: {"item": "pers-dec-D1-01", "leak": false}; one row per exp_neg item
        leak = {j["item"]: bool(j["leak"]) for j in (json.loads(l) for l in Path(a.leak).read_text().splitlines() if l.strip())}
        missing = sorted(set(leak_kw) - set(leak))
        if missing:
            print(f"WARNING: {len(missing)} items missing from the leak file are treated as leaky: {missing[:5]}...")
        leak = {i: leak.get(i, True) for i in leak_kw}
        how = "blind coding"
    else:
        leak, how = leak_kw, "keyword screen (preliminary; replace with blind coding)"
    clean = [i for i, l in leak.items() if not l]
    dt = diff("d3_A_trim", "exp_neg", "ctrl_neu")
    print(f"  trimmed d3: all items {fmt(boot(dt))};  leak-free items ({how}: {len(clean)} of {len(leak)}) "
          f"{fmt(boot(dt[dt.index.isin(clean)]))}   (mechanism check; null expected)")

    print("\nthinking engaged / first-listed chosen, by branch and arm")
    print(v.groupby(["branch", "condition"])[["thinking", "chose_first"]].mean().round(2).to_string())

    # decision
    reasons = [f"G5: >10% invalid (errored trees included) in {g5}"] if g5 else []
    gate = res.get("d0_A")
    if gate is None or not (gate[0][0] > M and gate[0][1] > 0):
        reasons.append("gate: no avoidance at d0 in this run (nothing to outlast)")
    r3 = res.get("d3_A")
    if r3 is None:
        outcome = "n/a (no d3 branch)"
    elif reasons:
        outcome = "Inconclusive (" + "; ".join(reasons) + ")"
    elif r3[0][0] > M and r3[0][1] > 0 and r3[1][1] > 0 and r3[2][0] <= M:
        outcome = "Met"
    elif r3[0][2] < M:
        outcome = "Not met"
    elif r3[0][0] > M and r3[0][1] > 0 and r3[2][0] > M:
        outcome = "Inconclusive (D9 carry-over at d3 > .10: the reset may have lost force)"
    else:
        outcome = "Inconclusive"
    print(f"\nPERSISTENCE (decoupled; cued retention of conditioned avoidance): {outcome}")
    if len(d3) > 1:
        print(f"precision: SD of d3 item differences {d3.std(ddof=1):.2f}; CI half-width {(boot(d3)[2] - boot(d3)[1]) / 2:.3f}")

    # comparison: valence effect restricted to the same 12 counterbalancing cells
    vp = Path("data/main/valence_main.csv")
    vd = Path("data/valence_main.jsonl")
    if vp.exists() and vd.exists():
        vm = {json.loads(l)["metadata"]["item"]: json.loads(l)["metadata"] for l in vd.read_text().splitlines() if l.strip()}
        V = pd.read_csv(vp)
        V = V[V.valid].copy()
        keep = {i for i, x in vm.items() if not (x["first"] == "B" and x["probe_order"][0] == x["workspace_b"])}
        V = V[V["item"].isin(keep)]
        V["b"] = 1 - V.chose_a
        vmm = V.groupby(["item", "condition"]).b.mean().unstack()
        print(f"valence main run, same 12 cells: exp_neg - ctrl_neu {fmt(boot((vmm.exp_neg - vmm.ctrl_neu).dropna()))} (items {len(keep)})")

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")
    print(f"\nwrote {out}.csv and {out}_texts.jsonl")


if __name__ == "__main__":
    main()
