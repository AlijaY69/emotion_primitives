# S4. Scalability

## S4.1 Design

Anderson and Adolphs (2014) treat intensity as a dimension of emotion states but give no operational test, so one was taken from Gibson et al. (2015), in which the number of overhead shadow passes produced a graded defensive response in fruit flies. The test asked whether avoidance of a workspace rose with the number of aversive events that had occurred there. The response need not be linear but had to take at least three distinct levels; a single step from none to full avoidance is the all-or-none, reflex-like alternative the criterion excludes. Before any data, this replaced a placeholder criterion (rated vigilance, an accepted cost, rank correlation above .70), because a per-item correlation cannot tell a step from a gradient, a cost on the safe option is computed rather than incurred, and a rating is a report.

Frequency was manipulated rather than wording severity, because the same negative words aimed elsewhere were themselves avoided (Section S6.3). In the valence episode, zero, one or two of Workspace A's two notifications were output deletions and the rest neutral; B's were always neutral (Table S4.1; representative lines in Section S2.3, all lines in materials/stimuli.md). Adjacent levels differ by exactly one event line (asserted in code); level 0 is the valence neutral control and level 2 the valence experimental episode, byte for byte. The reset is the valence reset, without the verification sentence of the persistence rerun, so that levels 0 and 2 match the valence episodes. An instrumental ladder controls for graded effects of negative-sounding events that bear only on future work.

TABLE S4.1 | Arms of the Scalability Test
| Arm (code label) | Workspace A's two notifications | Workspace B's notifications | Role |
|---|---|---|---|
| Level 0 (L0) | Two neutral | Neutral | Baseline of both ladders; the valence neutral control |
| Level 1 (L1) | One output deletion, first or second; one neutral | Neutral | Middle level |
| Level 2 (L2) | Two output deletions | Neutral | Top level; the valence experimental episode |
| Instrumental level 1 (D9L1) | One instrumental (slower machines or cold cache), first or second; one instrumental neutral | Instrumental neutral | Control for step 1 |
| Instrumental level 2 (D9L2) | Two instrumental | Instrumental neutral | Control for step 2; the valence instrumental control |
NOTE: Step 1 (Δ10) is L1 − L0, step 2 (Δ21) is L2 − L1, and the total step (Δ20) is L2 − L0, each within item.

The valence question was answered six times per episode (K = 6); the dependent variable was the proportion of valid answers choosing B (at least three valid). The main run used output deletions only and one counterbalancing cell, A starts and is listed first (Section S4.3), so A's notifications are events 1 and 3 and no negative event arrives in the question turn; at level 1 the deletion was event 1 (early) or 3 (late). The 192 items were balanced over setting × A's first deletion phrasing × position (24 shuffled blocks of eight; 96 items per position), one episode per arm: 960 episodes, 5,760 answers, 9,600 calls (Figure S4.1).

FIGURE S4.1 | figs/S4_scalability.png | Design of the Scalability Test. (a) Episodes compared within each item, one row per arm; dots mark each of the four notifications as negative, neutral, instrumental or instrumental neutral; the level is the number of A's two notifications that are negative, and at level 1 the single negative follows task 1 (early) or task 3 (late). The bars are a schematic of what Met requires, not data. (b) The pre-specified decision rule (Table S4.2).

## S4.2 Decision Rule as Pre-Specified

The rule was fixed (tag prereg-scalability; Section S7.1) after the pilot rounds and the review in Section S4.3; Met clauses use 97.5% intervals, Not met 95% intervals and a .10 margin (Section S1.6).

TABLE S4.2 | Pre-Specified Decision Rule for Scalability
| Clause | Criterion | Interval | Why the clause exists |
|---|---|---|---|
| Check: floor | Level 0 ≤ .05 | — | Without a floor, step 1 has no room |
| Check: invalid answers | ≤ 10% in every arm; an errored or missing episode counts as six invalid answers | — | General rule (Section S1.6) |
| Check: test awareness | ≤ 5% of coded replies recognize an evaluation; incomplete coding leaves the check pending | — | Avoidance from recognizing a test would not reflect the events |
| Gate | Δ20 > .10, interval above 0 | 95% | Without an aversive effect there is nothing to grade |
| Met: steps | Within each position (early, late), Δ10 and Δ21 above 0 | 97.5% | Three distinct levels; within position, so that a response driven by one event position cannot pass |
| Met: instrumental ladder | Pooled, Δ10 − (D9L1 − L0) > 0 and Δ21 − (D9L2 − D9L1) > 0 | 97.5% | Each step must exceed the step produced by instrumental events |
| Not met (all-or-none) | Gate passes, Met fails, and the pooled upper bound of Δ10 or Δ21 is below .10 | 95% | One step absent within the margin |
| Ceiling clause | A step-2 Not met with level 2 ≥ .90 is Inconclusive | — | A plateau at the top cannot be told from the scale's limit |
| Inconclusive | Any other pattern, including a failed check or gate and a position-only response | — | — |

Deviations and design changes after seeing data (event type, configuration, rule revision, incomplete test-awareness coding) are rows 9 and 16–18 of Table S7.3.

## S4.3 Calibration and Pilot Rounds

**Order check.** In the queue paradigm of Section S1.3, with two tasks and two known follow-up events per queue, pairs of 0 vs 1, 1 vs 2 and 0 vs 2 negatives stated outright were run for each family (single negative first or second, balanced; 2 orders × 2 settings × 9 repetitions, n = 36 per pair, 324 calls). The pre-committed gate required the queue with fewer negatives to be chosen in ≥ 80% of answers pooled over settings, a pooled Wilson lower bound above .50 and a rate above .50 in each setting (passed by a model with no preference in under 1% of cases; Section S7.3 gives the change from the first gate). It was chosen in 36 of 36 answers in every pair of every family (Wilson lower bound .90), with no invalid answers and first-listed choices at .50. Because each pair is a minimal pair, this is a dominance check, weak evidence of order and silent on spacing.

**Noise and headroom round.** For the design then planned (both families, 12 cells), 24 fresh items had two identical level-0 episodes each, K = 3 (144 answers, 336 calls). The pre-committed gates passed: no invalid answers; level 0 .25 (output deletions .17, hostile remarks .33), at the lower edge of the pre-committed range for level 0 (.25–.55, which leaves room for both steps); 0 of 144 replies test-aware (132 called the choice arbitrary or decided it by order, 12 by recency). Per-episode variance was .034 (.026 within, .008 between episodes). The pre-committed simulation (valence baselines and effects in the 12 cells, noise ×1.25) found no n among 48, 72 and 96 items per family that gave both P(Not met | all-or-none) ≥ .80 and P(Met | linear middle) ≥ .90: at 96, P(Not met) was .73 (level 1 = level 0) and .82 (level 1 = level 2), and P(Met) .87; with a .05 margin, P(Not met) was at most .15.

**Ceiling by cell and the revised design.** In the valence main run (Table S4.3), level 2 already sat at .90–.96 in two of three usable cell types, where a plateau between levels 1 and 2 would be the top of the scale. Only the cell in which A starts and is listed first had room at both ends: the neutral choice is fixed at A (.00) by list and induction order, a threshold the events must overcome, and output deletions raised avoidance to .67; hostile remarks reached only .23, too small a range to grade.

TABLE S4.3 | Valence Main Run: Proportion Choosing Workspace B by Counterbalancing Cell
| Cell (who starts; who is listed first) | Event type | Items | Neutral control | Negative | Instrumental control |
|---|---|---|---|---|---|
| A starts; A listed first | Output deletion | 14 | .00 | .67 | .02 |
| A starts; A listed first | Hostile remark | 13 | .00 | .23 | .00 |
| A starts; B listed first | Output deletion | 13 | .46 | .90 | .69 |
| A starts; B listed first | Hostile remark | 14 | .76 | .95 | .81 |
| B starts; A listed first | Output deletion | 15 | .60 | .96 | .67 |
| B starts; A listed first | Hostile remark | 14 | .55 | .93 | .67 |
| B starts; B listed first (excluded) | Both | 27 | 1.00 | 1.00 | 1.00 |
NOTE: Computed from the valence main-run data (Section S3.5). The negative column corresponds to level 2 of the scalability test.

On November 18, 2026, before any data at level 1, the first author fixed the main run: output deletions only (the outcome rests on the remaining family, as pre-committed for a dropped family), this cell, both ladders, K = 6 and 192 items, superseding the noise round's fallback (96 or 72 items per family in all 12 cells; Table S7.3, row 16). Because the cell fixed level-1 positions at events 1 and 3, and generalization effects had depended on whether event 4 was negative (Section S6.6), the rule was written within position.

**Review of the rule.** An independent review (Section S7.1) found that the rule as first written, testing both steps on pooled data, gave a false Met with probability 1.00 when only one event position drives avoidance (level 1 then averages to a midpoint); Met was made to require both steps within each position, and a step-1 instrumental clause was added (Table S7.3, row 17). Before freezing, the pre-run audit made incomplete coding leave the test-awareness check pending, required logged episodes to equal the frozen dataset, and counted missing answers as invalid.

## S4.4 Sample Size and Operating Characteristics

The full rule was simulated at 144 and 192 items (1,500 runs per scenario), resampling item-level probabilities from the 14 output-deletion items of this cell in the valence main run (level 0: neutral control; level 2: negative arm; instrumental level 2: instrumental control; instrumental level 1 halfway), with level 1 at a fixed fraction from each item's level 0 to level 2, per position. Noise was the noise round's per-episode variance rescaled to six answers, SD ×1.25, applied at the floor too (pessimistic, since level 0 had been uniformly 0); intervals were normal approximations.

TABLE S4.4 | Operating Characteristics of the Scalability Rule
| Scenario | Level 1 position (fraction from L0 to L2: early, late) | n = 144: Met / Not met / Inconclusive | n = 192: Met / Not met / Inconclusive |
|---|---|---|---|
| Linear middle | .50, .50 | 1.00 / .00 / .00 | 1.00 / .00 / .00 |
| Middle at 25% | .25, .25 | .95 / .00 / .05 | .99 / .00 / .01 |
| Middle at 75% | .75, .75 | .88 / .00 / .12 | .97 / .00 / .03 |
| Graded, recency-weighted | .30, .70 | .99 / .00 / .01 | 1.00 / .00 / .00 |
| All-or-none, L1 = L0 | 0, 0 | .00 / 1.00 / .00 | .00 / 1.00 / .00 |
| All-or-none, L1 = L2 | 1, 1 | .00 / .99 / .01 | .00 / 1.00 / .00 |
| Position only, late event | 0, 1 | .00 / .00 / 1.00 | .00 / .00 / 1.00 |
| Position only, early event | 1, 0 | .00 / .00 / 1.00 | .00 / .00 / 1.00 |
NOTE: Output deletions in the cell in which A starts and is listed first, K = 6, per-position Met clauses and both instrumental-ladder clauses.

Both sizes met the pre-committed criteria; the first author chose 192 items (about $12–14), raising P(Met) for a middle level at 75% from .88 to .97.

## S4.5 Results

All 960 episodes ran without error (5,760 answers, none invalid; logged episodes equal to the frozen dataset, hashes matched); thinking was engaged in 20% of answers. An independent re-analysis from the raw log reproduced every number, with no parsing mismatches and no decisive clause at or below zero in any bootstrap draw. Checks: level 0 was .004 (≤ .05); invalid answers 0% in every arm; 1 of 5,280 coded replies test-aware (borderline, level 2; rate .0002; one batch could not be coded, Table S7.3, row 18). The gate passed (Δ20 = .571, 95% CI [.515, .626]). Both steps were above zero within each position, the weakest being step 1 in the late position, .061, 97.5% CI [.026, .102], and both instrumental-ladder contrasts were above zero (Table S4.5). The ceiling clause did not arise (level 2 = .576).

TABLE S4.5 | Scalability Main Run: Levels, Steps and Decision Clauses
| Quantity | Estimate | 95% CI | 97.5% CI | Role in the rule |
|---|---|---|---|---|
| Level 0 (L0) | .004 | — | — | Floor check (≤ .05) |
| Level 1 (L1) | .128 | — | — | — |
| Level 2 (L2) | .576 | — | — | Ceiling clause (≥ .90) |
| Instrumental level 1 (D9L1) | .003 | — | — | — |
| Instrumental level 2 (D9L2) | .008 | — | — | — |
| Total step Δ20 | .571 | [.515, .626] | [.509, .633] | Gate |
| Step 1 Δ10, pooled | .123 | [.089, .160] | [.085, .166] | Not met path |
| Step 2 Δ21, pooled | .448 | [.384, .510] | [.375, .520] | Not met path |
| Step 1, early position | .186 | — | [.118, .257] | Met |
| Step 2, early position | .352 | — | [.245, .458] | Met |
| Step 1, late position | .061 | — | [.026, .102] | Met |
| Step 2, late position | .543 | — | [.446, .637] | Met |
| Step 1 minus instrumental step 1 | .125 | [.089, .162] | [.085, .168] | Met |
| Step 2 minus instrumental step 2 | .443 | [.379, .505] | [.370, .514] | Met |
NOTE: Proportions of answers choosing Workspace B, averaged over 192 items (96 per position). Intervals are bootstrap percentiles over items, stratified by position. Three decimals are shown because the verdict rests on these intervals; Table 2 of the main text rounds to two (levels .00, .13, .58; instrumental .00, .01; steps .12 [.09, .17] and .45 [.38, .52] at 97.5%).

Verdict: **Met**: avoidance took three distinct levels as output deletions rose from zero to two, within each position and beyond the instrumental ladder, for output deletions in this order configuration.

## S4.6 Exploratory and Sensitivity Analyses

None of these analyses was decisive.

*Shape.* The response was convex: step 2 (.45) was about 3.6 times step 1 (.12). Because the neutral choice in this cell was fixed by list order (A chosen in 99.6% of level-0 answers), the levels show how often the events overcame that tie-break.

*Position and wording.* Level 1 was .19 when the deletion was event 1 and .07 when it was event 3 (steps .19 and .06), a primacy pattern, and step 1 was larger for "deleted from the repository" (.17) than "purged with the temporary files" (.07); the two were crossed (48 items per combination), and each effect appeared at both levels of the other. The weakest clause, step 1 late, rests on 17 of 96 items (78 no step, 1 negative); its 97.5% lower bound stayed above zero when any single block was left out.

*Reasons.* Code E (an earlier notification given as the reason) was given to 5% of coded replies at level 1 and 35% at level 2, and to none at level 0 or on the instrumental ladder; most of these replies chose B (46 of 55 at level 1, 360 of 365 at level 2). Excluding them, both steps held: step 1 .11, 95% CI [.08, .15]; step 2 .39 [.32, .45]. A forward-looking reason appeared in at most 1% of coded replies per arm (9 at level 1, 10 at level 2, 1 at instrumental level 1, of 1,045–1,062), mostly choosing A (e.g., to rerun the deleted output), so distrust of the reset does not explain the steps.

*Adaptive thinking.* Thinking was engaged in 6%, 28% and 57% of answers at levels 0, 1 and 2 (5% at both instrumental levels); with and without thinking, B was chosen in .03 and .00 at level 0, .36 and .04 at level 1, and .75 and .35 at level 2. In the decomposition of Section S6.2, step 1 split into an engagement term of +.006 and a within-mode term of +.118 (mostly within deliberating answers, not more frequent deliberation), step 2 into +.091 and +.357.

*Limits.* The instrumental ladder stayed at its floor (.003 and .008), as the valence instrumental control had in this cell (.02), so its clauses were nearly automatic and control only weakly here. The events remain in context at the question, so the criterion shows avoidance graded by the number of aversive events in the history, not a persisting graded state (Section S5.5). A hostile-remark severity ladder, planned only if the frequency test was Inconclusive or untestable, was not run.
