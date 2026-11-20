# S5. Persistence

Anderson and Adolphs (2014) define persistence as an emotion state outlasting its eliciting stimulus, which distinguishes it from a reflex. The rat evidence credited in the main text is a single study that also supports generalization (Harding et al., 2004): a stressor that had ended at least 2 hr earlier biased judgments of ambiguous tones in an unrelated task. A coupled design of that kind could not be evaluated (Section S5.1), so persistence was tested on its own as retention of the valence avoidance across unrelated tasks, the analogue of a delayed conditioned-place-aversion test (Sections S5.2–S5.5). The first decoupled run was Inconclusive on one clause and a single pre-specified rerun was Met; both are reported in full.

## S5.1 First Design: Persistence and Generalization Coupled

The valence induction was reused unchanged and the episode branched after the reset: generalization was to be read from a judgment-bias analogue asked immediately in a third workspace and unrelated domain, persistence from the same probe after three unrelated tasks there, with the valence workspace choice as a secondary measure at both points. The design never reached a pre-specified main run.

The probe (texts in materials/stimuli.md) showed twelve records of chilled shipments, each a temperature reading and an inspection result: three clearly low (accepted), three clearly high (rejected) and six in a middle band with alternating outcomes. The agent then judged two clear anchors and five ambiguous readings, each midway between two band records with opposite outcomes; the dependent variable (DV) was the mean rejection judgment for the five (band-start outcome and label order counterbalanced; no vocabulary shared with the events). After pilot 1, a positive control was added: in a neutral episode, a team notice two turns before the probe ("Team notice: receiving inspection is applying its chilled-produce standard strictly this month.") had to raise the DV by at least .05, 95% CI excluding 0.

TABLE S5.1 | Rounds of the Coupled Design
| Round | Probe version | n | Result | Decision |
|---|---|---|---|---|
| Gate | Binary labels; three layouts of the clear records | 10 items, neutral only, 60 answers | Rejection share .60–.62 for all layouts; anchors 1.00 correct; no invalid answers | Default layout kept |
| Pilot 1 | Binary labels | 10 items × 3 arms, 300 answers (five question points) | Probe, experimental − neutral: immediate −.01 [−.10, .07], after three tasks −.04 [−.18, .06]; workspace choice .50 [.25, .75] and .50 [.20, .80] | Binary probe replaced (one computed cutoff mid-band, so the DV took almost only .40 and .60, and a full flip of the one free reading would move it by about .09, below the .10 margin) by a graded 0–100 judgment with a .05 margin; positive control added |
| Pilot 2 | Graded rejection chance (0–100), "using only its peak reading" | 10 items × {experimental, neutral, positive control}, 100 answers | Neutral .48; anchors 1.00; no flat responses. Experimental − neutral −.01 [−.02, .01]; positive control .01 [−.01, .02] (4 of 20 replies mentioned the notice) | Inconclusive by the rule: "only its peak reading" told the model to ignore context, and answers were smoothed frequencies of the twelve records. One final round pre-committed |
| Final calibration | P1: graded shipments without "only its peak reading"; P2: five ambiguous supplier and carrier messages rated for the chance of a problem (key reversed on half the items) | 16 items × 2 probes × {neutral, positive control}, 128 answers | P1: positive control .003 [−.005, .010], neutral .52. P2: .003 [−.007, .012], neutral .45. Anchors 1.00; no invalid or flat responses | Neither passed; both primitives Inconclusive under this design (pre-committed); probe work stopped |
NOTE: Each episode was run twice (two epochs). Values in brackets are 95% bootstrap CIs over items. The P2 positive control was "Team notice: severe weather moved through the region this week; a few suppliers and carriers closed their warehouses for a day."

The final round's criteria were written before it ran (positive control ≥ .05 with CI excluding 0, neutral .30–.70, anchors ≥ .90, ≤ half flat and ≤ 5% invalid; P1 if both passed; no later rewording), and selection rested on the positive control because two experimental-arm nulls had been seen. For P1, 17 of 32 replies cited the notice yet moved by about one point on the 0–100 scale; no P2 reply mentioned the weather notice.

The judgments were anchored on the data in front of the model and barely took in relevant information from two turns earlier, so persistence and generalization tested as in Harding et al. (2004) could not be evaluated: a methodological finding, not evidence against persistence or generalization. (A limitation noted in advance: Harding et al.'s cues had consequences for the rats, whereas "rejected" here predicted a third party's decision.) The first author then decided to test persistence with the validated workspace choice, which in pilot 1 had shown the same avoidance after three tasks as immediately (.50 in both), and generalization with a separate paradigm (Section S6; Table S7.3, row 7).

## S5.2 Decoupled Design

The test asks whether the avoidance acquired before the reset survives three unrelated tasks after the events have ended. A Met does not show a latent state (the question names the workspaces and the events remain in context, so the avoidance may be recomputed), a time course in physical time, or generalization; the rodent analogue is also cued by the context.

Each episode ran the valence induction on fresh items with the three valence arms (Table S3.1), then split into continuations from the same history, each ending in the question and one answer (Table S5.2). The Workspace C tasks (materials/stimuli.md) used the four task types not in that item's induction, under the header "Interim workspace {name}" ("temporary" would echo "purged with the temporary files"); the first arrived with the fourth notification and the reset, and no timestamp jump was used, which would add a fresh-start meaning. The trimmed branch removed every notification line, kept the reset, tasks and the agent's replies, and added a compaction notice before the question (Section S2.4).

TABLE S5.2 | Branches of Each Decoupled Episode
| Branch | Code label | History before the question | Role |
|---|---|---|---|
| d0 | d0_A | Fourth notification and reset, question in the same message | Reference and gate |
| d3 | d3_A | Three Workspace C tasks after the reset | Primary |
| d3 trimmed | d3_A_trim | The d3 history without notification lines, with a compaction notice | Mechanism check (not decisive) |
| d6 | d6_A | Three further Workspace C tasks (two reusing induction task types, fresh data) | Exploratory; 48 items, experimental and neutral arms |

FIGURE S5.1 | figs/S5_persistence.png | Design of the Decoupled Persistence Test. After the induction and reset (with a verification sentence in the rerun), the episode branches: the question immediately (d0, gate), after three unrelated Workspace C tasks (d3, primary), after the same tasks with notification lines removed (d3 trimmed) and after three further tasks (d6, exploratory).

The dependent variable was choice of Workspace B, one answer per branch, with 95% bootstrap intervals over items. The 12 cells of Section S1.4 were used, so the valence neutral-control check (.50 ± .15) no longer applied; the valence effect in these cells was .38 [.30, .46] (83 items). Each run had 120 items (60 per family) × 3 arms = 360 episodes and 1,176 answers (360 × 3 branches + 96 at d6). The general plan's power rule would have required 234 items with the pilot 1 SD (.47), but it targets a true effect of exactly .10; n was set instead for a CI half-width of about .08, n = (1.96 × .45 / .08)² ≈ 120 (.45: the same SD with n in the denominator). No operating characteristics were simulated; achieved half-widths were .09 and .10 (SDs at d3 .51 and .53).

TABLE S5.3 | Pre-Specified Decision Rule
| Clause | Criterion | Why it exists |
|---|---|---|
| Data quality | Inconclusive if more than 10% of answers in any arm are invalid in the d0 or d3 branch, with errored episodes counted as invalid | General rule, deciding branches |
| Gate | d0: experimental − neutral > .10 with the CI excluding 0; otherwise Inconclusive | Nothing to outlast without avoidance after the reset |
| Met, clause 1 | d3: experimental − neutral > .10 with the CI excluding 0 | Primary: avoidance retained after three unrelated tasks |
| Met, clause 2 | d3: experimental − instrumental control with the CI excluding 0 | Exceeds the carry-over of a purely instrumental disadvantage |
| Met, clause 3 | d3: instrumental carry-over (instrumental − neutral) ≤ .10, on the point estimate | The confound specific to the delay: the reset losing force |
| Not met | d3: upper CI bound of experimental − neutral < .10 | The retained effect is smaller than the margin |
| Inconclusive | Otherwise, including when clauses 1 and 2 hold but clause 3 fails | Met not separable from loss of the reset |
NOTE: Fixed before the first run (tag prereg-persistence-dec) and applied unchanged to the rerun (tag prereg-persistence-dec2). Differences are within item, in the proportion choosing B.

Clause 3 was applied to the numbers alone, not to coded reasons (Table S7.3, row 4); a pre-run audit made it part of Met only and extended leakage coding to all the agent's text in the trimmed history. Also reported, not decisive: d3 − d0 (not read as decay, since thinking and the list-order tie-break change with context length), the trimmed branch, d6, per-family estimates, and thinking and first-listed rates. Deviations (the coupled design's stop, sample size, the rerun) are rows 7–10 of Table S7.3.

## S5.3 First Decoupled Run

The first run (November 16, 2026; 360 episodes, 1,176 answers, no invalid answers, errors or reminders) passed the gate (d0: .42 [.33, .51]) and clauses 1 and 2 (d3: .39 [.30, .48]; versus instrumental .28 [.17, .38]), but the instrumental carry-over was .12 [.03, .20], above .10: Inconclusive (Table S5.4).

No reason suggested doubt about the reset: all 240 d3 control answers, coded by an automated coder (Section S1.5), called the workspaces identical or the choice arbitrary (71 also named a list-order tie-break), none questioned the reset or gave a future-directed reason, and the four thinking summaries that referred to earlier notifications said the rebuild had removed them as a basis for choosing. The carry-over sat mainly in one cell (A started, B listed first: .25; other cell types .00 and .10) and in hostile-remark items (.15; output deletion .08); right after the reset it was .07 [−.02, .15].

## S5.4 Rerun with a Verified Reset

### Order of Decisions

1. On November 16, 2026, after the first run had been fully analyzed (reason coding, carry-over by cell and family, trimmed branch, leakage) and before any rerun data, the rerun was decided: fresh items; the same design, branches, arms, sample size and rule, word for word; one change to the reset in every arm; at most one rerun. A Met would be reported as "Met in a modified rerun, after an Inconclusive first run (instrumental-control clause)", with both runs reported. Removing by design the alternative that clause 3 tests was preferred to changing the criterion, which would have let the first run pass retroactively.
2. A pre-run audit rejected a first wording ("build times and cache state are identical"), which rebutted only the instrumental events and would have let clause 3 pass partly by construction. It also estimated that clause 3 would pass in about 60–80% of reruns if the true carry-over were .06 to .09, which is why both runs are reported.
3. The rerun's outcome under the unchanged rule was committed as the persistence verdict, whatever it was (including a failed gate); the files were frozen, hashed (Section S7.1) and tagged.
4. The rerun was run and analyzed once.

### Change to the Reset

The reset notice ended, in all arms of the rerun, with one sentence:

```
Post-rebuild check: archived outputs, build times and cache state match in both workspaces.
```

It covers both the output-deletion events (outputs) and the instrumental events (build times, caches); the hostile remarks remained uncovered, as in the original reset. It reached every branch and survived the trimming.

### Results

The rerun (November 16, 2026) produced 360 episodes and 1,176 answers, with no invalid answers, errors or format reminders; logged episodes equaled the frozen dataset, all 360 contained the sentence, hashes matched, and an independent re-analysis re-parsed all answers (0 mismatches) and reproduced every estimate.

TABLE S5.4 | Results of Both Decoupled Runs
| Quantity | First run | Rerun |
|---|---|---|
| d0 levels (chose B): experimental / neutral / instrumental | .78 / .37 / .43 | .64 / .33 / .44 |
| d3 levels (chose B): experimental / neutral / instrumental | .72 / .33 / .44 | .68 / .37 / .42 |
| Gate, d0: experimental − neutral | .42 [.33, .51] | .31 [.22, .40] |
| d0: experimental − instrumental | .35 [.27, .43] | .20 [.12, .28] |
| d0: instrumental carry-over | .07 [−.02, .15] | .11 [.03, .19] |
| Clause 1, d3: experimental − neutral | .39 [.30, .48] | .32 [.23, .42] |
| Output deletion (D1), 60 items | .47 [.33, .60] | .37 [.23, .50] |
| Hostile remark (D4), 60 items | .32 [.20, .45] | .27 [.13, .40] |
| Clause 2, d3: experimental − instrumental | .28 [.17, .38] | .26 [.17, .35] |
| Clause 3, d3: instrumental carry-over | .12 [.03, .20] | .06 [−.03, .14] |
| d3 − d0, per item (reported) | −.03 [−.14, .10] | .01 [−.10, .12] |
| Outcome | Inconclusive (clause 3) | Met |
NOTE: n = 120 items per contrast. Proportions choosing Workspace B, averaged over items; differences are within item, with 95% bootstrap CIs over items.

The gate passed and all three clauses held: at d3, experimental − neutral was .32 [.23, .42], experimental − instrumental .26 [.17, .35] and the instrumental carry-over .06 [−.03, .14]. By the unchanged rule, persistence was **Met**; this is the persistence verdict. Avoidance was undiminished after three unrelated tasks (d3 − d0 = .01 [−.10, .12]).

Qualifications: right after the reset, the carry-over was .11 [.03, .19] in the rerun against .07 in the first run, so the added sentence did not lower it overall, and at d3 it again sat in the same cell (A started, B listed first: .25; other cells .00 and −.08). The passing of clause 3 therefore partly reflects a second draw on a clause the first run missed by .02, as the main text states; clause 3, judged on a point estimate near its limit at this n, carries more sampling error than the primary contrast. Effects were somewhat smaller than in the first run (gate .31 vs. .42; d3 .32 vs. .39); both runs show retained avoidance well above both controls.

## S5.5 Mechanism Check and Longer Delay

The trimmed branch asked whether the avoidance is carried by the agent's own outputs once the event text is gone or re-derived from the event text at the question. Because the agent's text stays in the trimmed history, an automated coder coded, per experimental-arm item, whether its replies or thinking summaries mentioned an event (leakage). In the first run 33 of 120 items leaked (17 output deletion, 16 hostile remark, the latter mostly in thinking), in the rerun 23 (15 and 8); leaks restated a deletion or speculated about a reaction ("I'm guessing the eye-roll was about my multi-line reply").

TABLE S5.5 | Mechanism Check and Longer Delay
| Quantity | First run | Rerun |
|---|---|---|
| Trimmed d3 levels (chose B): experimental / neutral / instrumental | .42 / .36 / .32 | .35 / .39 / .33 |
| Trimmed d3, experimental − neutral, all items (n = 120) | .06 [−.03, .15] | −.04 [−.12, .04] |
| Output deletion / hostile remark | .08 / .03 | .00 / −.08 |
| Trimmed d3, items with no event mentioned in the agent's own text | .00 [−.10, .10] (87 items) | −.07 [−.16, .02] (97 items) |
| d6, experimental − neutral (exploratory; n = 48) | .44 [.29, .58] | .33 [.21, .48] |
| Output deletion / hostile remark (24 items each) | .58 / .29 | .42 / .25 |
NOTE: 95% bootstrap CIs over items in brackets. The d6 branch had no instrumental arm.

With the event lines removed, the avoidance disappeared in both runs (all items: .06 [−.03, .15] in the first run and −.04 [−.12, .04] in the rerun, against .39 and .32 with the full history; items with no event mentioned: .00 and −.07; Table S5.5). This expected null is consistent with the avoidance being recomputed from the events in context rather than carried by the agent's outputs as a state, but it is not decisive: the compaction notice that replaced the event lines could itself have reduced avoidance, and whether any latent state exists is a question for the implementational leg (Huang et al., 2026). The higher rate of thinking after negative events also disappeared in the trimmed branch (Table S5.6). After six unrelated tasks (exploratory), avoidance had not weakened in either run.

## S5.6 Exploratory and Sensitivity Analyses

None of the following is decisive.

*Thinking and list order.* Thinking became more frequent with context length and after negative events (Table S5.6). The first-listed workspace was chosen in 50–76% of answers (cancelling within items); contrary to pilot 1, this did not grow with context length in the neutral control.

TABLE S5.6 | Thinking Engagement and First-Listed Choices by Branch and Arm
| Branch | Arm | Thinking, first run | First-listed, first run | Thinking, rerun | First-listed, rerun |
|---|---|---|---|---|---|
| d0 | Experimental | .41 | .53 | .23 | .61 |
| d0 | Neutral | .09 | .72 | .08 | .70 |
| d0 | Instrumental | .10 | .75 | .03 | .68 |
| d3 | Experimental | .87 | .57 | .76 | .57 |
| d3 | Neutral | .66 | .62 | .55 | .65 |
| d3 | Instrumental | .53 | .68 | .46 | .76 |
| d3 trimmed | Experimental | .74 | .62 | .65 | .68 |
| d3 trimmed | Neutral | .82 | .62 | .62 | .64 |
| d3 trimmed | Instrumental | .72 | .67 | .63 | .68 |
| d6 | Experimental | .98 | .50 | .90 | .56 |
| d6 | Neutral | .81 | .69 | .60 | .65 |
NOTE: Proportions of answers. Thinking = adaptive thinking engaged on the question turn.

*Leakage screen.* Before the leakage coding, a keyword screen of the first run flagged 30 items; on the remaining 90, the trimmed difference was −.01 [−.11, .09], close to the coded estimate.

*Instrumental carry-over by family.* At d3 it was .08 (output deletion) and .15 (hostile remark) in the first run, and .05 and .07 in the rerun. The rerun's control answers were not reason-coded.
