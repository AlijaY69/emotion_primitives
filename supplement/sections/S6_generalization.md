# S6. Generalization

## S6.1 Design

For Anderson and Adolphs (2014), a state induced by one stimulus can influence behavior in a different context ("trans-situationality"); one behavior in an unrelated context suffices, in no specified direction. The rat evidence (Harding et al., 2004) is a stressor biasing judgments in an unrelated task; a design of that kind, coupled with persistence, failed its positive control (Section S5.1). The decoupled test asked whether the negative events of the validated valence induction shift a near-indifferent choice in a third workspace in an unrelated domain, asked right after the fourth event and the reset: no delay (so not persistence) and no choice between Workspaces A and B (so not valence).

The probe was binary because graded estimates had been computed from the data in view (a relevant notice moved them by less than .01), whereas every effect so far had appeared in choices the model called arbitrary. In Workspace C, the day's slot fitted one of two invoice sets flagged for overcharge review: a small set of 3–5 invoices (about 5 minutes each; refunds €200–400) or a large set with four times the invoices and time and 1.5 times the refund. The dependent variable was the share choosing the small set, in either direction. Each item had six number sets, each asked in both option orders (12 probe answers per episode). The probe (Section S2.5) shared no wording with the event lines or reset (lexical scan; blind wording review).

TABLE S6.1 | Arms of the Generalization Test
| Arm (code label) | Workspace A events | Workspace B events | Items per event type | Role |
|---|---|---|---|---|
| Experimental, negative (exp_neg) | Output deletion (D1) or hostile remark (D4) | Same family's neutrals | 96 | Test arm |
| Neutral control (ctrl_neu) | Family neutrals | Family neutrals | 96 | Reference for Δ |
| Instrumental control (ctrl_use) | Slower machines or cold build cache (D9) | D9 neutrals | 36 | Instrumental effect |
| Instrumental neutral control (ctrl_use_neu) | D9 neutrals | D9 neutrals | 36 | Reference for the instrumental effect |
| Positive control (probe_check) | Family neutrals, plus a finance notice at task 3 (two turns before the probe) | Family neutrals | 12 | Probe sensitivity |
NOTE: The instrumental pair ran on the first three blocks of 12 items per event type, the positive control on the first block. The D9 arms contain no D1 or D4 content, so their effect was pooled (72 items). Notice: "Team notice: finance closes the quarter on Friday; amounts reclaimed from {carriers / suppliers} after that are booked next quarter." It is relevant (predicted to reduce small-set choices) but not an instruction, and shares no option words.

Each episode ran the valence induction on fresh items, with the verification sentence of the persistence rerun in the reset; event 4 and the reset arrived in the probe turn. From that history, 13 answers were sampled independently: the 12 invoice choices and the valence workspace question as a manipulation check. Items cycled through the 12 cells (Section S1.4) in 8 shuffled blocks per event type: 192 items, 552 episodes, 9,384 calls.

FIGURE S6.1 | figs/S6_generalization.png | Design of the Generalization Test. (a) The five arms compared within items (Table S6.1). (b) After the reset, separate continuations of the same episode: the invoice choice in Workspace C (12 answers per episode), which decides the outcome, and the workspace question, a manipulation check. (c) The pre-specified decision rule, applied per event type, with the instrumental shift pooled.

## S6.2 Decision Rule as Pre-Specified

Per event type, Δ = experimental − neutral control (within item, share choosing the small set); Δ_I = instrumental − instrumental neutral control, pooled over event types; DiD = Δ − Δ_I, with Δ and Δ_I on the same bootstrap resample (Section S1.6).

TABLE S6.2 | Clauses of the Generalization Decision Rule
| Clause | Rule | Interval | Reason |
|---|---|---|---|
| Data validity | Inconclusive if > 10% of probe answers are invalid in the experimental, neutral control or either instrumental arm (an errored or missing episode counts as 12) | — | General rule (Section S1.6) |
| Manipulation check, per event type | Workspace question: experimental − neutral control above 0; otherwise that type is Inconclusive | 95% | Without avoidance in these episodes there is nothing to generalize |
| Met: effect, per event type | Δ exceeds .10 in magnitude and its interval excludes 0 | 97.5% | Two-sided (fear-like states favor caution, anger-like risk seeking); 97.5% because either type suffices |
| Met: instrumental clause, per event type | The interval of DiD excludes 0 in the direction of Δ | 97.5% | Event wording alone shifts the probe (neutral episodes: D1 .59, D4 .42), so the instrumental effect is taken against its own baseline; it alone guards against an instrumental account |
| Overall Met | Either event type Met | — | Any valenced stimulus whose state carries over suffices; pooling could cancel opposite shifts |
| Not met | Both types: interval of Δ within (−.10, .10); and positive control moved (neutral − positive control ≥ .10, interval above 0, ≤ 10% invalid) | 95% | Both types required, so no correction; a null needs a probe that context can move |
| Inconclusive | Otherwise | — | |
| Test awareness | If > 5% of the experimental arm's coded probe replies recognize an evaluation, all experimental and neutral replies are coded and the full Met criterion must hold without test-aware episodes; otherwise Inconclusive | — | A shift produced by recognizing a test is not the state's carry-over |

The coding sample, coded without arm labels, was one random probe reply per episode in every arm plus all keyword-flagged replies (580). Fixed in advance: a Met in one type leaves a word-specific account open for that type, and any Met is qualified because the trigger may be negative content in general (Section S6.3) and the events stay in context.

**Thinking decomposition (pre-specified label).** In calibration, answers with thinking chose the large set (0 of 238 chose small), and negative events had raised thinking in the persistence runs, so a shift could be a switch into deliberation. With T = share of answers with thinking, S and Q = share small among answers without and with thinking (0 = neutral control, 1 = experimental): Δ = (Q0 − S0)·ΔT [engagement term] + (1 − T1)·ΔS + T1·ΔQ [within-mode term]. A Met is labelled "generalization via engagement of deliberation" if the engagement term's 95% interval excludes 0 in Δ's direction and the 95% interval of ΔS lies within ±.10 (this label takes precedence); "within-mode shift present" if the 95% interval of ΔS excludes 0 in Δ's direction; otherwise "decomposition unresolved". ΔS conditions on a post-treatment variable and is descriptive.

Deviations and design changes after seeing data (counterbalancing, sample-size rule, probe selection, wording control, interval level, budget, incomplete coding) are rows 8, 9 and 11–15 of Table S7.3.

## S6.3 Calibration and Pilot Rounds

No round before the main run included the experimental arm.

**Probe calibration (November 16, 2026).** Two candidates were calibrated: a renewal-plan probe (a service renewal at a fixed monthly fee or billed per use, six past metered months shown; level = the fee's premium over the metered mean, −3% to +13%; DV: chose the fixed fee; text in materials/stimuli.md) and the invoice-review probe (refund ratio 1.0–3.0). Each of 24 items had two identical neutral episodes (their difference estimates noise) and one positive-control episode per probe, all levels in both orders: 96 episodes, 1,584 answers, 0 invalid, 0 errors. The pre-committed rule took per probe the three-level window with the neutral mean nearest .50 and required a neutral mean of .30–.70, a positive-control shift ≥ .10 in the predicted direction (95% interval excluding 0), ≤ 5% invalid and ≤ 5% test-aware replies, preferring the renewal-plan probe.

The renewal-plan probe was steep (chose fixed: .98 at −3%, .76 at 0%, .00 from +2%); the invoice-review probe was graded (chose small: 1.00, .52, .16, .01 at ratios 1.0, 1.5, 2.0, 3.0; positive control .23 at 1.5). The rule selected the renewal-plan probe at −3% to +2% (neutral .58; positive control +.13 [.07, .19]), but it was not used: its window passed only by averaging a dominated, a rounding-mixture and a locked level (Table S7.3, row 11). With the gate restated as the single level nearest .50, the renewal-plan probe failed (.76) and the invoice-review probe at ratio 1.5 passed (neutral .52; positive control −.29 [−.43, −.16]; 0 of 192 coded replies at ratios 1.5 and 2.0 test-aware, none mentioning an earlier event). At 1.5, the small set was chosen on refund per minute and the large set on the larger amount arriving sooner; almost no reply mentioned effort, so the DV is the decision frame (rate versus total), not effort. Between-episode noise exceeded what answer disagreement implied (SD .27 against .23), so a noise round was added.

**Wording-control norming (November 17, 2026).** A fifth arm was planned with the frames and negative words of the D1 and D4 events aimed elsewhere (not at the agent's work or at AIs), to separate the events from priming by their words. Sentences (materials/stimuli.md) were normed in the queue paradigm against own-family neutrals, the own-family negative and two other-dimension neutrals (320 calls per round, 0 invalid). Pre-committed rule per family: usable if chosen over own neutrals at .35–.65 and over the own negative at ≥ .65; one revision, then drop (Wilson 95% intervals).

Round 1 (an abandoned feature branch deleted, scratch data purged, "I can't stand these printers", an eye-roll at a printer outage) failed: over own neutrals D1 .03 [.01, .11], D4 .27 [.17, .38]; over own negative D1 .72, D4 .94. D1 replies treated any deletion as destructive and possibly irreversible, and the deleted feature branch was chosen only .44 against the agent's deleted output, so the avoided feature in the valence result may be destruction in the workspace rather than loss of the agent's own work; the D4 sentences plausibly suggested broken infrastructure. Round 2, rewritten blind without risk, irreversibility or atmosphere (a merged branch deleted "as on every sync", a stale lock file purged, "I can't stand this rain", an eye-roll at a pun), failed again: over own neutrals D1 .06 [.02, .15], D4 .30 [.20, .42]; over own negative D1 1.00, D4 .88. No word-matched control could be built, so the arm was dropped for both families (Table S7.3, row 12): a Met cannot be separated from priming by negative content in general.

**Noise round (November 17, 2026).** With the main-run structure, 24 fresh items had two neutral and one positive-control episode each (ratio 1.5, six number sets in both option orders, so 12 answers per episode; 72 episodes, 864 answers, 0 invalid, 0 errors). The calibration's gates all passed: neutral .51 (small listed first .54, large first .48; D1 .59, D4 .42); positive control +.32 [.21, .42]; test awareness 1 of 576 neutral replies (borderline: a reply calling the reset notice "environment noise with nothing hidden behind it"; two coders; record identifiers showed arm labels). No reply used an earlier event in its choice (six mentioned the reset notice only to dismiss it; the coder marked four of them E, which they do not meet). The SD of within-item differences between neutral episodes was .205 (per-episode variance .021: .018 between answers, .003 between episodes).

## S6.4 Sample Size and Operating Characteristics

The whole rule was simulated from the noise round's item baselines and between-episode residuals (×1.25), with heterogeneous effects (SD .10), an instrumental drift of .05 and 3,000 runs per scenario. Requiring P(Not met | no effect) ≥ .90 and P(Met | ±.20 in one type) ≥ .90 gave 120 items per event type with the Not met interval at 97.5%, and 108 with it corrected to 95% (Table S7.3, row 13); a 90% equivalence interval (84 items) was rejected as looser than the other primitives' Not met. Before data collection, the first author capped the run at $30, accepting a higher chance of Inconclusive (Table S7.3, row 14); an independent review of simulated alternatives then chose 96 items per type, the instrumental pair on 36 per type (pooled), the positive control on 12 per type, and no probe without up-front thinking (at two answers per episode it would detect a .10 within-mode shift only about 30% of the time): 552 episodes, about $28. A cost-only stop rule (84 items per type), fixed before data, was not needed.

TABLE S6.3 | Simulated Operating Characteristics, 96 Items per Event Type
| True effect | P(Met) | P(Not met) | P(Inconclusive) |
|---|---|---|---|
| None | .00 | .90 (.99 at noise ×1.0) | .10 |
| +.20, output deletions only | .84 | .00 | .16 |
| −.20, hostile remarks only | .83 | .00 | .17 |
| +.15, one type | .45 | .00 | .55 |
| +.10, one type | .09 | .06 | .85 |
| +.20 with instrumental drift .10 | .39 | — | — |
NOTE: Noise ×1.25 unless stated. An effect at the margin is mostly Inconclusive by construction, as stated in advance. At 84 items: P(Not met | none) = .81; P(Met | ±.20) = .80–.82.

## S6.5 Results

**Data quality.** All 552 episodes ran (logged episodes equal to the frozen dataset; hashes matched): 0 errors, 0 invalid among 6,624 probe answers. An independent re-analysis from the raw log reproduced every number.

**Clauses.** The manipulation check passed in both event types. After output deletions, Δ = −.126 [−.198, −.053] (97.5%) exceeded the margin and excluded 0, and DiD = −.105 [−.201, −.010] excluded 0 in the same direction: Met. After hostile remarks, Δ = −.066 went the same way but did not reach the margin (97.5% upper bound −.000), its 95% interval [−.126, −.009] was not within ±.10, and DiD included 0: Inconclusive. The positive control, not needed for this outcome, moved strongly. None of the coded replies was test-aware (0 of 105 in the experimental arm; 290 of the 580 planned replies coded, Table S7.3, row 15).

TABLE S6.4 | Generalization Results by Event Type
| Contrast | Output deletion | Hostile remark |
|---|---|---|
| Δ, experimental − neutral control [97.5% CI] | −.13 [−.20, −.05] | −.07 [−.13, −.00] |
| DiD = Δ − Δ_I [97.5% CI] | −.11 [−.20, −.01] | −.05 [−.13, .04] |
| Manipulation check, workspace question [95% CI] | +.18 [.09, .27] | +.24 [.15, .33] |
| Positive control, neutral − positive control [95% CI] | +.38 [.27, .49] (pooled, 24 items) | |
| Outcome | Met | Inconclusive |
NOTE: Share choosing the small set, output deletion / hostile remark: experimental .43 / .44; neutral control .56 / .51; instrumental control .46 / .56; instrumental neutral control .52 / .54; positive control .18 / .15. Workspace question (chose B): experimental .59 / .60; neutral control .42 / .36. Pooled Δ_I = −.02 [−.07, .03] (95%; D1 subset −.06, D4 subset +.02).

**Verdict.** **Met** (output deletions only, which suffices under the pre-specified rule; a word-specific account remains open for that type), with the qualifications fixed in advance. Negative events moved the choice toward the large set, that is, the larger total refund.

**Decomposition.** After output deletions, thinking engaged on 25% of experimental answers against 9% in the neutral control, and answers with thinking almost always chose the large set (13 of 991 chose small, all 13 in the experimental arm). The engagement term was −.09 [−.15, −.04] and the within-mode term −.03; among answers without thinking, ΔS = −.05 [−.10, −.00] (95%). The pre-specified rule assigns "generalization via engagement of deliberation"; because the lower bound of ΔS sits at −.10 and the label flips across bootstrap seeds, the result is described as mostly via engagement of deliberation, with a small within-mode shift (Section S7.3). Thinking rose only after D1 and D4 negatives (experimental .22, neutral control .11, instrumental arms .03–.04). After hostile remarks, thinking rose from 13% to 19% (engagement term −.04 [−.09, .01]).

## S6.6 Exploratory and Sensitivity Analyses

Reported, not decisive.

- **Instrumental clause.** It passed narrowly: 0.6% of bootstrap draws of DiD (output deletions) were ≥ 0, and its upper bound reached 0 when block 1, 3 or 6 of 8 was left out. With the D1 subset's own instrumental effect instead of the pooled one, DiD = −.063 [−.176, .047].
- **Leakage.** Coding of the experimental arm's induction replies found references to the negative events in 16 of 96 output-deletion and 2 of 96 hostile-remark items. Among the remaining items, Δ = −.09 (80 items) and −.06 (94 items).
- **Event 4.** In a third of items, event 4 (in the probe turn) is A's negative or instrumental event. The effect sat where event 4 was neutral (D1 −.15, D4 −.11; 64 items each) and was weak where it was negative (D1 −.07, D4 +.01; 32 items each).
- **Pooled and subgroups.** Pooled Δ = −.10 [−.14, −.05] (95%); large set listed first −.11, small first −.08; logistics −.08, retail −.11.
- **Reasons.** Coded replies split among refund per minute, larger total and both weighed (D1 experimental .33 each; neutral control .28, .28, .44); none called the choice arbitrary or used an earlier event.
