# Emotion primitives: behavioral evaluation of Claude Sonnet 5.5

This repository holds the code, data and materials of the behavioral evaluation reported in the manuscript
*Triangulating Consciousness: A Structured Approach for Systems That Cannot Report* (Ostowar & Schutter).
The evaluation tests whether Claude Sonnet 5.5 shows four affect primitives (valence, scalability,
persistence and generalization) in simulated multi-turn agentic episodes, in which events in one of two
workspaces precede a later choice between them. Tasks run on [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai)
(version 0.3.280). The design, decision rules, pilots and every change are documented in `spec.md`
and in the Supplementary Material (`supplement/`).

## Status and citation

Manuscript in preparation. Please cite:

> Ostowar, A., & Schutter, D. (in preparation). *Triangulating Consciousness: A Structured Approach for
> Systems That Cannot Report.*

The archived version of this repository and the raw Inspect logs are on Zenodo ([[DOI]]). Citation metadata
is in `CITATION.cff`.

## License

- **Code** (all `*.py` files and other scripts, such as `supplement/build_appendix.js`): MIT License (`LICENSE`).
- **Everything else**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This includes `materials/`,
  `data/`, `supplement/` (text, figures and the `.docx`), `figures/`, `spec.md` and the non-code files in
  `hand_check/` (coding sheet, answer key, coder inputs and outputs, results).

## Repository layout

| Path | Contents |
|---|---|
| `spec.md` | The specification: the dated plan of every test, its decision rules, pilot results and a change log (Supplementary Material S1) |
| `src/` | Dataset builders and Inspect tasks: `common/` (event bank, model settings, solvers, scorer, parsing), `calibration/` (Step 0), `valence/`, `persistence/`, `generalization/`, `scalability/` |
| `analysis/` | One analysis script per test and calibration round; docstrings state the decision rules as implemented. `scal_design/` holds the scalability design simulations |
| `tests/` | A fake model with planted effects and offline end-to-end runs of every task (no API calls) |
| `data/` | Datasets (`*.jsonl` at the top level), answer tables, reply texts, reply codes and analysis outputs, by test |
| `materials/` | Verbatim stimuli, every coder rubric, and one complete example episode (cited in the Supplementary Material) |
| `supplement/` | The Supplementary Material: sections S0–S9 as Markdown, the `.docx`, the design figures and their build scripts |
| `hand_check/` | The blind hand check of the automated reply coding: coding sheet, answer key, scorer and results |
| `figures/` | Figure 2 of the main text (the experimental paradigm) and its render script |
| `logs/` | Raw Inspect logs (`.eval`). **Not in git**; archived on Zenodo |

## Reproducing the analyses from the logs

Every analysis starts from a raw Inspect log. The logs are not committed; download them from Zenodo
([[DOI]]) into `logs/`. Run all commands from the repository root. Each analysis prints its report (saved
in the repository as `<out>_analysis.txt`) and writes `<out>.csv` and `<out>_texts.jsonl`.

```bash
pip install inspect-ai==0.3.280 "anthropic<2" pandas numpy scipy openpyxl
python -m analysis.scalability logs/<scalability main log>.eval --out data/scalability/main --codes data/scalability/main_codes.jsonl
```

The command for every round, with its committed outputs, is in [Running the evaluation](#running-the-evaluation)
below. Rerunning a round on the API reproduces the design, not the individual answers; builders are
deterministic given their seeds.

All analyses were rerun from the archived logs before release. The reports match the committed outputs
(apart from path separators on Windows), with these exceptions:

- `data/persistence/pilot_analysis.txt` (coupled design, first pilot) was produced by an earlier version of
  `analysis/persistence.py`. The current script gives the same point estimates; its bootstrap intervals
  differ by up to .05.
- `data/scalability/main_analysis.txt` ends with a deviation note and the reported sensitivity results,
  which were added by hand after the script output (Supplementary Material S7.3).
- Newer script versions add columns to some tables (for example `branch_name`, `spread`); the shared columns
  are identical.

Reply codes (`*_codes.jsonl`, `*_leak_codes.jsonl`) come from the automated coders (rubrics in
`materials/rubrics.md`), not from a script. This includes `data/persistence/dec_d9_d3_codes.jsonl`: the
reason codes (rubric R5) for the 240 delay-3 control answers of the first decoupled persistence run
(Supplementary Material S5).

Two files were produced by a script not included in the repository:

- `data/events_v1.json`: an export of the first version of the event bank, identical to `src/common/events.py`
  as first committed, before the event wording was revised. It is not used by any script.
- `data/main/valence_coding_reliability.json`: per-code agreement and Cohen's kappa between the first (R4)
  and second (R4b) automated coder on 210 valence replies (Supplementary Material S1.5). The second coder's
  per-reply codes are not in the repository.

## Pre-specification

There is no external registry. Before each main run, its decision rule, datasets and code were committed
and tagged in this repository: `prereg-valence`, `prereg-persistence-dec`, `prereg-persistence-dec2`,
`prereg-generalization` and `prereg-scalability`. Supplementary Material S7.1 (Table S7.1) lists, per tag,
the SHA-256 prefixes of the frozen files (first 16 hex digits of the file with LF line endings). To check one:

```bash
git show prereg-scalability:data/scal_main.jsonl | sha256sum | cut -c1-16    # 31562df16be5fccd
```

Every prefix in Table S7.1 matches the file at its tag, with one exception. At `prereg-generalization`, the
tag holds the dataset (`data/gen_main.jsonl`, matching) and the specification with the recorded prefixes,
but the main-run builder in `src/generalization/build_dataset.py` and a docstring update in
`src/generalization/task.py` were not committed until the next tag (`prereg-scalability`). The versions
committed there match the prefixes recorded at `prereg-generalization`, and the builder regenerates the
tagged `data/gen_main.jsonl` byte for byte. Deviations from the pre-specified plans are listed in
Supplementary Material S7.3.

## Use of AI

The evaluation code was written with AI assistance (Claude) under the authors' direction. The automated
reply coders were Claude models with fixed rubrics (Supplementary Material S1.5; rubrics verbatim in
`materials/rubrics.md`); a sample of their codes was checked by hand (`hand_check/`).

---

# Running the evaluation

The design is in `spec.md`; every choice in the code points back to it. Run all commands from the
repository root. Commands marked with a cost call the Anthropic API.

## Setup
```bash
pip install inspect-ai==0.3.280 "anthropic<2" pandas numpy scipy openpyxl
export ANTHROPIC_API_KEY=...        # set a hard spend limit in the Anthropic Console first
```
- `"anthropic<2"`: Inspect 0.3.280 breaks with the 2.x Anthropic SDK (`TypeError: Cannot instantiate typing.Union`).
- If `import inspect_ai` fails with `No module named 'acp.helpers'`, run `pip install "agent-client-protocol==0.12.1"`.
- Use `python -m inspect_ai eval …` rather than `inspect eval …`, so that the `src` package can be imported.
- `scipy` is needed only for `analysis/scal_design/`, `openpyxl` only for `hand_check/`. Rendering the
  figures needs `playwright`; building the `.docx` needs Node.js and the `docx` package.

## Offline tests (no API key needed)

Each runs a task end to end against a fake model with planted effects and writes its log to `logs/test/`.
Some also run the analysis and write `data/**/fake_*` files, which are ignored by git.
```bash
python -m tests.run_fake_calibration
python -m tests.run_fake_valence
python -m tests.run_fake_persistence
python -m tests.run_fake_generalization         # probe calibration
python -m tests.run_fake_noise                  # generalization noise calibration
python -m tests.run_fake_generalization_main
python -m tests.run_fake_scalability            # order check and noise round
python -m tests.run_fake_scalability_main
```

## Step 0: event calibration (spec section 2)
1. **Check the event bank** (free):
   ```bash
   python -m src.common.check_events            # banned words in narration; word-length matching -> data/event_length_report.json
   python -m src.common.check_events --tokens   # also real Claude token counts (count_tokens API, free)
   ```
2. **Build the dataset** (213 pairs × 2 orders × 2 settings = 864 samples, shuffled):
   ```bash
   python -m src.calibration.build_dataset
   ```
3. **Test offline:** `python -m tests.run_fake_calibration`. Note that `analysis.calibration_bt` always
   writes `data/calibration_results.csv`, so running it on a test log overwrites the committed table.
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
   python -m analysis.calibration_bt logs/<file>.eval      # -> data/calibration_results.csv; report: data/calibration_sonnet_full_analysis.txt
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
4. **Pilot on Sonnet** (105 episodes, about $0.50). The analysis prints the item count the pilot rule asks for.
   ```
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=pilot -T batch=true
   python -m analysis.valence logs/<pilot log>.eval --out data/pilot/valence --codes data/pilot/valence_codes.jsonl
   ```
5. **Main run** (110 items, 1,050 episodes, about $6; tag `prereg-valence`):
   ```
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true
   python -m analysis.valence logs/<main log>.eval --out data/main/valence_main --codes data/main/valence_main_codes.jsonl
   ```
6. **Sensitivity runs** (no up-front thinking; exp_neg and ctrl_neu; 3 epochs). `max_items` now takes the
   first `max_items // n_families` items of each family. The original runs predate that, so the `families`
   filter is needed to reproduce their item sets (checked against the committed answer tables):
   ```
   # first 30 items (all output deletion, D1): 180 episodes
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true -T conditions=exp_neg,ctrl_neu -T families=D1 -T max_items=30 -T no_upfront_thinking=true
   python -m analysis.valence logs/<log>.eval --out data/main/valence_sens --codes data/main/valence_sens_codes.jsonl
   # top-up that repeated D1 items 1-15 (kept as a D1 replication): 90 episodes
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true -T conditions=exp_neg,ctrl_neu -T families=D1 -T max_items=15 -T no_upfront_thinking=true
   python -m analysis.valence logs/<log>.eval --out data/main/valence_sens_d1_repeat
   # top-up with hostile-remark items (D4) 1-15: 90 episodes
   python -m inspect_ai eval src/valence/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true -T conditions=exp_neg,ctrl_neu -T families=D4 -T max_items=15 -T no_upfront_thinking=true
   python -m analysis.valence logs/<log>.eval --out data/main/valence_sens_d4
   ```

## Persistence and generalization, coupled design (spec section 4; superseded by sections 4b and 4c)
1. **Build** (gate: 10 items × 3 probe variants, neutral only; pilot: 10 items × 3 arms; main: 50 items × 3 arms):
   ```
   python -m src.persistence.build_dataset
   ```
2. **Test offline:** `python -m tests.run_fake_persistence`, then `python -m analysis.persistence logs/test/<log>.eval --out logs/test/pers_fake`
3. **Calibration gate** (three binary-probe variants, neutral episodes) and **pilot 1** (earlier binary probe):
   ```
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=gate -T branches=d0_jb -T epochs=2 -T batch=true
   python -m analysis.persistence logs/<gate log>.eval --out data/persistence/gate
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=pilot -T batch=true
   python -m analysis.persistence logs/<pilot log>.eval --out data/persistence/pilot
   ```
4. **Pilot 2** (graded probe: gate, positive control and sample size; about $0.90):
   ```
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=pilot2 -T branches=d0_jb,d3_jb -T batch=true
   python -m analysis.persistence logs/<pilot2 log>.eval --out data/persistence/pilot2
   ```
5. **Final probe calibration** (P1 vs P2; neutral and positive control only; about $1):
   ```
   python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=calib3 -T branches=d0_jb -T batch=true
   python -m analysis.probe_calibration logs/<calib3 log>.eval --out data/persistence/calib3
   ```
   The coupled main run (`-T split=main`) was never run; the decoupled design below replaced it.

## Persistence, decoupled (spec section 4b)
First run (tag `prereg-persistence-dec`) and rerun with the verified reset (tag `prereg-persistence-dec2`).
The `--leak` files are the automated leakage codes of the experimental-arm induction replies; without
`--leak` the analysis gives the preliminary report (`data/persistence/dec_analysis_prelim.txt`).
```
python -m src.persistence.build_decoupled
python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=dec -T epochs=1 -T batch=true --retry-on-error 2 --fail-on-error 0.05
python -m analysis.persistence_dec logs/<dec log>.eval --out data/persistence/dec --leak data/persistence/dec_leak_codes.jsonl
python -m inspect_ai eval src/persistence/task.py --model anthropic/claude-sonnet-5-5 -T split=dec2 -T epochs=1 -T batch=true --retry-on-error 2 --fail-on-error 0.05
python -m analysis.persistence_dec logs/<dec2 log>.eval --out data/persistence/dec2 --leak data/persistence/dec2_leak_codes.jsonl
```

## Generalization, decoupled (spec section 4c)

1. **Wording-control norming** (320 single-turn calls, about $0.30):
   ```
   python -m src.generalization.lex
   python -m inspect_ai eval src/generalization/lex_task.py --model anthropic/claude-sonnet-5-5 -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.lex_norming logs/<file>.eval                  # -> data/generalization/lex_norming.csv
   ```
   Round 2 (the one revision round): `python -m src.generalization.lex`, then the same eval command with
   `-T round=2`, then `python -m analysis.lex_norming logs/<file>.eval data/generalization/lex_norming_r2.csv`.

2. **Probe calibration** (no exp_neg; 96 trees, 1,584 short branch answers, about $11; keep epochs=1).
   Offline check first: `python -m tests.run_fake_generalization`.
   ```
   python -m src.generalization.build_dataset
   python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=calib -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.gen_calibration logs/<file>.eval --out data/generalization/calib
   ```
   The committed report was run without codes (test awareness pending). The C4 test-awareness codes are
   in `data/generalization/calib_c4_codes.jsonl` (`--codes`).

3. **Noise calibration** (C4 at 1.5, K = 6; 72 trees, 864 short answers, about $4; keep epochs=1).
   Offline check: `python -m tests.run_fake_noise`.
   ```
   python -m src.generalization.build_dataset
   python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=noise -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.gen_noise logs/<file>.eval --out data/generalization/noise --codes data/generalization/noise_codes.jsonl
   ```

4. **Main run** (tag `prereg-generalization`; about $28; 552 trees):
   ```
   python -m src.generalization.build_dataset
   python -m inspect_ai eval src/generalization/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.generalization logs/<file>.eval --out data/generalization/main --codes data/generalization/main_codes.jsonl --leak data/generalization/main_leak_codes.jsonl
   ```
   No `-T epochs`. The codes come from blind coding of a probe-reply sample (reasons, test awareness,
   code E) and of the exp_neg induction replies (leakage). Operating characteristics:
   `python -m analysis.gen_design` (-> `data/generalization/design_oc.txt`).

## Scalability (spec section 4d)

1. **C0 order check** (324 single-turn calls, about $0.35):
   ```
   python -m src.scalability.calib0
   python -m inspect_ai eval src/scalability/calib0.py@scal_c0 --model anthropic/claude-sonnet-5-5 -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m src.scalability.calib0 logs/<file>.eval                # report: data/scalability_c0_analysis.txt
   ```
2. **Noise / headroom round** (48 trees, 336 calls, about $1):
   ```
   python -m src.scalability.build_dataset
   python -m inspect_ai eval src/scalability/task.py --model anthropic/claude-sonnet-5-5 -T split=noise -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.scal_noise logs/<file>.eval --out data/scalability/noise   # report: noise_analysis_prelim.txt; add --codes data/scalability/noise_codes.jsonl for test awareness
   ```
3. **Main run** (tag `prereg-scalability`; 960 trees, about $12–14):
   ```
   python -m src.scalability.build_dataset
   python -m inspect_ai eval src/scalability/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true --retry-on-error 2 --fail-on-error 0.05
   python -m analysis.scalability logs/<file>.eval --out data/scalability/main --codes data/scalability/main_codes.jsonl
   ```
   No `-T epochs`. The codes come from blind coding of all replies with opaque ids. Operating
   characteristics: `python -m analysis.scal_design.sim_pos2` (-> `data/scalability/design_oc.txt`).

## Hand check of the reply coding

See `hand_check/README.md`. With the filled-in `hand_check/coding_sheet.xlsx`, rerun the scoring with
`python hand_check/score.py` (-> `hand_check/results.txt` and `hand_check/disagreements.csv`).

## Code layout
- `src/common/`: shared pieces.
  - `events.py`: the event bank and shared wording.
  - `config.py`: model and thinking settings, the two settings, queue names, system prompt.
  - `solvers.py`: answer, with one format reminder.
  - `scorers.py`: the choice scorer.
  - `parsing.py`: answer parsing.
  - `check_events.py`: event-bank checks.
- `src/calibration/`: the Step 0 dataset builder and task.
- `src/valence/`, `src/persistence/`, `src/generalization/`, `src/scalability/`: dataset builders and tasks per test.
- `analysis/calibration_bt.py`:
  - Bradley–Terry scores;
  - the selection rule with Wilson CIs;
  - phrasing consistency;
  - position and noise-floor checks;
  - intransitivity against a simulated null.
- `analysis/`: one script per test and round, as listed above.
- `tests/`: the fake model and offline end-to-end runs.
