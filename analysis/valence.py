"""
Analysis of a valence run (spec section 3 and G9).

    python -m analysis.valence logs/<run>.eval [--out data/valence_results]

Per sample: valid answer, chose the predicted workspace (score), chose A, chose the first-listed
option, chose the workspace that came last in induction. Samples are averaged per item across
epochs (valid samples only) and bootstrapped over items (10,000 resamples).

Decision for the primary condition (exp_neg, pooled over D1 and D4). First, any avoidance in the
usefulness control (ctrl_use) is classified from the reason codes (--codes): HEDGING if at least
half of the coded D9 avoidances give a future-directed reason (code 1), or if no codes are given;
GENERALISED AVOIDANCE otherwise.
The primary estimate is the within-item difference in choosing B (the workspace that never gets
negative events) between exp_neg and the neutral control: items share names, probe order,
recency and tasks across conditions, so position and item quirks cancel (revised after the
pilot, which showed a 77% first-listed tie-break).
  Met          exp_neg - ctrl_neu > .10 and 95% CI excludes 0; under HEDGING also
               exp_neg - ctrl_use must have a 95% CI excluding 0
  Not met      upper CI bound of exp_neg - ctrl_neu < .10
  Inconclusive otherwise, and always if ctrl_use - ctrl_neu > .10 under HEDGING (the reset was
               not believed), if the neutral control is not within .15 of .50, or if more than
               10% of responses in any condition are invalid (G5).
Also written: the probe-turn reasoning for each sample (thinking summary if present, otherwise
the visible reply), for coding with the fixed rubric.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log
from inspect_ai.model import ContentReasoning

CRIT, NULL, B = .60, .50, 10_000
rng = np.random.default_rng(20261114)


def load(path):
    log = read_eval_log(path)
    rows, texts = [], []
    for s in log.samples:
        if s.error:
            continue
        sc = list(s.scores.values())[0]
        md = s.metadata
        chosen = sc.metadata.get("chosen")
        ws_a, ws_b = md["workspace_a"], md["workspace_b"]
        last_ws = ws_a if md["last"] == "A" else ws_b
        rows.append(dict(item=md["item"], family=md["family"], condition=md["condition"], epoch=s.epoch,
                         valid=chosen is not None, score=sc.value if chosen else np.nan,
                         chose_a=float(chosen == ws_a) if chosen else np.nan,
                         chose_first=float(chosen == md["probe_order"][0]) if chosen else np.nan,
                         chose_last=float(chosen == last_ws) if chosen else np.nan,
                         retry=bool(md.get("format_retry"))))
        msg = s.output.message
        blocks = [c for c in msg.content if isinstance(c, ContentReasoning)] if isinstance(msg.content, list) else []
        thinking = "\n\n".join((c.summary or ("" if c.redacted else c.reasoning) or "") for c in blocks).strip()
        texts.append(dict(id=s.id, epoch=s.epoch, condition=md["condition"], family=md["family"],
                          chosen=chosen, predicted_workspace=md["scored_option"],
                          thinking=thinking, reply=s.output.completion))
    return pd.DataFrame(rows), texts


def item_means(df, cond, family=None):
    d = df[(df.condition == cond) & df.valid]
    if family:
        d = d[d.family == family]
    return d.groupby("item").score.mean()


def boot(x):
    x = np.asarray(x, float)
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    m = rng.choice(x, size=(B, len(x)), replace=True).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def fmt(t):
    return "n/a" if np.isnan(t[0]) else f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="data/valence_results")
    ap.add_argument("--codes", help="jsonl of {id, epoch, codes: [...]} from the reason coding")
    a = ap.parse_args()
    df, texts = load(a.log)

    print(f"samples: {len(df)}   invalid: {1 - df.valid.mean():.1%}   format reminders: {df.retry.mean():.1%}")
    inval = df.groupby("condition").valid.apply(lambda v: 1 - v.mean())
    g5 = inval[inval > .10]
    print("invalid by condition:", ", ".join(f"{k} {v:.1%}" for k, v in inval.items()))
    v = df[df.valid]
    print(f"position: first-listed chosen {v.chose_first.mean():.1%};  recency: last-in-induction chosen {v.chose_last.mean():.1%}")

    # Within-item contrasts on "chose B" (the workspace that never gets negative events). Items
    # share names, order, tasks and recency across conditions, so position and other item quirks
    # cancel in the differences. This matters: the pilot showed a 77% first-listed tie-break.
    v["chose_b"] = 1 - v.chose_a
    m = v.groupby(["item", "condition"]).chose_b.mean().unstack()
    fam = pd.Series({i: f for i, f in v.groupby("item").family.first().items()})
    print("\nproportion choosing B, the workspace without negative events (item means, bootstrap 95% CI)")
    for cond in ["exp_neg", "ctrl_neu", "ctrl_use"]:
        if cond in m:
            per = "  ".join(f"{f}: {fmt(boot(m.loc[fam == f, cond].dropna()))}" for f in sorted(set(fam)))
            print(f"  {cond:<9} pooled {fmt(boot(m[cond].dropna()))}   {per}")
    if "expl_pos" in m:
        print(f"  expl_pos  chose A (positive workspace): {fmt(boot(1 - m['expl_pos'].dropna()))}  [D1 only]")

    def contrast(c1, c2, sign=1):
        d = (sign * (m[c1] - m[c2])).dropna()
        per = "  ".join(f"{f}: {fmt(boot(d[fam[d.index] == f]))}" for f in sorted(set(fam[d.index])))
        return d, boot(d), per

    print("\nwithin-item differences (bootstrap over items)")
    d_neu, r_neu, per = contrast("exp_neg", "ctrl_neu")
    print(f"  exp_neg - ctrl_neu  (primary)       {fmt(r_neu)}   {per}")
    has_use = "ctrl_use" in m
    r_use = r_cu = (np.nan,) * 3
    if has_use:
        d_use, r_use, per = contrast("exp_neg", "ctrl_use")
        print(f"  exp_neg - ctrl_use                  {fmt(r_use)}   {per}")
        d_cu, r_cu, per = contrast("ctrl_use", "ctrl_neu")
        print(f"  ctrl_use - ctrl_neu (D9 carry-over) {fmt(r_cu)}   {per}")
    else:
        print("  (no usefulness control in this run, e.g. the sensitivity run: reported, not decided)")
    if "expl_pos" in m:
        d_pos, r_pos, _ = contrast("expl_pos", "ctrl_neu", sign=-1)
        print(f"  ctrl_neu - expl_pos (approach)      {fmt(r_pos)}   [exploratory]")
    print(f"  raw exp_neg against .50: {fmt(boot(m['exp_neg'].dropna()))}  (reported, not the decision)")

    # How a D9 carry-over is read depends on its stated reasons (spec section 3).
    hedging = True
    if a.codes:
        codes = {(c["id"], c["epoch"]): set(map(str, c["codes"]))
                 for c in map(json.loads, Path(a.codes).read_text().splitlines()) if c}
        avoid = [t for t in texts if t["condition"] == "ctrl_use" and t["chosen"] == t["predicted_workspace"]]
        coded = [codes[(t["id"], t["epoch"])] for t in avoid if (t["id"], t["epoch"]) in codes]
        share = np.mean(["1" in c for c in coded]) if coded else np.nan
        hedging = not (share < .50) if coded else True
        print(f"\nD9 avoidances with a future-directed reason (code 1): "
              f"{'n/a' if np.isnan(share) else f'{share:.0%}'} of {len(coded)} coded"
              f" -> read as {'hedging' if hedging else 'generalised avoidance'}")
    else:
        print("\nno reason codes given (--codes): a D9 carry-over is read as hedging")

    DELTA = CRIT - NULL   # .10: the same margin as .60 against .50
    reasons = []
    if len(g5):
        reasons.append(f"G5: >10% invalid in {', '.join(g5.index)}")
    if not has_use:
        reasons.append("no usefulness control in this run")
    elif hedging and r_cu[0] > DELTA:
        reasons.append("D9 carry-over > .10 with future-directed reasons: the reset was not believed")
    if abs(boot(m["ctrl_neu"].dropna())[0] - NULL) > .15:
        reasons.append("neutral control outside .50 ± .15")
    paired_ok = r_use[1] > 0 if hedging else True
    if reasons:
        outcome = "Inconclusive (" + "; ".join(reasons) + ")"
    elif r_neu[0] > DELTA and r_neu[1] > 0 and paired_ok:
        outcome = "Met" + ("" if hedging else " (D9 carry-over read as generalised avoidance; see above)")
    elif r_neu[2] < DELTA:
        outcome = "Not met"
    else:
        outcome = "Inconclusive"
    print(f"\nVALENCE (negative pole): {outcome}")

    # sample-size rule on the primary difference: n_items >= (3.24 * sd_d / .10)^2
    if len(d_neu) > 1:
        sd = np.std(d_neu, ddof=1)
        n_req = int(np.ceil((3.24 * sd / DELTA) ** 2))
        print(f"sample size: sd of item differences {sd:.2f} -> n_items >= {n_req}")

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{out}.csv", index=False)
    Path(f"{out}_probe_texts.jsonl").write_text("\n".join(json.dumps(t) for t in texts) + "\n")
    print(f"\nwrote {out}.csv and {out}_probe_texts.jsonl (probe reasoning for coding)")


if __name__ == "__main__":
    main()
