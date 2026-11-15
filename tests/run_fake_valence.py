"""Offline end-to-end check of the valence pipeline with the fake model (no API calls)."""
from inspect_ai import eval

import tests.fake_model  # noqa: F401  (registers the 'fake' provider)
from src.valence.task import valence

if __name__ == "__main__":
    log = eval(valence(split="main"), model="fake/valence", log_dir="logs/test")[0]
    print(f"status: {log.status} | log: {log.location}")
