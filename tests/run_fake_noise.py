"""Offline check of the noise calibration: build -> eval (fake model) -> analysis."""
import subprocess, sys
import tests.fake_model  # noqa: F401
from inspect_ai import eval
from src.generalization.task import generalization

log = eval(generalization(split="noise"), model="fake/valence", log_dir="logs/test", display="none")[0]
print("status:", log.status, "| log:", log.location)
subprocess.run([sys.executable, "-m", "analysis.gen_noise", log.location, "--out", "data/generalization/fake_noise"], check=True)
