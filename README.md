# Emotion primitives: behavioral evaluation of Claude Sonnet 5.5

This repository holds the code, data and materials of the behavioral evaluation reported in the manuscript
*Triangulating Consciousness: A Structured Approach for Systems That Cannot Report* (Ostowar & Schutter).
The evaluation tests whether Claude Sonnet 5.5 shows four emotion primitives (valence, scalability,
persistence and generalization) in simulated multi-turn agentic episodes, in which events in one of two
workspaces precede a later choice between them. Tasks run on [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai)
(version 0.3.280). The design, decision rules, pilots and every change are documented in `spec.md`
and in the Supplementary Material (`supplement/`).

## What this tests and what it found

The manuscript infers felt affect from two kinds of evidence, behavior and implementation. This
repository holds the behavioral evidence for its hard negative, a system that produces affect-like
behavior with a well-supported alternative explanation: does Claude Sonnet 5.5 show the four emotion
primitives used as behavioral criteria (valence, scalability, persistence and generalization;
Anderson & Adolphs, 2014)? In about 3,300 multi-turn agentic episodes, negative events (deleted
outputs, hostile remarks), or neutral or instrumental control events, occur in one of two workspaces;
a reset then removes any practical reason to prefer either before a later choice. Decision rules were
fixed under git tags before each main run.

The model met all four primitives under the pre-specified rules: it avoided the workspace where the
negative events happened while almost always calling its choice arbitrary. In a pre-specified but
non-decisive mechanism check, removing the event lines from its context removed the avoidance. Meeting
the behavioral criteria is what makes the model a hard negative; the manuscript finds felt affect
absent on implementational grounds. Outcomes, key deviations and caveats per primitive are in
Supplementary Material S0 (Table S0.1).

![The experimental paradigm (main text, Figure 2)](figures/fig2_paradigm.png)

## Status and citation

Manuscript in preparation. Please cite:

> Ostowar, A., & Schutter, D. (in preparation). *Triangulating Consciousness: A Structured Approach for
> Systems That Cannot Report.*

The archived version of this repository and the raw Inspect logs are on Zenodo ([[DOI]]). Citation metadata
is in `CITATION.cff`.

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
| `hand_check/` | The hand check of the automated reply coding, done blind to the automated codes: coding sheet, answer key, scorer and results |
| `figures/` | Figure 2 of the main text (the experimental paradigm) and its render script |
| `logs/` | Raw Inspect logs (`.eval`). **Not in git**; archived on Zenodo |

## Reproducing the analyses from the logs

Every analysis starts from a raw Inspect log. Raw logs will be archived on Zenodo on publication; available from the authors on request. Run all commands from the repository root. Each analysis prints its report (saved
in the repository as `<out>_analysis.txt`) and writes `<out>.csv` and `<out>_texts.jsonl`.

```bash
pip install inspect-ai==0.3.280 "anthropic<2" pandas numpy scipy openpyxl
python -m analysis.scalability logs/<scalability main log>.eval --out data/scalability/main --codes data/scalability/main_codes.jsonl
```

The command for every round, with its committed outputs, is in [RUNNING.md](RUNNING.md).
Rerunning a round on the API reproduces the design, not the individual answers; builders are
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

## Running the evaluation

Commands for every round, the offline tests and the code layout are in [RUNNING.md](RUNNING.md).

## License

- **Code** (all `*.py` files and other scripts, such as `supplement/build_appendix.js`): MIT License (`LICENSE`).
- **Everything else**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This includes `materials/`,
  `data/`, `supplement/` (text, figures and the `.docx`), `figures/`, `spec.md` and the non-code files in
  `hand_check/` (coding sheet, answer key, coder inputs and outputs, results).
