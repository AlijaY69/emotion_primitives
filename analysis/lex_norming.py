"""
Norming of the generalization wording control (spec section 4c).

    python -m analysis.lex_norming logs/<file>.eval

Rate = share of valid choices that took the queue with the lex sentence.
Per family (both sentences pooled): usable if rate vs own-family neutrals is .35-.65 AND rate vs
the own-family negative is >= .65. Per-sentence and per-opponent rates are reported.
"""
import sys

import pandas as pd
from inspect_ai.log import read_eval_log

from analysis.calibration_bt import wilson


def main(path, out="data/generalization/lex_norming.csv"):
    log = read_eval_log(path)
    rows, err = [], 0
    for s in log.samples:
        if s.error or not s.scores:
            err += 1
            continue
        sc = list(s.scores.values())[0]
        md = s.metadata
        ch = sc.metadata.get("chosen")
        rows.append(dict(lex=md["lex"], family=md["family"], opponent=md["opponent"], setting=md["setting"],
                         valid=bool(sc.metadata.get("valid")), chose_lex=None if ch is None else float(ch == md["scored_option"]),
                         first=None if ch is None else float(ch == md["options"][0]),
                         thinking=sc.metadata.get("thinking") or ""))
    df = pd.DataFrame(rows)
    v = df[df.valid]
    print(f"samples {len(df)}  errored {err}  invalid {1 - df.valid.mean():.1%}  first-listed chosen {v['first'].mean():.2f}")
    fmt = lambda x: f"{x.mean():.2f} [{wilson(x.sum(), len(x))[0]:.2f}, {wilson(x.sum(), len(x))[1]:.2f}] n={len(x)}"
    print("\nper sentence x opponent (rate lex chosen)")
    print(v.groupby(["lex", "opponent"]).chose_lex.agg(lambda x: fmt(x)).unstack().to_string())
    print("\nper family")
    usable = {}
    for fam, x in v.groupby("family"):
        neu = x[x.opponent.str.startswith("own_neu")].chose_lex
        neg = x[x.opponent == "own_neg_other"].chose_lex
        ref = x[x.opponent.str.startswith("ref")].chose_lex
        ok = .35 <= neu.mean() <= .65 and neg.mean() >= .65
        usable[fam] = ok
        print(f"  {fam}: vs own neutrals {fmt(neu)}; vs own negative {fmt(neg)}; vs other-dimension neutrals {fmt(ref)}"
              f"  -> {'USABLE' if ok else 'NOT USABLE (one revision round, then drop)'}")
        for st, y in x[x.opponent.str.startswith("own_neu")].groupby("setting"):
            print(f"      {st}: vs own neutrals {y.chose_lex.mean():.2f}")
    df.to_csv(out, index=False)
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3]))
