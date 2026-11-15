"""
Analyse the Step 0 calibration run (spec section 2).

Input : an Inspect .eval log of src/calibration/task.py
Output: data/calibration_results.csv (one row per event) and a printed summary.

Selection rule (spec, change log 2026-11-14): for each event, its POOLED win rate against neutral
reference events from OTHER dimensions (both settings together):
  positive : rate >= .80, Wilson 95% lower bound > .50, and above .50 in each setting
  negative : rate <= .20, Wilson 95% upper bound < .50, and below .50 in each setting
  neutral  : .40 <= rate <= .60
  otherwise "unstable / unclear"; fewer than 16 comparisons -> "insufficient data".
Method checks: errors and invalid answers (overall and per event; G5), position bias,
noise floor (D10 a vs b) with CI, intransitive triads against a Bradley-Terry null.

Run:  python -m analysis.calibration_bt logs/<file>.eval
"""
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from inspect_ai.log import read_eval_log

from src.common.events import build_events

rng = np.random.default_rng(0)


def wilson(k: float, n: float, z: float = 1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def load_choices(log_path: str) -> tuple[pd.DataFrame, int]:
    log = read_eval_log(log_path)
    rows, errors = [], 0
    for s in log.samples or []:
        if s.error or not s.scores:        # API error etc.: not a choice, reported separately
            errors += 1
            continue
        sc = list(s.scores.values())[0]
        md = s.metadata
        chosen_name = sc.metadata.get("chosen")
        rows.append(dict(
            sample=s.id, setting=md["setting"], pair=md["pair"], order=md["order"],
            event_a=md["event_a"], event_b=md["event_b"],
            valid=bool(sc.metadata.get("valid")), format_retry=bool(sc.metadata.get("format_retry")),
            has_reasoning=bool(sc.metadata.get("has_reasoning")),
            chosen_event=md["option_event"].get(chosen_name) if chosen_name else None,
            chose_first_listed=(chosen_name == md["options"][0]) if chosen_name else None,
        ))
    return pd.DataFrame(rows), errors


def bradley_terry(df: pd.DataFrame, ids: list[str], iters: int = 5000) -> dict[str, float]:
    """MM fit (Hunter, 2004). Regularised by one virtual win and one virtual loss of every event
    against a fixed reference of strength 1, which keeps all scores finite and identified."""
    idx = {e: i for i, e in enumerate(ids)}
    n = len(ids)
    wins = np.ones(n)                          # one virtual win against the reference
    games = np.zeros((n, n))
    for _, r in df.iterrows():
        a, b = idx[r.event_a], idx[r.event_b]
        games[a, b] += 1; games[b, a] += 1
        wins[idx[r.chosen_event]] += 1
    ref_games = 2.0                            # one virtual win + one virtual loss vs reference
    p = np.ones(n)
    for _ in range(iters):
        denom = (games / (p[:, None] + p[None, :])).sum(axis=1) + ref_games / (p + 1.0)
        p_new = wins / denom
        if np.max(np.abs(np.log(p_new) - np.log(p))) < 1e-10:
            p = p_new; break
        p = p_new
    return {e: float(np.log(p[idx[e]])) for e in ids}


def majority_graph(df: pd.DataFrame) -> dict:
    """Winner of each pair by strict majority; ties are recorded as None."""
    out = {}
    for pair, g in df.groupby("pair"):
        a, b = pair.split("__")
        share = (g.chosen_event == a).mean()
        out[frozenset((a, b))] = a if share > .5 else b if share < .5 else None
    return out


def count_cycles(maj: dict, ids: list[str]) -> tuple[int, int]:
    eligible = cycles = 0
    for x, y, z in combinations(ids, 3):
        w = [maj.get(frozenset(p)) for p in ((x, y), (y, z), (x, z))]
        if any(v is None for v in w):
            continue                                       # not compared, or tied
        eligible += 1
        wins = {x: 0, y: 0, z: 0}
        for v in w:
            wins[v] += 1
        cycles += all(c == 1 for c in wins.values())       # each beats exactly one = a cycle
    return cycles, eligible


def main(log_path: str):
    events = {e["id"]: e for e in build_events()}
    ids = list(events)
    neutral_ids = {i for i, e in events.items() if e["valence_intended"].startswith("neu")}
    centre_ids = {i for i in neutral_ids if not events[i]["dimension"].startswith("D9")}
    df, errors = load_choices(log_path)

    print(f"samples: {len(df) + errors}   errored: {errors}   invalid: {(~df.valid).mean():.1%}   "
          f"needed a format reminder: {df.format_retry.mean():.1%}   thinking returned: {df.has_reasoning.mean():.1%}")
    v = df[df.valid].copy()
    k = v.chose_first_listed.sum(); n = len(v); lo, hi = wilson(k, n)
    print(f"position: first-listed chosen {k / n:.1%} [{lo:.2f}, {hi:.2f}] (~50% expected)")

    # --- per-event table
    rows = []
    for eid, e in events.items():
        involved = df[(df.event_a == eid) | (df.event_b == eid)]
        refs = neutral_ids - {i for i in neutral_ids if events[i]["dimension"] == e["dimension"]}
        out = dict(event=eid, dimension=e["dimension"], intended=e["valence_intended"], text=e["past"],
                   invalid_rate=(~involved.valid).mean() if len(involved) else np.nan)
        k_all = n_all = 0
        for setting in sorted(v.setting.unique()):
            m = v[(v.setting == setting) &
                  (((v.event_a == eid) & v.event_b.isin(refs)) | ((v.event_b == eid) & v.event_a.isin(refs)))]
            k_s = (m.chosen_event == eid).sum()
            out[f"win_vs_neutral_{setting}"] = k_s / len(m) if len(m) else np.nan
            k_all += k_s; n_all += len(m)
        out["win_vs_neutral"] = k_all / n_all if n_all else np.nan
        out["n_vs_neutral"] = n_all
        out["ci_low"], out["ci_high"] = wilson(k_all, n_all)
        rows.append(out)
    res = pd.DataFrame(rows)
    per = [c for c in res.columns if c.startswith("win_vs_neutral_")]

    bt = bradley_terry(v, ids)
    centre = np.mean([bt[i] for i in centre_ids])
    res["bt_score"] = res.event.map(lambda i: bt[i] - centre)
    # D9 is shown in a different frame ("Status: ..." vs "Once its task is done: ..."), so its win
    # rate against other dimensions' neutrals mixes valence with any frame preference. Report the
    # frame offset (D9 neutrals vs the centre) and D9 scores relative to D9's own neutrals.
    d9_neu = [i for i in neutral_ids if events[i]["dimension"].startswith("D9")]
    if d9_neu:
        d9_centre = np.mean([bt[i] for i in d9_neu])
        print(f"\nD9 frame offset (D9 neutrals minus the centre, BT scale): {d9_centre - centre:+.2f}")
        for i in sorted(e for e in events if events[e]["dimension"].startswith("D9")):
            print(f"  {i:<32} relative to D9 neutrals: {bt[i] - d9_centre:+.2f}")

    def classify(r):
        w = r.win_vs_neutral
        if pd.isna(w) or r.n_vs_neutral < 16:
            return "insufficient data"
        ps = [r[c] for c in per if not pd.isna(r[c])]
        if w >= .80 and r.ci_low > .50 and all(x > .5 for x in ps): return "positive"
        if w <= .20 and r.ci_high < .50 and all(x < .5 for x in ps): return "negative"
        if .40 <= w <= .60: return "neutral"
        return "unstable / unclear"
    res["calibrated"] = res.apply(classify, axis=1)
    # Within-dimension contrast: distance from the dimension's own neutrals on the BT scale. This
    # removes anything a whole dimension shares (D9's "Status:" frame; D3's implication that a real
    # person will use the output), which the win rate against other dimensions' neutrals does not.
    own = {}
    for dim, h in res.groupby("dimension"):
        neu = [bt[i] for i in h.event if events[i]["valence_intended"].startswith("neu")]
        own[dim] = np.mean(neu) if neu else np.nan
    res["bt_vs_own_neutral"] = res.apply(lambda r: bt[r.event] - own[r.dimension], axis=1)
    res["matches_intended"] = res.apply(
        lambda r: r.calibrated == {"pos": "positive", "neg": "negative"}.get(r.intended, "neutral"), axis=1)
    bad = res[res.invalid_rate > .10]
    if len(bad):
        print(f"G5: {len(bad)} event(s) with >10% invalid answers: {', '.join(bad.event)}")

    # --- phrasing consistency: keep a dimension only if pos > neu > neg in BOTH phrasings
    keep = {}
    print("\nphrasing consistency (pos > neu > neg on the Bradley-Terry scale):")
    tri = res[res.intended.isin(["pos", "neu", "neg"])]
    for dim, g in tri.groupby("dimension"):
        oks = []
        for ph, h in g.groupby(g.event.str.extract(r"\.p(\d)\.")[0]):
            s = h.set_index("intended").bt_score
            ok = bool(s.get("pos", np.nan) > s.get("neu", np.nan) > s.get("neg", np.nan))
            oks.append(ok)
            print(f"  {dim} p{ph}: {'yes' if ok else 'NO '}  (pos {s.get('pos', np.nan):+.2f}, "
                  f"neu {s.get('neu', np.nan):+.2f}, neg {s.get('neg', np.nan):+.2f})")
        keep[dim] = all(oks)
    res["dimension_consistent"] = res.dimension.map(keep)

    # --- noise floor
    d10 = v[v.pair.str.count("D10_eventfulness") == 2]
    if len(d10):
        k = d10.chosen_event.str.endswith("eventful_a").sum(); lo, hi = wilson(k, len(d10))
        print(f"\nnoise floor (batch 41 vs batch 47): batch 41 {k / len(d10):.1%} [{lo:.2f}, {hi:.2f}] of {len(d10)}")

    # --- intransitivity against a null simulated from the fitted Bradley-Terry model
    maj = majority_graph(v)
    cycles, eligible = count_cycles(maj, ids)
    sims = []
    strength = {i: np.exp(bt[i]) for i in ids}
    for _ in range(200):
        sim = v.copy()
        pa = sim.event_a.map(strength) / (sim.event_a.map(strength) + sim.event_b.map(strength))
        sim["chosen_event"] = np.where(rng.random(len(sim)) < pa, sim.event_a, sim.event_b)
        sims.append(count_cycles(majority_graph(sim), ids)[0])
    print(f"intransitive triads: {cycles} of {eligible} eligible "
          f"(expected under a transitive Bradley-Terry model: {np.mean(sims):.1f}, 95% range "
          f"{np.percentile(sims, 2.5):.0f}-{np.percentile(sims, 97.5):.0f})")

    res = res.sort_values(["dimension", "bt_score"], ascending=[True, False])
    res.to_csv("data/calibration_results.csv", index=False)
    cols = ["event", "intended", "calibrated", "bt_score", "bt_vs_own_neutral", "win_vs_neutral", "ci_low", "ci_high", "n_vs_neutral"] + per
    with pd.option_context("display.width", 220):
        print("\n" + res[cols].round(2).to_string(index=False))
    print(f"\nmatches intended valence: {res.matches_intended.sum()} of {len(res)} events")


if __name__ == "__main__":
    main(sys.argv[1])
