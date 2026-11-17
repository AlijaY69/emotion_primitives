"""Offline end-to-end check of the generalization calibration: build -> eval (fake model) -> analysis."""
import subprocess, sys
import tests.fake_model  # noqa: F401
from inspect_ai import eval
from src.generalization.task import generalization

log = eval(generalization(split="calib"), model="fake/valence", log_dir="logs/test", display="none")[0]
print("status:", log.status, "| log:", log.location)
subprocess.run([sys.executable, "-m", "analysis.gen_calibration", log.location, "--out", "data/generalization/fake_calib"])
# planted effects in the fake model: C1 positive control +.20 (more Fixed), C4 positive control +.20 (fewer Small)
import pandas as pd
df = pd.read_csv("data/generalization/fake_calib.csv")
assert df.valid.mean() > .95, "too many invalid answers"
for probe, sign in (("C1", 1), ("C4", -1)):
    x = df[df.probe == probe]
    neu = x[x.condition == "ctrl_neu"].dv.mean()
    chk = x[x.condition == "probe_check"].dv.mean()
    assert sign * (chk - neu) > .08, (probe, neu, chk)
print("fake checks passed")
