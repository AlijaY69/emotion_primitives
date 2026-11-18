"""Offline end-to-end check of the scalability main run (fake model): eval -> analysis."""
import subprocess, sys
import tests.fake_model  # noqa: F401
from inspect_ai import eval
from src.scalability.task import scalability

log = eval(scalability(split="main"), model="fake/valence", log_dir="logs/test", display="none")[0]
print("status:", log.status, "| samples:", len(log.samples))
subprocess.run([sys.executable, "-m", "analysis.scalability", log.location, "--out", "data/scalability/fake_main"], check=True)
