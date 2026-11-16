"""Offline end-to-end check of the persistence/generalization pipeline with the fake model."""
from inspect_ai import eval

import tests.fake_model  # noqa: F401
from src.persistence.task import persistence

if __name__ == "__main__":
    log = eval(persistence(split="main", epochs=2), model="fake/valence", log_dir="logs/test")[0]
    print(f"status: {log.status} | log: {log.location}")
