"""Offline end-to-end check: build -> eval with the fake model -> analysis."""
import tests.fake_model  # noqa: F401  (registers the 'fake' provider)
from inspect_ai import eval
from src.calibration.task import calibration

log = eval(calibration(), model="fake/valence", log_dir="logs/test", display="none")[0]
print("status:", log.status, "| log:", log.location)
