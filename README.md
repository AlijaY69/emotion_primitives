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
