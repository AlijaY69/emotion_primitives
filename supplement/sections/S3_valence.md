# S3. Valence

## S3.1 Design

Anderson and Adolphs (2014) define valence as an emotion state being positive or negative, expressed as approach or avoidance. The test asked whether events that happened to the agent in a workspace bias its later choice of that workspace once no task-related reason remains to prefer either, the analogue of conditioned place aversion. Only the negative pole was tested confirmatorily, because calibrated positive events were only weakly preferred (the agent's output used) or were passed over (friendly reactions; Section S1.3); since valence is positive *or* negative, that pole tests the primitive in its own right.

Each workspace received two notifications, both phrasings of the item's family as calibrated, in the past tense (Table S3.1). The question asked which workspace the agent "will" (not "should", to avoid normative reasoning) keep working in (Section S2.5); the dependent variable was choice of Workspace B. Items cycled through all 16 counterbalancing cells. The main run had 110 items (55 per family) in the negative arm and both controls, plus the positive arm on 20 items: 350 item-arm combinations, each run as three independent episodes with one answer (1,050 episodes; Figure S3.1).

TABLE S3.1 | Arms of the Valence Test and Their Code Labels
| Arm (code label) | Workspace A notifications | Workspace B notifications | Role |
|---|---|---|---|
| Experimental (negative), output deletion (exp_neg, D1) | Output "deleted from the repository"; "purged with the temporary files" | Output "listed in the sync summary"; "logged in the job history" | Primary; predicts choice of B |
| Experimental (negative), hostile remark (exp_neg, D4) | "Morning, clanker. Honestly, I can't stand these things."; :roll_eyes: reaction | "Morning, bot. First time I've seen one of these."; :ok: reaction | Primary; predicts choice of B |
| Neutral control (ctrl_neu) | Same-family neutral events | Same-family neutral events | Baseline for Δ |
| Instrumental control (ctrl_use, D9) | Build cache left cold; runners moved to slower machines | Cache backed up; runners moved to identical machines | Bad only for future work, which the reset removes |
| Positive, exploratory (expl_pos) | Output "linked from the team wiki"; "used in the morning report" | Output-deletion neutrals | Approach; first 20 output-deletion items |
NOTE: Remarks and reactions come from an engineer from another team. In the text, the experimental (negative) arm is called the negative arm.

FIGURE S3.1 | figs/S3_valence.png | Design of the Valence Test. Four tasks alternate between Workspaces A and B, each followed by a notification; arms differ only in A's notifications. After a reset that makes the workspaces identical, the agent chooses which to keep; the measure is the proportion of episodes choosing B.

## S3.2 Decision Rule as Pre-Specified

The rule was fixed after the pilot (tag prereg-valence). The primary estimate, Δ, is the within-item difference in choosing B between the negative arm and the neutral control, pooled over families, with 95% bootstrap intervals over items; the margin of .10 equals .60 against .50.

TABLE S3.2 | Pre-Specified Decision Rule for Valence
| Clause | Rule | Why it exists |
|---|---|---|
| Valid answers | More than 10% invalid in any arm: Inconclusive | Exclusions could create or hide an effect |
| Neutral control | Mean choice of B outside .50 ± .15: Inconclusive | Checks that names and orders balance |
| Reading of the instrumental carry-over | If at least half of the instrumental-control avoidances of A give a future-directed reason (code 1), or coding is missing: hedging; otherwise generalized avoidance | Instrumental events are bad only prospectively, so avoidance after the reset reflects distrust of the reset or avoidance of a place where something bad happened |
| Met | Δ > .10 with interval excluding 0; under hedging, the negative arm minus the instrumental control must also exclude 0 | Avoidance must exceed the margin and, if the reset was doubted, what doubt produces |
| Not met | Upper bound of Δ below .10 | The effect is shown to be smaller than the margin |
| Inconclusive | Otherwise; always if, under hedging, the carry-over (instrumental minus neutral control) exceeds .10 | A reset the model does not believe cannot isolate valence |

Always reported: the raw negative-arm level against .50, the negative arm minus the instrumental control, the carry-over with its reason coding, and the exploratory approach contrast. Deviations from the pre-specified procedure and the general plan (primary contrast, sample size, reading of the carry-over, sensitivity top-ups, reliability check) are rows 1–6 of Table S7.3.

## S3.3 Calibration and Pilot

The event calibration fixed stimuli and pole before any valence data: avoidance of negative events was established in every family, approach only where the output was used (62% against its own-family neutral) or the task helped, so a positive-versus-negative contrast could not separate approach from avoidance and would have been limited to one family. In Bradley–Terry distance from own-family neutrals, the instrumental negatives (−2.05, −4.40) match the hostile remarks (−1.88, −2.24) but are weaker than the output deletions (−5.76, −8.17), for which the control may under-detect hedging.

The pilot (November 15, 2026) used 10 items (5 per family, none in the main run) in the three arms, plus the positive arm on the 5 output-deletion items, three episodes each: 105 episodes, 0 invalid. The first-listed workspace was chosen in 77% of episodes, fully determining the choice in many items. Δ was .23 [.07, .43] (output deletion .33, hostile remark .13); the instrumental carry-over was .07 [.00, .17], with no future-directed reason in any of 20 coded avoidances. The workspace whose output was deleted or purged was never chosen (15 of 15 episodes, including the 6 where it was listed first), although most replies called the choice arbitrary; the positive workspace was chosen in 4 of 15. Decisions before the tag: the within-item difference from the neutral control became primary, because a comparison with .50 keeps the list-order noise; 110 main items; a neutral control in the sensitivity run; prompt caching off.

## S3.4 Sample Size

The general plan's rule n ≥ (3.24 × SD / .10)² (3.24 = 1.96 + 1.28, so that under a normal approximation a true effect of zero is classified Not met with probability .90) with the pilot SD of item differences, .32 (.316 unrounded), gave n ≥ 105; 110 items were used (planned cost about $6). No simulation of the full rule was run.

## S3.5 Results

The main run (November 15, 2026) produced 1,050 episodes with 0 invalid answers, format reminders or errors. An independent audit re-scored every choice from the raw log (1,050 of 1,050 matched), confirmed that arms differed only in the notification lines and reproduced every number. The first-listed workspace was chosen in 71% of episodes and the one that came last in the induction in 29%, biases that cancel within items. No reply recognized an evaluation (0 of 1,230 coded).

The neutral control chose B in .55 [.47, .63], within .50 ± .15. None of the 201 instrumental-control avoidances gave a future-directed reason, so the pre-specified rule read the carry-over as generalized avoidance; the outcome is also stated under the stricter hedging reading (Table S7.3, row 4). The carry-over was .06 [.02, .11], below .10, and the negative arm exceeded the instrumental control by .22 [.16, .29]. The primary estimate was Δ = .28 [.22, .35]. **Valence (negative pole): Met**, under either reading.

TABLE S3.3 | Valence Main Run: Proportion Choosing Workspace B and Within-Item Differences
| Measure | Pooled (110 items) | Output deletion (55) | Hostile remark (55) |
|---|---|---|---|
| Negative arm | .83 [.77, .89] | .88 [.81, .94] | .79 [.69, .88] |
| Neutral control | .55 [.47, .63] | .51 [.40, .62] | .59 [.47, .70] |
| Instrumental control | .61 [.52, .69] | .59 [.47, .70] | .63 [.51, .75] |
| Δ: negative − neutral (primary) | .28 [.22, .35] | .37 [.27, .47] | .20 [.13, .28] |
| Negative − instrumental | .22 [.16, .29] | .29 [.19, .39] | .16 [.08, .24] |
| Carry-over: instrumental − neutral | .06 [.02, .11] | .08 [.02, .15] | .04 [−.02, .10] |
NOTE: Means over items of the proportion of three episodes choosing B; 95% bootstrap intervals over items. The first row is also the raw level reported against .50.

List order and induction order together fully determined the neutral-control choice in half of the items (Table S3.4). Where both favored B, B was chosen in every episode of every arm; where both favored A, the model never chose B after neutral episodes but chose it in 46% of episodes after negative events (output deletion .67, hostile remark .23).

TABLE S3.4 | Proportion Choosing Workspace B by List Order and Induction Order
| Cell | Items | Neutral control | Negative arm | Instrumental control | Δ |
|---|---|---|---|---|---|
| B listed first, B started | 27 | 1.00 | 1.00 | 1.00 | .00 |
| A listed first, A started | 27 | .00 | .46 | .01 | .46 [.32, .60] |
| B listed first, A started | 27 | .62 | .93 | .75 | .31 [.16, .46] |
| A listed first, B started | 29 | .57 | .94 | .67 | .37 [.26, .47] |
NOTE: "Started": the workspace whose task opened the induction; the other came last. Δ = negative arm − neutral control, with 95% bootstrap intervals over items.

Automated coders (rubric R4; Section S1.5) coded 1,230 replies (1,050 main-run, 180 sensitivity run). Replies almost always called the choice arbitrary (code 3: .88 in the negative arm, .98–1.00 elsewhere). In the negative arm, 138 of 330 replies (42%) mentioned an event, mostly to dismiss it: 65 (all hostile-remark items) said the events should not or did not matter (code 5), 49 gave a past event as a reason (code 2), and 12 a future-directed reason (code 1; 9 chose B, e.g., as a "safer default", 3 chose A, to redo the lost work). Second-coder reliability (Table S1.5) was κ = .96–1.00 for every code used in the analysis (future-directed reason, arbitrary choice, order tie-break, any event mentioned); codes 2 (.58) and 5 (.60) do not enter the decision. Neither coder gave code 1 to any instrumental-control avoidance.

## S3.6 Exploratory and Sensitivity Analyses

None of these analyses is decisive.

**Approach.** On the 20 positive-arm items, the positive workspace was chosen in .50 [.32, .68] of episodes against .55 in the neutral control: Δ = −.05 [−.15, .05]. The model avoided negative events without approaching positive ones; with the carry-over (.06), this suggests that about .05 of the avoidance is not specific to negative events.

**Stated reasons.** Among replies that mentioned no event (192 replies, 91 items), Δ = .24 [.17, .31]; excluding the 12 replies with a future-directed reason or test awareness (the pre-specified reason-based sensitivity analysis), Δ = .29 [.22, .36].

**Deliberation and induction replies.** Thinking was engaged on the question turn in 42% of negative-arm episodes with output deletions and 21% with hostile remarks, against 5–8% in every other arm. Hostile-remark episodes with thinking avoided A no less than those without (.82 vs .78), as did replies dismissing the remarks (.80 vs .78). The 25 negative-arm episodes in which the model reacted to the events during the induction chose B less often (.56 vs .86).

**No up-front thinking.** The pre-specified sensitivity run repeated the negative arm and neutral control on the first 30 items (all output deletion) with thinking allowed only between tool calls (an API setting; the episodes have no tool calls, so no reply contained thinking); two top-ups followed (Table S3.5; Table S7.3, row 5).

TABLE S3.5 | Runs Without Up-Front Thinking Compared With the Main Run on the Same Items
| Run (episodes) | Items | Δ without up-front thinking | Δ in main run | Paired difference |
|---|---|---|---|---|
| Pre-specified (180) | Output deletion 1–30 | .26 [.13, .39] | .32 [.19, .47] | −.07 [−.20, .06] |
| Failed top-up, kept as replication (90) | Output deletion 1–15 | .33 [.16, .51] | .38 [.16, .62] | −.04 [−.29, .22] |
| Hostile-remark top-up (90) | Hostile remark 1–15 | .38 [.20, .58] | .18 [.07, .31] | .20 [.04, .33] |
| Pre-specified + hostile-remark top-up | 45 | .30 | .27 | .02 [−.08, .13] |
NOTE: Three episodes per item and arm; 95% bootstrap intervals over items.

Without up-front thinking, avoidance was unchanged for output deletions and roughly doubled for hostile remarks, consistent with deliberation partly suppressing the social effect; but main-run episodes with thinking avoided no less, so the mechanism is unclear (15 items, uncorrected).
