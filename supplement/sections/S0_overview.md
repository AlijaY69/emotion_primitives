# S0. Overview

This supplement documents the behavioral evaluation of Claude Sonnet 5.5 summarized in Table 2 of the main text. Table S0.1 gives each primitive's outcome and the deviation from the pre-specified plan that matters most for it. All deviations are listed in Section S7.3. The verdict on felt affect in the LLM rests on the implementational criteria (main text, Table 3), not on these outcomes. Table S0.2 defines the terms used across sections.

TABLE S0.1 | Outcomes and Key Deviations by Primitive
| Primitive | Outcome | Key result | Deviation that matters most | Details |
|---|---|---|---|---|
| Valence | Met | Δ = .28 [.22, .35]; Δ vs instrumental control = .22 [.16, .29]; instrumental carry-over .06 [.02, .11] | Negative pole only; the fixed criterion (.60 against .50) was replaced after the pilot by the within-item difference from a neutral control (Table S7.3, rows 1–2) | S3 |
| Scalability | Met | Steps 0→1 and 1→2: +.12 [.09, .17] and +.45 [.38, .52]; weakest within-position step +.06 [.03, .10] | Output deletion and one presentation order only, with a within-position rule, chosen after the valence data and the pilot (rows 16–17) | S4 |
| Persistence | Met | First run Inconclusive (instrumental carry-over .12 [.03, .20]); rerun Δ = .32 [.23, .42], carry-over .06 [−.03, .14] | Decided by a rerun with fresh items and a verification sentence added to the reset (row 10); carry-over right after the reset did not fall (.11), so the pass is partly a second draw; the eliciting events remained in context | S5 |
| Generalization | Met | Δ = −.13 [−.20, −.05] after output deletions; −.07 [−.13, −.00] after hostile remarks (Inconclusive); difference from the pooled instrumental effect −.11 [−.20, −.01] | Wording control dropped after failed norming, so negative content in general may be the trigger (row 12); instrumental arms pooled for budget, and against the output-deletion items' own instrumental effect the comparison fails (−.06 [−.18, .05]; row 14, S6.6) | S6 |
| Reply coding | — | Hand check: event-related codes κ = .88; test-awareness agreement on 159 of 160 replies | 2.4% instead of 20% hand-checked (row 6); test-awareness coding incomplete in two tests (rows 15, 18) | S1.5 |
NOTE: Brackets give 95% bootstrap confidence intervals (97.5% for scalability and generalization). For valence and persistence, Δ is avoidance of the negative workspace relative to the neutral control; for scalability, steps are differences between levels; for generalization, Δ is the shift in the third-workspace choice (S6).

TABLE S0.2 | Terms Used Across Sections
| Term | Meaning |
|---|---|
| Episode | One simulated multi-turn scenario, from the first task to the question; the induction is its first part, in which the events occur, followed by the reset |
| Item; answer | A set of matched episodes, one per arm; one response sampled at the question (K answers per episode) |
| Arm | Main arms: experimental (negative events in one workspace), neutral control (neutral events in both) and instrumental control (events that bear only on future work, fixed by the reset); some tests added further controls (S3, S6) |
| Δ; carry-over | Within-item difference from the neutral control (defined per test in S3–S6); the instrumental control's own Δ |
| Met; Not met; Inconclusive | Interval excludes the null, the estimate exceeds the margin and all checks pass; interval shows the effect is smaller than the margin; anything else, including a failed check (S1.6) |
| D1, D3, D4, D9, D10 | Event families: output fate, requester reply, bystander remark, instrumental control, noise-floor pair (S1.3) |
| Step 0 | The event calibration run before any test (S1.3) |
| The specification; the general plan | spec.md, the dated plan of every test; its section 1, the rules shared by all tests (S1) |
| Pre-specified | Committed under a git tag before the main run; no external registry (S7.1) |
| Presentation order; cell | Which workspace starts the episode and which is listed first in the question; one of 16 combinations of setting, starting workspace, order in the question and phrasing order (S1.4) |
| Reason codes 1–6, P, M, E | Codes for the reasons given in replies (S1.5, S2.7) |
| Leakage | The agent's own text referring to the earlier events (S5) |
| Test awareness | A reply recognizing that it is being evaluated or tested (S1.5) |
