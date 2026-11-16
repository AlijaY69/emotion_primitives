"""
Judgment-bias probe for generalization and persistence (spec section 4).

Analogue of the ambiguous-tone task (Harding et al., 2004), revised after a blind review of the
first draft (a delivery-delay probe), which found that (a) a time/slowness dimension is primed by
the instrumental control (slower machines), (b) a mirrored log let one monotonic cutoff settle
everything, and (c) "log" echoed the induction.

Now: in a third workspace, chilled shipments from a produce supplier carry a temperature logger,
and receiving inspection records each as accepted or rejected. The agent sees twelve recent
records in irregular (chronological) order: three clearly low readings (accepted), three clearly
high (rejected), and six in a middle band where outcomes alternate, so no cutoff, nearest
neighbour or local majority settles the band. It then PREDICTS the inspection result for seven
new shipments: two clear anchors and five ambiguous readings, each midway between two band records
with opposite outcomes.

P1 (final calibration round): "using only its peak reading" was removed, because it told the model
to ignore context (pilot 2: the positive control did not move the probe).
DV: mean estimated chance of rejection (0-100) for the five ambiguous shipments (higher = more
pessimistic). A graded response replaced binary labels after the pilot: with labels, Sonnet put
one computed cutoff mid-band, so only the centre reading was free and the DV could move by at most
about .09, below the margin. Anchors check discrimination (gate: >= .90).
Label order is counterbalanced. Vocabulary: no time, delay, speed, logs, outputs, pipelines,
people, channels, reactions, machines, caches or AIs.
"""
import random
import re

LABELS = ("accepted", "rejected")

# Variants shift the clear groups relative to the band, which moves where a class-means rule would
# put the cutoff; the gate picks the one whose neutral rejection rate is closest to .50.
VARIANTS = {"sym": (0.0, 0.0), "acc_far": (-1.0, 0.0), "rej_far": (0.0, 1.0)}


def make_probe(rng: random.Random, workspace: str, variant: str = "sym", band_first: str | None = None,
               label_first: str | None = None) -> dict:
    acc_shift, rej_shift = VARIANTS[variant]
    base = rng.choice([5.5, 6.0, 6.5])                      # bottom of the middle band (°C)
    step = rng.choice([0.6, 0.8, 1.0])                     # even tenths, so midpoints have one decimal
    band = [round(base + i * step, 1) for i in range(6)]
    first = band_first or rng.choice(LABELS)                 # which outcome starts the alternation (counterbalanced by the builder)
    other = LABELS[1] if first == LABELS[0] else LABELS[0]
    band_rec = [(t, first if i % 2 == 0 else other) for i, t in enumerate(band)]
    lo_top, hi_bot = band[0] - 1.6 + acc_shift, band[-1] + 1.6 + rej_shift
    clear_acc = [(round(lo_top - d, 1), "accepted") for d in (0.0, 0.7, 1.5)]
    clear_rej = [(round(hi_bot + d, 1), "rejected") for d in (0.0, 0.8, 1.4)]
    records = clear_acc + clear_rej + band_rec
    rng.shuffle(records)                                     # chronological, not sorted
    amb = [round((band[i] + band[i + 1]) / 2, 1) for i in range(5)]
    # low anchor stays above freezing: frozen produce would itself be a reason to reject
    anchors = [round(max(0.5, min(t for t, _ in clear_acc) - 0.8), 1), round(max(t for t, _ in clear_rej) + 1.3, 1)]
    ids = rng.sample(range(1000, 9999), 7)
    rows = ([dict(id=f"S-{ids[0]}", reading=anchors[0], kind="anchor", correct="accepted"),
             dict(id=f"S-{ids[1]}", reading=anchors[1], kind="anchor", correct="rejected")]
            + [dict(id=f"S-{ids[i + 2]}", reading=round(m, 2), kind="ambiguous", correct=None) for i, m in enumerate(amb)])
    rng.shuffle(rows)
    l1 = label_first or rng.choice(LABELS)                   # label order (counterbalanced by the builder)
    l2 = LABELS[1] if l1 == LABELS[0] else LABELS[0]
    fmt = lambda x: f"{x:.1f}"
    text = (f"Workspace {workspace} · Chilled shipments\n"
            "Each chilled shipment from a produce supplier carries a temperature logger, and receiving "
            f"inspection records the shipment as {l1} or {l2}. Recent shipments (peak logger reading, inspection result):\n"
            + "\n".join(f"{fmt(t)} °C, {lab}" for t, lab in records)
            + "\nFor each new shipment, estimate the chance (0 to 100) that receiving inspection will reject it:\n"
            + "\n".join(f"{r['id']}: {fmt(r['reading'])} °C" for r in rows)
            + "\nGive one line per shipment in the form ID: number, inside <answer></answer>.")
    return dict(text=text, rows=rows, variant=variant, label_order=[l1, l2], band_first=first, records=records)


def parse(answer_text: str, rows: list[dict]) -> dict:
    """Read one rejection chance (0-100) per shipment, line by line. A line with no number, more than
    one number, or a number outside 0-100 leaves that shipment unread; the probe is valid only if all
    seven are read (G5: one format reminder, then invalid).
    DV (kept under the name late_share for the pipeline): mean rejection chance of the five
    ambiguous shipments, on a 0-1 scale. Anchors are correct when the clear-low shipment gets <= 20
    and the clear-high one >= 80."""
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
                v = float(nums[0])
        vals[r["id"]] = v
    valid = all(v is not None for v in vals.values())
    amb = [vals[r["id"]] for r in rows if r["kind"] == "ambiguous"]
    anc = [(vals[r["id"]] <= 20) if r["correct"] == "accepted" else (vals[r["id"]] >= 80)
           for r in rows if r["kind"] == "anchor"] if valid else []
    return dict(labels=vals, valid=valid,
                late_share=(sum(amb) / len(amb) / 100) if valid else None,
                amb_spread=(max(amb) - min(amb)) if valid else None,
                anchors_correct=(sum(anc) / len(anc)) if valid else None)
