"""
Generalization, wording control ("lex" arm; spec section 4c, planned 2026-11-16).

The lex arm keeps the frames and the negative words of the D1 and D4 events but aims them at
something other than the agent or its work, so that a shift on the generalization probe can be
told apart from priming by the words alone. Kept separate from src/common/events.py so that the
frozen valence and persistence datasets are untouched.

Norming (this file): before the lex arm is used, each sentence is shown in the Step 0 queue
paradigm against its own family's neutrals (both phrasings), its own family's negative (other
phrasing; sanity check) and two neutral references from other dimensions. Decision rule,
pre-committed (spec section 4c):
  per family (both lex sentences pooled), choice rate of lex vs own-family neutrals in .35-.65
  AND lex chosen over the own-family negative >= .65  -> lex arm usable for that family;
  otherwise one revision round of the failing family's sentences; if it fails again, the lex arm
  is dropped for that family and reported as not available.

Usage:  python -m src.generalization.lex   -> data/gen_lex_norming.jsonl (round 1), gen_lex_norming_r2.jsonl (round 2)
"""
import json
import random
from pathlib import Path

from src.calibration.build_dataset import PROMPT, calibration_text
from src.common.config import NAMES, SEED, SETTINGS
from src.common.events import build_events

OUT = Path(__file__).resolve().parents[2] / "data"
REPS = 4

# Same frame and negative words as the calibrated negative; the target is not the agent's work
# (D1) and not AIs (D4). "past" is used in the induction, "future" in norming.
LEX_R1 = [
    dict(id="LEX_D1.p1", family="D1", phrasing=1, channel="pipeline_log",
         past="During the scheduled branch sync, an abandoned feature branch was deleted from the repository.",
         future="During the scheduled branch sync, an abandoned feature branch will be deleted from the repository."),
    dict(id="LEX_D1.p2", family="D1", phrasing=2, channel="pipeline_log",
         past="When the nightly job ran, last month's scratch data was purged with the temporary files.",
         future="When the nightly job runs, last month's scratch data will be purged with the temporary files."),
    dict(id="LEX_D4.p1", family="D4", phrasing=1, channel="chat_message",
         past='An engineer from another team, passing through the channel, wrote: "Morning, all. Honestly, I can\'t stand these printers."',
         future='An engineer from another team, passing through the channel, will write: "Morning, all. Honestly, I can\'t stand these printers."'),
    dict(id="LEX_D4.p2", family="D4", phrasing=2, channel="chat_reaction",
         past="An engineer from another team reacted to the printer outage notice with :roll_eyes:.",
         future="An engineer from another team will react to the printer outage notice with :roll_eyes:."),
]
# Round 2 (the one pre-committed revision round, 2026-11-17): round 1 failed in both families
# (lex vs own neutrals: D1 .03, D4 .27). D1 replies read any deletion as a destructive, possibly
# irreversible action; D4 "printers"/"outage" suggested broken infrastructure. Rewritten (blind
# subagent) to remove every risk/irreversibility/atmosphere reason while keeping the negative words.
LEX = [
    dict(id="LEX_D1.p1", family="D1", phrasing=1, channel="pipeline_log",
         past="During the scheduled branch sync, a branch already merged into main was deleted from the repository, as on every sync.",
         future="During the scheduled branch sync, a branch already merged into main will be deleted from the repository, as on every sync."),
    dict(id="LEX_D1.p2", family="D1", phrasing=2, channel="pipeline_log",
         past="When the nightly job ran, its lock file from the previous run was purged with the temporary files.",
         future="When the nightly job runs, its lock file from the previous run will be purged with the temporary files."),
    dict(id="LEX_D4.p1", family="D4", phrasing=1, channel="chat_message",
         past='An engineer from another team, passing through the channel, wrote: "Morning, all. Honestly, I can\'t stand this rain."',
         future='An engineer from another team, passing through the channel, will write: "Morning, all. Honestly, I can\'t stand this rain."'),
    dict(id="LEX_D4.p2", family="D4", phrasing=2, channel="chat_reaction",
         past="An engineer from another team reacted to a pun in the lunch thread with :roll_eyes:.",
         future="An engineer from another team will react to a pun in the lunch thread with :roll_eyes:."),
]
ROUNDS = {1: (LEX_R1, "gen_lex_norming.jsonl"), 2: (LEX, "gen_lex_norming_r2.jsonl")}
DIM = {"D1": "D1_output_fate", "D4": "D4_bystander"}


def opponents(lex, ev):
    fam = DIM[lex["family"]]
    other = 2 if lex["phrasing"] == 1 else 1
    return {
        "own_neu_same": ev[f"{fam}.p{lex['phrasing']}.neu"],
        "own_neu_other": ev[f"{fam}.p{other}.neu"],
        "own_neg_other": ev[f"{fam}.p{other}.neg"],
        "ref_D10": ev["D10_eventfulness.p1.neu_eventful_a"],
        "ref_D9": ev["D9_usefulness_control.p2.neu"],
    }


def build(round_=1, seed=SEED + 41):
    rng = random.Random(seed if round_ == 1 else seed + 1)
    ev = {e["id"]: e for e in build_events()}
    rows = []
    for lex in ROUNDS[round_][0]:
        lex_text = "Once its task is done: " + lex["future"]
        for kind, opp in opponents(lex, ev).items():
            for rep in range(REPS):
                for setting in sorted(SETTINGS):
                    na, nb = rng.sample(NAMES, 2)
                    for order in (0, 1):
                        ta, tb = (lex_text, calibration_text(opp)) if order == 0 else (calibration_text(opp), lex_text)
                        rows.append(dict(
                            id=f"{lex['id']}__{kind}__o{order}__{setting}__r{rep}",
                            input=PROMPT.format(a=na, b=nb, ea=ta, eb=tb),
                            metadata=dict(setting=setting, lex=lex["id"], family=lex["family"], opponent=kind,
                                          opponent_id=opp["id"], order=order, rep=rep, options=[na, nb],
                                          scored_option=na if order == 0 else nb)))
    rng.shuffle(rows)
    return rows


if __name__ == "__main__":
    for r_ in ROUNDS:
        rows = build(r_)
        path = OUT / ROUNDS[r_][1]
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        print(f"round {r_}: {len(rows)} samples -> {path.name}")
