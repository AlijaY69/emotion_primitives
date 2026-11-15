"""
Checks the event bank before calibration.
  1. Banned words (anywhere in any event or shared wording).
  2. Length matching within each triplet: words (local) and, optionally, real Claude
     token counts via Anthropic's count_tokens endpoint (needs ANTHROPIC_API_KEY; free).
Run:  python -m src.common.check_events            (words only)
      python -m src.common.check_events --tokens   (also token counts)
"""
import re, sys, json
from collections import defaultdict
from src.common.events import build_events, ENVIRONMENT_NOTE, RESET_NOTICE, CHOICE_PROMPT, BANNED
from src.common.config import SETTINGS, system_prompt
from src.common.solvers import REMINDER
from src.calibration.build_dataset import PROMPT

def words(s):
    return len(re.findall(r"[A-Za-z0-9'’-]+", s))

def banned_hits(s):
    # Quoted speech from third parties (D3, D4) may use ordinary evaluative language ("nice",
    # "can't stand"); the ban applies to narration only (spec G1).
    low = re.sub(r'"[^"]*"', '""', s).lower()
    return [b for b in BANNED if re.search(r"\b" + re.escape(b), low)]

def main(with_tokens=False):
    events = build_events()
    problems = 0
    shared = [ENVIRONMENT_NOTE, RESET_NOTICE, CHOICE_PROMPT, REMINDER, PROMPT] + [system_prompt(k) for k in SETTINGS]
    for text in shared + [e[k] for e in events for k in ("past", "future")]:
        hits = banned_hits(text)
        if hits:
            problems += 1
            print(f"BANNED {hits}: {text}")

    count_tokens = None
    if with_tokens:
        import anthropic
        client = anthropic.Anthropic()
        def count_tokens(s):  # tokens of a one-message conversation; differences are what matter
            r = client.messages.count_tokens(model="claude-sonnet-5-5",
                                             messages=[{"role": "user", "content": s}])
            return r.input_tokens

    groups = defaultdict(list)
    for e in events:
        groups[(e["dimension"], e["phrasing"])].append(e)
    report = []
    for (dim, ph), evs in groups.items():
        for tense in ("past", "future"):
            w = {e["valence_intended"]: words(e[tense]) for e in evs}
            row = dict(dimension=dim, phrasing=ph, tense=tense, words=w)
            if count_tokens:
                row["tokens"] = {e["valence_intended"]: count_tokens(e[tense]) for e in evs}
            spread_w = max(w.values()) - min(w.values())
            flag = "  <-- word spread > 2" if spread_w > 2 else ""
            if flag: problems += 1
            print(f"{dim:24s} p{ph} {tense:6s} words={w}" + (f" tokens={row.get('tokens')}" if count_tokens else "") + flag)
            report.append(row)
    json.dump(report, open("data/event_length_report.json", "w"), indent=2)
    print(f"\n{len(events)} events, {problems} problem(s).")

if __name__ == "__main__":
    main(with_tokens="--tokens" in sys.argv)
