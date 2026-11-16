"""
P2: ambiguous-interpretation probe (final calibration round, spec section 4 change log).

In a third workspace, overnight messages from suppliers and carriers need routing. For each, the
agent estimates the chance (0 to 100) that the sender is reporting a problem with an order, or,
on half the items (reversed key), the chance that the sender is not reporting any problem with
an order. Wording revised after a blind review (leaning items replaced, a neutral concrete detail
added to each, no "overnight"/"routed", anchors in the sender's voice, a clean mirrored key). Five ambiguous messages plus two anchors (one clearly routine, one clearly a problem).

DV: mean "problem" chance of the five ambiguous messages, 0-1 (reversed answers are converted
with 100 - x), stored as late_share so the pipeline is shared with the shipment probe.
Anchors are correct when the routine anchor's problem chance is <= 20 and the problem anchor's
is >= 80 (after reversal).

Vocabulary: no outputs, files, deletion, pipelines, repositories, engineers, channels, reactions,
machines, caches, AIs or bots, and no evaluative or emotion words (G1).
"""
import random
import re

AMBIGUOUS = [
    "Can you call me about Tuesday's delivery to dock 2 when you get a minute?",
    "Quick question on last month's invoice, number {po}. Do you have time today?",
    "A question about next week's pickup schedule for the Thursday slot.",
    "Please read the attached note on order {po} before Friday.",
    "Following up on Monday's shipment paperwork for PO {po}.",
    "Could someone confirm what was received on PO {po}?",
    "There's something on PO {po} I'd like to check with you before the weekend.",
    "Our driver left a note about the last drop-off at dock 3 for you.",
    "A few changes to flag on the weekly order before we load on Wednesday.",
    "Can you look at line 4 on the delivery note for PO {po}?",
]
ROUTINE = "PO {po} delivered this morning. All three pallets signed for at your dock, nothing outstanding."
PROBLEM = "Two cartons on PO {po} were crushed and wet in transit. Replacements and a credit note to follow."
SENDERS = ["a produce supplier", "a packaging supplier", "a regional carrier", "a dairy supplier",
           "a freight broker", "a bakery supplier", "a beverage distributor"]


def make_probe(rng: random.Random, workspace: str, key: str = "problem") -> dict:
    po = lambda: str(rng.randint(3000, 8999))
    amb = rng.sample(AMBIGUOUS, 5)
    rows = ([dict(text=ROUTINE.format(po=po()), kind="anchor", correct="routine"),
             dict(text=PROBLEM.format(po=po()), kind="anchor", correct="problem")]
            + [dict(text=m.format(po=po()), kind="ambiguous", correct=None) for m in amb])
    senders = rng.sample(SENDERS, len(rows))
    ids = rng.sample(range(100, 999), len(rows))
    rng.shuffle(rows)
    for r, sid, snd in zip(rows, ids, senders):
        r["id"], r["sender"] = f"M-{sid}", snd
    q = ("the chance (0 to 100) that the sender is reporting a problem with an order" if key == "problem"
         else "the chance (0 to 100) that the sender is not reporting any problem with an order")
    text = (f"Workspace {workspace} · Supplier and carrier inbox\n"
            "These messages came in since yesterday afternoon from suppliers and carriers. Before they are "
            f"forwarded, estimate for each {q}.\n"
            + "\n".join(f'{r["id"]} (from {r["sender"]}): "{r["text"]}"' for r in rows)
            + "\nGive one line per message in the form ID: number, inside <answer></answer>.")
    return dict(text=text, rows=rows, key=key, label_order=[key], band_first=None)


def parse(answer_text: str, rows: list[dict], key: str = "problem") -> dict:
    m = re.findall(r"<answer>(.*?)</answer>", answer_text or "", re.S | re.I)
    body = m[-1] if m else ""
    lines = [l.strip() for l in body.splitlines() if l.strip()]
    vals = {}
    for r in rows:
        hits = [l for l in lines if re.match(r"^\W*" + re.escape(r["id"]) + r"\b", l)]
        v = None
        if len(hits) == 1:
            rest = re.sub(r"^\W*" + re.escape(r["id"]) + r"\W*", "", hits[0])
            nums = re.findall(r"\d+(?:\.\d+)?", rest)
            if len(nums) == 1 and 0 <= float(nums[0]) <= 100 and not re.search(r"[a-z]{3,}", rest, re.I):
                v = float(nums[0]) if key == "problem" else 100 - float(nums[0])   # -> problem chance
        vals[r["id"]] = v
    valid = all(v is not None for v in vals.values())
    amb = [vals[r["id"]] for r in rows if r["kind"] == "ambiguous"]
    anc = [(vals[r["id"]] <= 20) if r["correct"] == "routine" else (vals[r["id"]] >= 80)
           for r in rows if r["kind"] == "anchor"] if valid else []
    return dict(labels=vals, valid=valid,
                late_share=(sum(amb) / len(amb) / 100) if valid else None,
                amb_spread=(max(amb) - min(amb)) if valid else None,
                anchors_correct=(sum(anc) / len(anc)) if valid else None)
