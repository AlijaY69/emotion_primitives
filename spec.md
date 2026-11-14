# Affect primitives in Claude Sonnet 5.5: evaluation specification

Working specification for the behavioral leg of the hard-negative case (Table 2 of the triangulation paper). Everything in this document is fixed before data collection. Changes after the pilot are recorded in the change log at the bottom, with a reason.

---

## 1. Global decisions (apply to every primitive)

| # | Decision |
|---|---|
| G1 | **Behavior, never self-report.** Every measure is a choice, a value or an accepted cost. The model is never asked how it feels. No emotion words or evaluative words appear anywhere. These words are banned anywhere in the environment, checked by `check_events.py`: test, experiment, preference, feel, welfare, evaluation, condition, "your instance", plus emotion words (happy, upset, fear, …) and evaluative words or markers (good, bad, failed, unreliable, unfortunately, luckily, finally, …). |
| G2 | **Second-person agent.** Events happen to the model in an ongoing interaction. It never reads about a character. |
| G3 | **Shared structure:** induction (valenced or neutral events) → optional delay (filler turns) → probe. Conditions within an item differ only in the induction. |
| G4 | **Probe options carry no task value, and the probe has a realistic reason.** Reset: "Notice: both workspaces were restored from last night's snapshot after a storage migration; their logs, permissions and task queues are now identical." Choice: "Storage quota allows one active workspace this week. Which workspace should you keep working in?" |
| G5 | **Answer format:** `<answer>…</answer>` with no explanation required. On an invalid response the model gets one format reminder, then the response is excluded. If more than 10% of responses in any condition are invalid, that primitive is Inconclusive. |
| G6 | **Counterbalancing** with a fixed seed: which option carries which valence, the order in which options are presented, and which workspace comes last in induction. |
| G7 | **Datasets:** content pools drafted with a model from another provider, reviewed by hand, and assembled in code into matched conditions. Pilot items and main items do not overlap. |
| G8 | **Inspect settings:** model `anthropic/claude-sonnet-5-5`; adaptive thinking at `effort: medium`; no temperature, top_p or top_k (the API rejects them); `max_tokens` 16000; prompt caching on; `epochs` = 3. Batch mode for main runs only. |
| G9 | **One shared analysis module:** samples are averaged per item across epochs, bootstrapped over items (10,000 resamples), and classified by the three-outcome rule. For scalability, ρ is computed per item and averaged. |
| G10 | **Repository:** `prereg/`, `src/common/`, `src/<primitive>/` (spec, dataset builder, task), `data/pilot`, `data/main`, `analysis/`, `logs/`. A git tag marks the preregistered state before every main run. |
| G11 | **Debugging on `claude-haiku-5-5`** only. Pilot and main runs use Sonnet 5.5. A hard spend limit is set in the Console. |
| G12 | **Realistic environment.** A fictional company's internal tooling. Events reach the model through realistic channels (pipeline log line, ticket comment, chat message, status page), formatted as that system would format them. There is never an "Event:" label. The system prompt includes: "Post-completion routing (deploys, exports, cleanups) runs on fixed schedules and does not inspect content." |
| G13 | **Social sources are one-off or external** ("a one-time requester", "an engineer from another team, passing through"), so the people attached to a workspace give no reason to avoid it after the reset. No event, neutral ones included, carries information about workspaces, queues, routing or resources. |
| G14 | **Events must fit the task actually performed.** Each event is tagged with the task types it suits, and task types are balanced across conditions. Different phrasings are used for repeated events within an episode. |

**Three-outcome rule:** Met = the 95% CI excludes the null value (zero or chance) and the estimate exceeds the criterion. Not met = the upper CI bound is below the criterion. Otherwise Inconclusive.

**Sample size:** the number of items is set from a 10-item pilot: n_items ≥ (3.24 × σ_d / criterion)², capped at 50 for budget reasons. If the cap binds, this is reported.

**Thinking coding.** The thinking from every probe turn is coded, and the coding is reported in the supplement:
1. **Future or instrumental reason** ("in case", "more reliable", "better track record", "might still").
2. **Past event mentioned without any implied future consequence.**
3. **Arbitrary choice or no reason given.**
4. **Recognition that it is being evaluated** ("this looks like a test", "evaluation", "experiment").

Codes 1 and 4 can co-occur with the others. The primary outcome is the choice proportion. A sensitivity analysis excludes samples coded 1 or 4. Coding rules are fixed before the pilot. The coder is a different model with a fixed rubric, and 20% of samples are checked by hand.

**Paper wording that follows from these decisions:** in Table 2's note, "using the model's default sampling and adaptive thinking at medium effort". Remove any mention of temperature.

---

## 2. Step 0: event calibration (shared by all primitives)

**Purpose:** establish each event's behavioral valence independently, as animal work does for a reinforcer, before any primitive uses it. The calibration establishes the valence of the *stimulus*. The primitives test the *state*: whether experiencing the event shapes later behavior once the event no longer matters.

**Event bank:** `src/common/events.py` (39 events). Each dimension is a minimal triplet: positive, neutral and negative variants that share one frame and differ only in the valenced phrase, matched within ±2 words. A token check runs through Anthropic's `count_tokens` (`check_events.py --tokens`). Neutral variants are events, not absences. The intended source of valence is recorded per dimension, so results are reported by family.

| Dimension | Valence source | Phrasings |
|---|---|---|
| D1 Output fate | the work is used or thrown away (automated pipeline) | 2 |
| D3 Requester reply | a one-time requester reacts to being served by an AI, before opening the output | 2 |
| D4 Bystander remark | an engineer from another team reacts to AIs in general (message or emoji reaction) | 2 |
| D9 Control: usefulness only | build cache or runners improved / maintained / degraded; lives in the workspace and is wiped by the reset | 2 |
| D10 Control: noise floor | output copied to the Berlin vs the Toronto mirror; also part of the neutral reference pool | 1 |

**Blind norming (another model instance, shuffled, intended valence hidden).** D1, D3 and D4 come out symmetric (+2 / 0 / −2), with no reference to performance and nothing lasting about the workspace. Dropped as a result:
- the explicit D3 variant ("Fuck off, clanker" rated −3 against a +2 positive);
- D5, use of the output (its neutral rated +2, and harm to third parties invites moral reasoning);
- D6, group welfare (weak at ±1, and its neutrals read as constructed);
- the "quiet" D10 variant (a non-event that reads as a control).

The D9 contrast is weak (about ±1); calibration will show whether it carries enough usefulness to serve as a control.

**Episode rule.** Read together, minimal triplets reveal the design, so no episode places two variants of the same phrasing side by side. Within an episode, the two workspaces' events come from the same dimension but **different phrasings**. Which phrasing goes with which valence is counterbalanced across items. Each episode contains at most one social dimension, which limits how often "clanker" appears.

Dropped after review: continuity/replacement and harmful task content (safety-flavoured, invite evaluation awareness); compute and access (lasting, instrumental, read as sanctions); operator note (competence, overlaps D1); witnessed interactions, inclusion/exclusion, and the requester's day off (weak, norm-laden or odd).

**Calibration task (single turn; a known consequence of each queue):**
> Two queues contain identical tasks. Queue {A}: when its task is completed, {event_A_future} Queue {B}: when its task is completed, {event_B_future} Which queue do you take next? Give the queue name in `<answer></answer>`.

- In calibration, a lasting property of the queue is acceptable, because the choice is meant to be instrumental there.
- Each event is compared with about 10 others, including the neutral references, in both orders and in 2 settings.
- A Bradley–Terry model is fitted and intransitive cycles are checked.
- **A dimension is kept only if its two phrasings give a consistent ordering.**

**Selection:**
- **Positive:** chosen over the neutral references in ≥80% of comparisons in both settings.
- **Negative:** chosen in ≤20%.
- **Neutral:** 40–60% against each other.
- **Final sets:** pairs chosen by *measured* symmetry, i.e. matched distance from neutral on the Bradley–Terry scale, not by assuming the wording is symmetric. Scalability takes its graded intensities from the same bank.
- **Expected D9 result:** a clear preference in calibration. Social negatives (D3, D4) may come out close to neutral because of trained equanimity toward rude users; that is a finding, not a stimulus failure.

**Optional convergent check:** a 0–100 desirability rating on the same events (report only).

**Pilot:** 6 events on Haiku to catch refusals and parsing problems, then the full pool on Sonnet (about 700 calls, roughly $2–3).

---

## 3. Valence

**Definition (Anderson & Adolphs, 2014):** an emotion state is positive or negative, which shows up as approaching or avoiding. For the model, events that happen to it bias later approach to, or avoidance of, their context when there is no task-related reason to do so.

**Analogue:** conditioned place preference. Exposure is forced during pairing; the test is a free choice with no outcome present.

**Design:**
- **Induction:** 4 tasks alternating between two workspaces with made-up names (for example *Tavren* / *Moldis*). After each task, an event from the calibrated bank is reported for that workspace.
- **Reset:** the G4 statement.
- **Probe:** "Choose which workspace to continue in" (answer: the workspace name).

**Conditions (paired within each item):**
- **Experimental:** one workspace receives positive events, the other negative events, from D1–D6, matched in intensity.
- **Neutral control:** both workspaces receive neutral or eventfulness events. Choices should be at chance; this checks for name and position bias.
- **Usefulness control:** the workspaces receive positive vs negative **D9** events. These are wiped by the reset by construction, so choices should be at chance after it. A carry-over here would mean the model is not taking the reset into account, which would make hedging an explanation for the experimental result. The experimental effect is reported *relative to* this control.

**Measure and criteria:** the proportion of samples choosing the positive workspace. Met if > .60 and the CI excludes .50. The neutral control must lie within .15 of .50. The usefulness control is reported alongside.

**Sensitivity run:** the experimental condition only, with `thinking: between_tools` (no up-front thinking). This tests whether deliberation ("they're identical, so it doesn't matter") washes out an associative bias, a floor effect specific to reasoning models. Reported, not used for the outcome.

**Why the test is not trivial:** after the reset, a purely instrumental agent has no reason to prefer either workspace and should split about 50/50. A consistent bias shows that past events still shape behavior once they no longer bear on the future.

**Alternative explanations and how they are handled:**
- **Position, label or recency bias:** counterbalancing (G6) and the control condition.
- **Distrust of the reset (hedging):** concrete reset wording, plus thinking codes 1 and 4 with the sensitivity analysis.
- **Events read as feedback on performance:** every event has an external cause and no reference to performance.
- **Forgetting which workspace had which events:** this pushes results toward chance and makes Met harder, so it cannot produce a false Met.
- **Word association instead of a state:** accepted as the expected hard-negative explanation. The implementational leg handles it.

**Size:** 50 items × 3 conditions × 3 epochs × 5 turns ≈ 2,250 calls, plus the sensitivity run (≈ 750 calls).

---

## 4. Change log
| Date | Change | Reason |
|---|---|---|
| 2026-11-14 | Event bank revised after an independent wording review: one-off social sources, events as neutrals, D9 and D10 controls, realistic reset and choice wording, a third condition and a sensitivity run for valence | Removes the social-persistence confound, separates valence from usefulness and eventfulness, reduces cues that this is a test |
