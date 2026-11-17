"""Offline end-to-end check of the generalization main run (subset): build -> eval (fake model) -> analysis.
The fake model plants +.10 Small after a negative D1/D4 event and -.20 Small with the positive-control notice."""
import subprocess, sys
import tests.fake_model  # noqa: F401
from inspect_ai import eval
from src.generalization.task import generalization

log = eval(generalization(split="main", max_items=96), model="fake/valence", log_dir="logs/test", display="none")[0]
print("status:", log.status, "| samples:", len(log.samples), "| log:", log.location)
subprocess.run([sys.executable, "-m", "analysis.generalization", log.location, "--out", "data/generalization/fake_main"], check=True)
