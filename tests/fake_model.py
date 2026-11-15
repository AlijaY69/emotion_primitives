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
