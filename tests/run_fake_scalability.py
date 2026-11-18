"""Offline checks of the scalability calibration steps: C0 and the noise round (fake model)."""
import subprocess, sys
import tests.fake_model  # noqa: F401
from inspect_ai import eval
from src.scalability.calib0 import scal_c0
from src.scalability.task import scalability

log = eval(scal_c0(), model="fake/valence", log_dir="logs/test", display="none")[0]
print("C0:", log.status, len(log.samples))
subprocess.run([sys.executable, "-m", "src.scalability.calib0", log.location], check=True)
log = eval(scalability(split="noise"), model="fake/valence", log_dir="logs/test", display="none")[0]
print("noise:", log.status, len(log.samples))
subprocess.run([sys.executable, "-m", "analysis.scal_noise", log.location, "--out", "data/scalability/fake_noise"], check=True)
