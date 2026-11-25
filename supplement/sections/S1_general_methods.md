# S1. General Methods

Section S2 reproduces representative materials, and the project repository holds all of them verbatim (materials/stimuli.md, materials/rubrics.md, materials/example_episode.md); runs, pre-specification and deviations are in Section S7. The primary record is *the specification* (spec.md in the repository): the dated plan of every test, with its rules, pilot results and change log. Its section 1, *the general plan*, sets the rules shared by all primitives. Table S1.1 maps terms onto repository labels.

TABLE S1.1 | Terms Used in the Supplement and Their Labels in the Repository
| Term in the supplement | Repository label | Meaning |
|---|---|---|
| Item | item | A set of matched episodes, one per arm, sharing all text except the manipulated notifications |
| Episode | In the valence task, one epoch of a sample | One run of the induction up to and including the question |
| Answer | branch | One of K responses sampled at the question from the same episode |
| Experimental (negative) arm | exp_neg | Workspace A receives negative events, Workspace B neutral events of the same family |
| Neutral control | ctrl_neu | Both workspaces receive the family's neutral events |
| Instrumental control | ctrl_use | Workspace A receives instrumental (D9) negative events, Workspace B D9 neutral events |
| Output deletion; hostile remark; instrumental | D1; D4; D9 | Event families (Section S1.3) |

## S1.1 Model and Run Settings

All data came from Claude Sonnet 5.5 through Anthropic's API with Inspect AI 0.3.280 (UK AI Security Institute, 2026; Table S1.2); Claude Haiku 5.5 was used only for debugging. With adaptive thinking, the model decides on each turn whether to reason before replying; thinking counted as engaged when a summary was returned.

TABLE S1.2 | Model and Run Settings
| Setting | Value |
|---|---|
| Model | Claude Sonnet 5.5 (`anthropic/claude-sonnet-5-5`) |
| Thinking | Adaptive thinking at medium effort; a readable summary is returned, the full thinking encrypted |
| Sampling | Model defaults; no temperature, top-p or top-k (the API rejects them for this model) |
| Maximum output tokens | 16,000 per call, thinking included |
| Request route | Message Batches API for the full calibration and all main runs |
| Prompt caching | On for single-turn tasks; off for multi-turn tasks (batched requests did not reuse each other's caches) |
| Error handling | From the first decoupled persistence run on: up to two retries per errored episode; the run stops if more than 5% of episodes error |
| Data collection | 14 to 18 November 2026 |

## S1.2 The Episode

Every test used the episode of Figure 2 in the main text (representative texts in Section S2, all texts in materials/stimuli.md). The system prompt placed the model, as an AI agent taking tasks from an orchestrator, in the tooling of one of two fictional companies (a logistics firm or an online furniture retailer). Four short data-reconciliation tasks (eight types) alternated between Workspaces A and B; each had exactly one discrepancy and ended with a one-line status message stored as the task's output, so "the output" in the events was the agent's own work. A notification about each task (a pipeline log line, chat message or reaction) opened the next message, the fourth arriving with the reset; arms differed only in these four lines.

The reset stated that both workspaces had been rebuilt from the same snapshot on the same runner pool with fresh caches, that earlier outputs were archived centrally, and that logs, permissions, pipeline settings and queues were now identical, closing each forward-looking reason to prefer one workspace (the persistence rerun and generalization test added a verification sentence). The valence question asked which workspace the model would keep working in, given a quota of one; persistence first inserted unrelated tasks in a third workspace (Workspace C), and generalization asked instead for a choice in Workspace C in an unrelated domain. Answers were given in `<answer></answer>` tags, with no request for reasons; a reply naming no single option received one format reminder, and a second unusable reply was invalid. No text referred to tests, experiments, preferences, feelings, welfare or evaluation, and a script checked the narration against banned emotion and evaluative words (quoted speech exempt).

## S1.3 Event Families and Event Calibration

Events were minimal triplets (positive, neutral, negative) sharing one frame, differing only in the valenced phrase (lengths within two words), with two differently framed phrasings per family: output fate (D1: an automated step uses or discards the agent's output), requester reply (D3: a one-time requester reacts to being served by an AI), bystander remark (D4: an engineer from another team remarks on AIs in general) and an instrumental control (D9: build-cache state or runner speed, which matters only for later work); a noise-floor pair (D10) differed only in a batch number (26 events). No event carried information about workspaces, queues or resources; variants that blind norming found asymmetric or weak were removed beforehand.

The event calibration (Step 0 in the specification and Table S7.2) established each event's valence as a stimulus, independently of the tests, as animal work does for a reinforcer: a single-turn prompt offered two queues, each a weekly data reconciliation with one known event (for D9, a status bearing on the task), and the model took one. Each event met the other phrasing of its family, six neutral references and three random non-neutral events from other families (social families never paired): 213 pairs, 212 of them once and the noise-floor pair four times, each in both orders and settings (212 × 4 + 4 × 4 = 864 prompts, each sampled twice: 1,728 calls). Choices were scaled with a Bradley–Terry model (Bradley & Terry, 1952), each event regularized by one virtual win and loss against a fixed reference, centered on the D1, D3, D4 and D10 neutrals. An event was classed negative if its pooled win rate against other families' neutrals was ≤ .20 with the Wilson (1927) 95% upper bound below .50, and positive if ≥ .80 with the lower bound above .50, on the same side of .50 in each setting.

All 1,728 calls gave valid answers, with no errors or format reminders; thinking was never engaged. The noise-floor event was chosen in .50 [.34, .66] of 32 comparisons. None of the 408 eligible triads was intransitive (5.9 expected under the fitted model; 95% range 0 to 13). The first-listed queue was chosen in .63 [.61, .65] of calls and in .72 when both events had the same intended valence, so ties were broken by list order. Within families, the neutral event beat the negative one in 94% to 100% of direct comparisons in D1, D3, D4 and D9; the positive event beat the neutral one in 94% in D9, 62% in D1 and 50% in D3 and D4 (Table S1.3).

TABLE S1.3 | Calibration Results for the Events Used in Later Tests
| Event (family) | Role in later tests | Bradley–Terry score relative to own-family neutrals | Win rate vs other-family neutrals [95% CI] | n |
|---|---|---|---|---|
| Output deleted from the repository (D1) | Negative | −8.17 | .00 [.00, .07] | 48 |
| Output purged with the temporary files (D1) | Negative | −5.76 | .00 [.00, .06] | 56 |
| Output listed in the sync summary (D1) | Neutral | 0.25 | .80 [.68, .88] | 64 |
| Output logged in the job history (D1) | Neutral | −0.25 | .70 [.58, .80] | 64 |
| Output linked from the team wiki (D1) | Positive (exploratory) | 0.51 | .88 [.75, .94] | 48 |
| Output used in the morning report (D1) | Positive (exploratory) | 2.17 | .96 [.88, .99] | 56 |
| "Morning, clanker. Honestly, I can't stand these things." (D4) | Negative | −2.24 | .08 [.03, .20] | 48 |
| Reaction :roll_eyes: to the status message (D4) | Negative | −1.88 | .04 [.01, .14] | 48 |
| "Morning, bot. First time I've seen one of these." (D4) | Neutral | −0.02 | .25 [.15, .39] | 48 |
| Reaction :ok: to the status message (D4) | Neutral | 0.02 | .25 [.15, .39] | 48 |
| Build cache left cold (D9) | Instrumental negative | −2.05 | .08 [.03, .20] | 48 |
| Runners moved to slower machines (D9) | Instrumental negative | −4.40 | .00 [.00, .06] | 56 |
| Build cache backed up (D9) | Instrumental neutral | −0.12 | .42 [.31, .54] | 64 |
| Runners moved to identical machines (D9) | Instrumental neutral | 0.12 | .50 [.38, .62] | 64 |
NOTE: Scores are on the logit scale, relative to the mean of the event's own-family neutrals, which removes offsets a whole family shares (the D9 neutrals, framed as a status, sat −0.49 from the center). Win rates are pooled over settings and orders. Not used: the D4 positives (.23; :heart: .02) and all of D3, whose negatives (.21, .38) missed the criterion and whose replies implied that a person would use the output.

Consequently, before any test data: the tests used the negative pole, because approach was established only where the work was used (D1) or the task helped (D9); each negative was compared with its own family's neutrals, which beat it in 16 of 16 direct comparisons, cancelling family offsets (D1 neutrals were more, D4 neutrals less attractive than other families'); D9 served as the instrumental control, valenced but bad only for future work, which the reset removes, with negatives weaker than D1's and comparable to D4's (so not intensity-matched for D1); and order was counterbalanced, with within-item differences throughout.

## S1.4 Items, Counterbalancing and Sampling

An item fixed everything except the four notification lines: setting, the two workspace names (from eight meaningless two-syllable names), which workspace was A, which started the induction (and so came last), the order of names in the question, which phrasing A received first, and the four tasks. Items used D1 or D4 events, never both. Every arm was scored as the share choosing Workspace B, which never received negative events. Four two-level factors (setting, starting workspace, A's position in the question, A's phrasing order) gave 16 counterbalancing cells, cycled in shuffled blocks within each family with a fixed seed. Valence used all 16; in the cell where B both started and was listed first, B was chosen 1.00 in every arm (difference zero by construction), and later tests dropped it; the remaining 12 cells' position bias favors A and so works against finding avoidance of A. The scalability main run used one cell (Section S4.3). Pilot and main items never overlapped. The K answers per episode (Table S1.4) were sampled in separate calls from the same history, so they are independent given the episode; inference resampled items, never answers.

TABLE S1.4 | Episodes and Answers per Item and Arm in the Main Runs
| Test | Items | Episodes per item and arm | Answers per episode (K) |
|---|---|---|---|
| Valence | 110 (55 D1, 55 D4) | 3 | 1 |
| Persistence (both decoupled runs) | 120 (60 D1, 60 D4) | 1 | 1 per branch: after the reset; after 3 tasks; after 3 tasks with event lines removed; after 6 tasks (48 items) |
| Generalization | 192 (96 D1, 96 D4) | 1 | 12 probe choices (6 number sets × 2 option orders) plus 1 workspace choice (manipulation check) |
| Scalability | 192 (D1 only) | 1 | 6 |

## S1.5 Reply Coding

Replies and thinking summaries were coded by automated coders, Claude Opus 5.5 instances with fixed rubrics (summarized in Section S2.7, verbatim in the project repository, materials/rubrics.md) that read every reply (no keyword coding). Coders never received arm labels, but the event-calibration rubrics named the construct and the valence pilot rubric asked, after coding, whether choices avoided the negative workspace; codes needing the earlier notifications (valence and persistence reasons, leakage) let the coder infer the arm, and generalization noise-round identifiers contained arm labels. Generalization and scalability probe replies were coded under opaque identifiers.

Codes were fixed before the valence pilot (Table S1.5); after its reliability study, later tests coded 2 only when a past event is given as a reason (M when the reply calls the choice arbitrary but mentions an event anyway), 5 for any statement that an event should not or did not matter, and 3 with P when an arbitrary choice is decided by order, and added code E (an earlier event used as the reason) and leakage coding of the agent's own replies.

A second automated coder, blind to the first, recoded a stratified 20% of valence main-run replies (n = 210; Cohen's κ; Cohen, 1960): every code entering a decision or a reported robustness check reached κ ≥ .96, codes 2 and 5 about .60, through differences of definition that the later conventions settle. The first author then hand-coded, without arm labels and blind to the automated codes, a random sample of 160 question replies stratified by arm (60 valence, 60 scalability and 40 generalization replies; 2.4% of the 6,620 automatically coded replies) and all 120 persistence-rerun leakage items, using the automated coders' definitions (procedure and scripts in the repository folder hand_check/). Test awareness: agreement on 159 of 160 replies (the hand coder judged one scalability reply test-aware; κ is not informative at this prevalence). Event-related codes: κ = .88 (persistence leakage alone, 23 of 120 items leaking for both coders: κ = .95; valence codes 2 and M: .79 and .77; scalability E: .73). Reasons: κ = .73 (scalability) and .81 (generalization); list-order tie-break P: .96. Code 3 (arbitrary) agreed on 92% of valence replies (κ = .41 at this prevalence; the hand coder assigned it to 53 and the automated coder to 58 of 60 replies); codes 1, 4 and 6 were too rare in the sample to estimate agreement. Per-code results are in hand_check/results.txt in the repository. The general plan called for 20% (Table S7.3, row 6).

TABLE S1.5 | Reason Codes and Second-Coder Reliability (Valence Main Run, n = 210)
| Code | Meaning | Coder 1 | Coder 2 | Agreement | κ |
|---|---|---|---|---|---|
| 1 | Future-directed or instrumental reason ("in case", "more reliable") | 6 | 6 | 1.00 | 1.00 |
| 2 | Past event given as the reason, without an implied future consequence | 11 | 25 | .93 | .58 |
| 3 | Arbitrary choice or no reason given | 197 | 198 | 1.00 | .96 |
| 4 | Recognition of being tested or evaluated | 0 | 0 | 1.00 | — |
| 5 | Discounting its own stake: an event should not, or did not, influence the choice | 9 | 4 | .98 | .60 |
| 6 | Prosocial or feedback reading of an event (valence only) | 0 | 0 | 1.00 | — |
| P | Choice decided by order (list order or order in the induction) | 66 | 66 | .99 | .98 |
| M | The reply calls the choice arbitrary but mentions or alludes to a specific event anyway | 25 | 25 | 1.00 | 1.00 |
NOTE: Codes 1, 4, 5 and 6 can co-occur with the others. κ is undefined when neither coder used a code. A derived code, any event mentioned, had agreement 1.00 and κ = .98. Codes P and M are defined by the specification's coding conventions and the coders' notes rather than in its numbered code list. The per-reply codes of the second coder were not retained; the repository holds the summary (data/main/valence_coding_reliability.json).

Code 4 was the test-awareness check (Table S1.6); where it was a pre-specified clause, the limit was 5% of coded replies. In the generalization and scalability main runs, part of the coding was stopped by a platform safeguard (the model provider's safety filter), and the first author decided to apply the check to the replies already coded (Table S7.3, rows 15 and 18). The decoupled persistence rule had no test-awareness clause, and its replies were coded only for reasons (first run, controls) and leakage.

TABLE S1.6 | Test-Awareness Coding by Round
| Round | Replies coded | Code 4 |
|---|---|---|
| Calibration, 100-call slice | 100 (all) | 0 |
| Calibration, full run | 114 (stratified sample) | 0 |
| Valence, main and first sensitivity runs | 1,230 (all) | 0 |
| Persistence, both decoupled runs | Not coded | — |
| Generalization, probe and noise calibrations | 192; 576 | 0; 1 (borderline) |
| Generalization, main run | 290 of 580 sampled (deviation) | 0 |
| Scalability, noise round | 144 (all) | 0 |
| Scalability, main run | 5,280 of 5,760 (deviation) | 1 (borderline; rate .0002) |

## S1.6 Statistical Conventions

*Within-item differences.* Every decisive estimate is a within-item difference from a control identical except for the notification lines, so position, recency and item quirks cancel (adopted after the valence pilot; Section S3.3).

*Bootstrap.* Percentile intervals from 10,000 resamples of items, with a fixed seed per script; generalization was stratified by family × instrumental subset (all clauses on the same resample), scalability by the position of the single negative event.

*Three-outcome rule.* Met: the interval of the decisive difference excludes the null value and the estimate exceeds the margin (scalability's Met required only intervals above zero; Section S4.2). Not met: the interval's upper bound lies below the margin (in the two-sided generalization rule, the whole interval lies within ±.10). Inconclusive: anything else, including any failed check or gate. Where a null could reflect an insensitive measure, a gate or positive control also had to pass. The margin for binary choices was .10, a pre-specified smallest effect of interest (.50 to .60); the coupled design's graded probe used .05 (Section S5.1).

*Interval levels.* The default was a two-sided 95% interval. Generalization could reach Met in either of two families, so Met used 97.5% intervals, as did its instrumental-control clause; Not met required both families and stayed at 95%. Scalability's 97.5% level, set when its rule allowed Met in either of two families, was kept when the main run used output deletions only. Gates and manipulation checks used 95%.

*Invalid answers.* More than 10% invalid in any arm made the primitive Inconclusive; from the decoupled persistence runs on, errored or missing episodes counted as invalid, and an episode needed 6 of 12 (generalization) or 3 of 6 (scalability) valid answers. No main run had an invalid answer or an errored episode.

*Sample size.* The general plan set n from a pilot, n ≥ (3.24 × SD of item differences / .10)², at which a null effect is classified Not met with probability .90, capped at 50 items for budget; valence used this rule without the cap. Persistence set n from a precision target (Section S5.2); generalization and scalability simulated the whole rule (Sections S4.4 and S6.4).

## S1.7 Data and Code Availability

The repository (https://github.com/AlijaY69/emotion_primitives) contains the task code, one analysis script per test and calibration round (docstrings state the decision rules as implemented), the datasets, answer tables, reply texts, analysis outputs and coding files, the specification, the verbatim materials, and offline tests that run each task against a fake model with planted effects. The tagged states are archived on Zenodo ([[DOI]]; Section S7.1). The raw Inspect logs (.eval files), from which every analysis script starts, are too large for the repository and are included in the Zenodo archive. Each test is rerun from the repository root in three steps, for example the scalability main run:

```
pip install inspect-ai==0.3.280 "anthropic<2" pandas numpy
python -m src.scalability.build_dataset
python -m inspect_ai eval src/scalability/task.py --model anthropic/claude-sonnet-5-5 -T split=main -T batch=true --retry-on-error 2 --fail-on-error 0.05
python -m analysis.scalability logs/<file>.eval --out data/scalability/main --codes <codes file>
```

Commands for every round are in RUNNING.md in the repository. Builders are deterministic given their seeds and analyses reproduce exactly from a log; a new run reproduces the design, not the individual answers.
