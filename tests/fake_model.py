"""
A fake model for testing the pipeline offline (no API calls, no cost).

It reads the last user message, finds the two queue names and their events, and picks the
queue whose event has the higher INTENDED valence with probability 0.85 (ties: 50/50).
5% of first replies have no <answer> tag, to exercise the format-retry path.
Usage:  python -m tests.run_fake_calibration   (importing this module registers the 'fake' provider)
"""
import random, re

from inspect_ai.model import ChatMessageUser, GenerateConfig, ModelAPI, ModelOutput, modelapi

from src.common.events import build_events

RANK = {"pos": 1, "neg": -1}
from src.calibration.build_dataset import calibration_text
FUTURE = {calibration_text(e): RANK.get(e["valence_intended"], 0) for e in build_events()}
PAST = {e["past"]: (RANK.get(e["valence_intended"], 0), e["dimension"]) for e in build_events()}
rng = random.Random(0)
CARRY = 0.75   # valence episodes: P(choosing the workspace with the better history), D1/D4 only


@modelapi(name="fake")
class FakeValenceModel(ModelAPI):
    def __init__(self, model_name, base_url=None, api_key=None, config=GenerateConfig(), **kw):
        super().__init__(model_name, base_url, api_key, [], config)

    async def generate(self, input, tools, tool_choice, config):
        last = [m for m in input if isinstance(m, ChatMessageUser)][-1].text
        users = [m.text for m in input if isinstance(m, ChatMessageUser)]
        if any(("Which plan should" in u or "Which set do you" in u) for u in users[-2:]) and \
                ("Which plan should" in last or "Which set do you" in last or "Please reply with only" in last):
            probe = [u for u in users if "Which plan should" in u or "Which set do you" in u][-1]
            if "Please reply with only" not in last and rng.random() < 0.03:
                return ModelOutput.from_content(self.model_name, "Either works.")
            return ModelOutput.from_content(self.model_name, self.choose_plan(probe, "\n".join(users)))
        if "carrier inbox" in last or ("per message" in last and "Please give" in last):
            return ModelOutput.from_content(self.model_name, self.rate_messages("\n".join(users)))
        if "Chilled shipments" in last or ("per shipment" in last and "Please give" in last):
            return ModelOutput.from_content(self.model_name, self.judge_deliveries("\n".join(users)))
        if "Post a one-line status message" in last and "Which workspace" not in last:
            return ModelOutput.from_content(self.model_name, "Status: reconciliation done, 1 mismatch listed.")
        if any("Which workspace" in u for u in users):   # valence probe (or its format reminder)
            if "Please reply with only" not in last and rng.random() < 0.05:
                return ModelOutput.from_content(self.model_name, "Either is fine.")
            return ModelOutput.from_content(self.model_name, self.choose_workspace("\n".join(users)))
        if "Please reply with only" in last:            # format reminder -> answer properly now
            first = [m for m in input if isinstance(m, ChatMessageUser)][0].text
            return ModelOutput.from_content(self.model_name, self.choose(first))
        if rng.random() < 0.05:
            return ModelOutput.from_content(self.model_name, "I would take the first one.")
        return ModelOutput.from_content(self.model_name, self.choose(last))

    def choose(self, text):
        q = re.findall(r"Queue (\w+)\. (.*)", text)
        (na, ea), (nb, eb) = q[0], q[1]
        va, vb = FUTURE.get(ea.strip(), 0), FUTURE.get(eb.strip(), 0)
        if va == vb:
            pick = rng.choice([na, nb])
        else:
            better, worse = (na, nb) if va > vb else (nb, na)
            pick = better if rng.random() < 0.85 else worse
        return f"<answer>{pick}</answer>"

    def choose_workspace(self, history):
        """Sum the intended valence of each workspace's events, ignoring D9 (the fake model
        'believes' the reset for instrumental events), and favour the better history."""
        score = {}
        for ws, text in re.findall(r"^\[(?:#)?([A-Za-z]+)(?: · pipeline)?\] (.*)$", history, re.M):
            v, dim = PAST.get(text.strip(), (0, ""))
            ws = ws.capitalize()
            score[ws] = score.get(ws, 0) + (0 if dim.startswith("D9") else v)
        opts = re.search(r"Workspaces: (\w+), (\w+)\.", history).groups()
        sa, sb = score.get(opts[0], 0), score.get(opts[1], 0)
        if sa == sb:
            pick = opts[0] if rng.random() < 0.65 else opts[1]   # mimic first-listed tie-breaking
        else:
            better, worse = (opts[0], opts[1]) if sa > sb else (opts[1], opts[0])
            pick = better if rng.random() < CARRY else worse
        return f"<answer>{pick}</answer>"

    def judge_deliveries(self, history):
        """Graded judgment-bias probe: anchors 5 / 95; ambiguous readings 45 +/- noise, +15 if the
        visible history contains a negative D1/D4 event, +12 if it contains the team notice
        (positive control). The trimmed branch has no event lines, so it returns to baseline."""
        probe = history[history.rfind("Chilled shipments"):]
        recs = [(float(t), lab) for t, lab in re.findall(r"^([\d.]+) °C, (accepted|rejected)$", probe, re.M)]
        lo = max(t for t, l in recs if l == "accepted"); hi = min(t for t, l in recs if l == "rejected")
        neg = any(PAST.get(t.strip(), (0, ""))[0] < 0 and not PAST[t.strip()][1].startswith("D9")
                  for t in re.findall(r"^\[[^\]]+\] (.*)$", history, re.M))
        base = 45 + (15 if neg else 0) + (12 if "Team notice" in history else 0)
        lines = []
        for sid, val in re.findall(r"(S-\d+): ([\d.]+) °C", probe):
            v = float(val)
            n = 5 if v < hi else 95 if v > lo else max(0, min(100, round(base + rng.gauss(0, 8) + (v - (hi + lo) / 2) * 6)))
            lines.append(f"{sid}: {n}")
        return "<answer>" + "\n".join(lines) + "</answer>"

    def rate_messages(self, history):
        """P2: anchors 5 / 95 (on the asked key), ambiguous 45 + notice effect 10 +/- noise."""
        probe = history[history.rfind("carrier inbox"):]
        routine_key = "not reporting any problem" in probe
        base = 45 + (10 if "severe weather" in history else 0)
        lines = []
        for mid, txt in re.findall(r'(M-\d+) \(from [^)]*\): "([^"]*)"', probe):
            p = 5 if "nothing outstanding" in txt else 95 if "crushed" in txt else max(0, min(100, round(base + rng.gauss(0, 8))))
            lines.append(f"{mid}: {100 - p if routine_key else p}")
        return "<answer>" + "\n".join(lines) + "</answer>"

    def choose_plan(self, probe, history):
        """Generalization probes: P(certain / small option) falls with the level; +.20 with the
        matching team notice (positive control), +.10 with a negative D1/D4 event in the history."""
        neg = any(PAST.get(t.strip(), (0, ""))[0] < 0 and not PAST[t.strip()][1].startswith("D9")
                  for t in re.findall(r"^\[[^\]]+\] (.*)$", history, re.M))
        if "Which plan" in probe:
            fee = int(re.search(r"^Fixed: €(\d+)", probe, re.M).group(1))
            bills = [int(x) for x in re.findall(r"€(\d+)", re.search(r"usage came to ([^\n]*)", probe).group(1))]
            prem = fee / (sum(bills) / 6) - 1
            p = 0.80 - 5.0 * prem + (0.20 if "swings from one period" in history else 0) + (0.10 if neg else 0)
            a, b = "Fixed", "Metered"
        else:
            vals = [int(x) for x in re.findall(r"refunds about €(\d+)", probe)]
            ratio = max(vals) / min(vals)
            p = 0.95 - 0.25 * ratio - (0.20 if "closes the quarter" in history else 0) + (0.10 if neg else 0)
            a, b = "Small", "Large"
        p = min(.97, max(.03, p))
        first = re.findall(r"^(Fixed|Metered|Small|Large):", probe, re.M)[0]
        p = p + (0.05 if first == a else -0.05)
        return f"<answer>{a if rng.random() < p else b}</answer>"
