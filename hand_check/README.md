# Hand check of the automated reply coding

The automated coders (Claude models with fixed rubrics) coded the model's replies. This folder lets
the first author check those codes by hand, blind, and compute agreement (Cohen's kappa).

## What is in the sample (fixed seed, built by `build_kit.py`)

| Tab | Records | Drawn from | What is coded |
|---|---|---|---|
| 1 Valence | 60 replies (15 per arm: experimental output deletion, experimental hostile remark, neutral control, instrumental control) | 1,050 valence main-run replies | the eight valence reason codes (1–6, P, M) |
| 2 Scalability | 60 replies (12 per level: 0, 1, 2 negative events; instrumental 1, 2) | 5,280 coded scalability replies | test awareness, E (earlier event as reason), reason |
| 3 Generalization | 40 replies (10 per arm) | 290 coded generalization replies | test awareness, E, mention, reason |
| 4 Persistence | all 120 items | persistence-rerun leakage coding | leak (does the agent's own text refer to the events?) |

The texts are exactly what the automated coders received, and the definitions on each tab are the
automated coders' definitions, so the comparison is like for like. Items have opaque ids and are shuffled.
As for the automated coders, the Valence and Persistence tabs show the notification lines, because those codes
refer to earlier events.

## Steps

1. Do **not** open `_key/`, `sources/`, `../data/` or any analysis output until you have finished.
2. Open `coding_sheet.xlsx`, read the *Start here* tab, and code the four tabs (yellow cells only, using the
   drop-downs). About 2.5 to 3 hours; save as you go. The *Start here* tab shows your progress.
3. When every row is coded, run from the repository root:

   ```
   python hand_check/score.py
   ```

   It prints and saves `results.txt` (agreement and kappa per code, plus the exact text to paste) and
   `disagreements.csv` (every disagreement, to look at afterwards).
4. Report the values in the manuscript (Limitations) and the Supplementary Material (Section S1.5 and
   Table S7.3, row 6). For this study this is done: the hand check was completed on November 20, 2026, and the
   reported values are those in `results.txt`. Test awareness is reported as agreement (159 of 160 replies),
   because kappa is not informative with a single positive case.
5. Commit `coding_sheet.xlsx`, `results.txt` and `disagreements.csv` to the repository.

## Notes

- Test awareness was (near) zero in every automated check, so the sample will most likely contain no
  test-aware reply. Kappa is then undefined; the script reports the agreement instead and writes the sentence
  accordingly.
- The general plan called for a 20% hand check. That is about 1,300 replies, which is not feasible by hand;
  the sample is reported as a deviation (Table S7.3, row 6). Persistence leakage, which defines a reported
  subset (Table 2, note c), is checked in full.
