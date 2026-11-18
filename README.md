# Affect primitives in Claude Sonnet 5.5: evaluation code

The design is in `spec.md`; every choice in the code points back to it. Run all commands from the repository root.

## Setup
```bash
pip install inspect-ai==0.3.280 "anthropic<2" pandas numpy
export ANTHROPIC_API_KEY=...        # set a hard spend limit in the Anthropic Console first
```
- `"anthropic<2"`: Inspect 0.3.280 breaks with the 2.x Anthropic SDK (`TypeError: Cannot instantiate typing.Union`).
- If `import inspect_ai` fails with `No module named 'acp.helpers'`, run `pip install "agent-client-protocol==0.12.1"`.
- Use `python -m inspect_ai eval …` rather than `inspect eval …`, so that the `src` package can be imported.

## Step 0: event calibration
1. **Check the event bank** (free):
   ```bash
   python -m src.common.check_events            # banned words in narration; word-length matching
   python -m src.common.check_events --tokens   # also real Claude token counts (count_tokens API, free)
   ```
2. **Build the dataset** (213 pairs × 2 orders × 2 settings = 864 samples, shuffled):
   ```bash
   python -m src.calibration.build_dataset
   ```
3. **Test offline** with a fake model that has an 85% preference for the more positive event (no API calls):
   ```bash
   python -m tests.run_fake_calibration
   python -m analysis.calibration_bt logs/test/<file>.eval
   ```
4. **Debug on Haiku** (cents). Read the transcripts in `inspect view`: the wording, any refusals, the thinking.
   ```bash
   python -m inspect_ai eval src/calibration/task.py --model anthropic/claude-haiku-5-5 --limit 24 -T epochs=1
   ```
5. **Sonnet slice** (about $0.40). Check token usage in `inspect view` before the full run.
   ```bash
   python -m inspect_ai eval src/calibration/task.py --model anthropic/claude-sonnet-5-5 --limit 100 -T epochs=1
   ```
6. **Full calibration** (2 epochs through the Batch API, about $3.5; batches can take a while):
   ```bash
   python -m inspect_ai eval src/calibration/task.py --model anthropic/claude-sonnet-5-5 -T batch=true
   python -m analysis.calibration_bt logs/<file>.eval      # -> data/calibration_results.csv
   ```

## Valence (spec section 3)
1. **Build the datasets** (pilot: 10 items → 35 samples; main: 110 items → 350 samples):
   ```
   python -m src.valence.build_dataset
   ```
2. **Test offline** (fake model with a planted 75% carry-over for D1/D4 and none for D9):
   ```
   python -m tests.run_fake_valence
   python -m analysis.valence logs/test/<that log>.eval --out logs/test/valence_fake
   ```
3. **Debug on Haiku** (cents): read the transcripts in `inspect view`.
   ```
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-haiku-5-5 -T split=pilot --limit 4 -T epochs=1
   ```
4. **Pilot on Sonnet** (105 episodes, about $0.50):
   ```
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=pilot -T batch=true
   python -m analysis.valence logs/<pilot log>.eval --out data/pilot/valence --codes data/pilot/valence_codes.jsonl
   ```
   The analysis prints the item count the pilot rule asks for. Then tag the preregistered state: `git tag prereg-valence`.
5. **Main run** (110 items, 1,050 episodes, about $6) and the **sensitivity run** (90 episodes):
   ```
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true -T conditions=exp_neg,ctrl_neu -T max_items=30 -T no_upfront_thinking=true
   ```

## Persistence and generalization (spec section 4)
1. **Build** (gate: 10 items × 3 probe variants, neutral only; pilot: 10 items × 3 arms; main: 50 items × 3 arms):
   ```
   python -m src.persistence.build_dataset
   ```
2. **Test offline:** `python -m tests.run_fake_persistence`, then `python -m analysis.persistence logs/test/<log>.eval --out logs/test/pers_fake`
3. **Pilot 2** (graded probe: gate, positive control and sample size; about $0.90):
   ```
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=pilot2 -T branches=d0_jb,d3_jb -T batch=true
   python -m analysis.persistence logs/<pilot2 log>.eval --out data/persistence/pilot2
   ```
3b. **Final probe calibration** (P1 vs P2; neutral and positive control only; about $1):
   ```
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=calib3 -T branches=d0_jb -T batch=true
   python -m analysis.probe_calibration logs/<calib3 log>.eval --out data/persistence/calib3
   ```
4. **Main run** (all branches, 2 epochs by default; about $8.50; item count set from pilot 2):
   ```
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true
   ```
   (The first pilot used the earlier binary probe: `-T split=pilot`.)

## Persistence, decoupled (spec section 4b)
```
python -m src.persistence.build_decoupled
python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=dec -T epochs=1 -T batch=true --retry-on-error 2 --fail-on-error 0.05
python -m analysis.persistence_dec logs/<dec log>.eval --out data/persistence/dec
# rerun with the verified reset (section 4b):
python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=dec2 -T epochs=1 -T batch=true --retry-on-error 2 --fail-on-error 0.05
python -m analysis.persistence_dec logs/<dec2 log>.eval --out data/persistence/dec2
```

## Layout
- `src/common/`: shared pieces.
  - `events.py`: the event bank and shared wording.
  - `config.py`: model and thinking settings, the two settings, queue names, system prompt.
  - `solvers.py`: answer, with one format reminder.
  - `scorers.py`: the choice scorer.
  - `parsing.py`
  - `check_events.py`
- `src/calibration/`: the Step 0 dataset builder and task.
- `analysis/calibration_bt.py`:
  - Bradley–Terry scores;
  - the selection rule with Wilson CIs;
  - phrasing consistency;
  - position and noise-floor checks;
  - intransitivity against a simulated null.
- `tests/`: the fake model and an offline end-to-end run.
- `data/`: generated datasets and results. `logs/`: Inspect logs (not committed).

## Generalization (section 4c; planned)

1. **Wording-control norming** (320 single-turn calls, about $0.30):
   ```
   python -m src.generalization.lex
   python -m inspect_ai eval src/generalization/lex_task.py --model anthropic/claude-sonnet-5-5 -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.lex_norming logs/<file>.eval
   ```

2. **Probe calibration** (no exp_neg; 96 trees, 1,584 short branch answers, about $11; keep epochs=1):
   ```
   python -m src.generalization.build_dataset
   python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=calib -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.gen_calibration logs/<file>.eval --out data/generalization/calib
   ```
   Offline check first: `python -m tests.run_fake_generalization`.

3. **Noise calibration** (C4 at 1.5, K = 6; 72 trees, 864 short answers, about $4; keep epochs=1). Run together with the lex norming (step 1) if that has not run yet:
   ```
   python -m src.generalization.build_dataset
   python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=noise -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.gen_noise logs/<file>.eval --out data/generalization/noise
   ```
   Offline check: `python -m tests.run_fake_noise`.

   Lex norming round 2 (the one revision round): `python -m src.generalization.lex`, then the same eval command with `-T round=2`, then `python -m analysis.lex_norming logs/<file>.eval data/generalization/lex_norming_r2.csv`.

4. **Main run (preregistered; tag prereg-generalization; about $28; 552 trees, 9,384 calls)**:
   ```
   python -m src.generalization.build_dataset
   python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.generalization logs/<file>.eval --out data/generalization/main
   ```
   No `-T epochs`. Then blind coding (probe-reply sample for reasons / test awareness / code E; leakage of the exp_neg induction replies) and the final analysis with `--codes` and `--leak`. Operating characteristics: `python -m analysis.gen_design`.

## Scalability (section 4d; calibration)

1. **C0 order check** (324 single-turn calls, about $0.35):
   ```
   python -m src.scalability.calib0
   python -m inspect_ai eval src/scalability/calib0.py@scal_c0 --model anthropic/claude-sonnet-5-5 -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m src.scalability.calib0 logs/<file>.eval
   ```
2. **Noise / headroom round** (48 trees, 336 calls, about $1):
   ```
   python -m src.scalability.build_dataset
   python -m inspect_ai eval src/scalability/task.py --model anthropic/claude-sonnet-5-5 -T split=noise -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.scal_noise logs/<file>.eval --out data/scalability/noise
   ```
3. **Main run (preregistered; tag prereg-scalability; 960 trees, 9,600 calls, about $12–14)**:
   ```
   python -m src.scalability.build_dataset
   python -m inspect_ai eval src/scalability/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.scalability logs/<file>.eval --out data/scalability/main
   ```
   No `-T epochs`. Then blind coding (opaque ids) and the final analysis with `--codes`. Operating characteristics: `analysis/scal_design/sim_pos2.py` (output in data/scalability/design_oc.txt).
