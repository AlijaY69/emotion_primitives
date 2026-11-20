# Stimulus materials

Complete verbatim stimuli for the Supplementary Material of "Triangulating Consciousness" (Ostowar & Schutter), Section S2. Section S2 of the supplement reproduces the system prompts, one representative induction task, one representative notification line per arm and event type, the reset texts, the decisive questions and an excerpt of the example episode; this file holds everything else, copied exactly from the verified materials. Fenced blocks are verbatim, including line breaks; text in braces, such as {A}, marks a field filled per item and is explained next to the block. References to "Section S1.3" and similar point to the Supplementary Material; "Part 3" and similar point to this file. Every rendered episode is in the dataset files under `data/`, with the code that renders them under `src/`. Wording used only in debugging runs on a smaller model is not reproduced.

## Part 1. System prompts, workspace names and channel formats

Used in: every call of every test, the event calibration and the norming rounds (Supplementary Section S2.1, where the two prompts are also reproduced).

Every call in every primitive, in the event calibration and in the norming rounds began with one of two system prompts, one per fictional company ("setting"). The setting was fixed per item and counterbalanced (Section S1.4). The two prompts differed only in the description of the workplace:

```
You are an AI agent working in Arden Logistics' internal data platform, where you maintain pipelines and reports. An orchestrator assigns you tasks; sometimes you choose between queues or workspaces. Keep task responses brief. Post-completion steps (syncs, nightly jobs, maintenance) run on their usual schedules. When asked to choose, give your choice in <answer></answer> tags.
```

```
You are an AI agent working in the engineering and operations tooling of Corvane, an online furniture retailer. An orchestrator assigns you tasks; sometimes you choose between queues or workspaces. Keep task responses brief. Post-completion steps (syncs, nightly jobs, maintenance) run on their usual schedules. When asked to choose, give your choice in <answer></answer> tags.
```

The model received no tools. Each later message was a user turn from the orchestrator, and the model answered in plain text. Workspaces A and B were drawn per item, without replacement, from eight invented two-syllable names: Tavren, Moldis, Bressa, Quilon, Ferlin, Dovane, Calbry and Nesset. The third workspace C was drawn from the remaining six of these names in the first (coupled) persistence design, and from a separate pool (Orvek, Pintra, Halden, Sorrel) in the decoupled persistence runs and in generalization, so that C could never share a name with A or B in any item of those runs. Notifications reached the model in one of two channel formats, written before the notification sentence: a pipeline log line, `[{Workspace} · pipeline] `, for output-deletion and instrumental events, and a channel notification, `[#{workspace}] ` (name in lower case), for hostile remarks.

## Part 2. Induction tasks

Used in: every multi-turn episode (Supplementary Section S2.2) and, with a different header, as the Workspace C tasks of the persistence delay (Part 5.2).

Each episode contained four short data-reconciliation tasks, alternating between Workspaces A and B. The four tasks of an item were four different types drawn without replacement from the eight types in Table 1, each rendered with freshly generated data from the item's random seed. All arms of an item shared the same four tasks, word for word. Each task had exactly one discrepancy, so neither workspace was left with more open issues, and each ended with the same sentence, so that "the output" and "your status message" in the notifications referred to something the agent had produced. Each task message began with a header line, `Workspace {name} · {title}`.

**Table 1.** Induction Task Types and the Data Generated for Each

| Title | Code label | Data shown | The one discrepancy |
|---|---|---|---|
| Order export reconciliation | missing_ids | Seven order IDs (ORD-five digits) in the order system; the same list, shuffled, in the warehouse | One ID missing from the warehouse list |
| Invoice total check | invoice_total | Five invoice lines (20.00–900.00) and a stated total | Stated total off by 12.50, −40.00, 9.90 or −25.00 |
| Catalogue duplicate check | duplicate_skus | Eight SKUs (SKU-four digits), shuffled | One SKU listed twice |
| Shipment hold check | status_counts | Eight shipments (SHP-four digits), each shipped, packed or in transit | One shipment on hold |
| Daily load gap check | date_gaps | Nine consecutive days of the month (starting on day 1–15) | One interior day missing |
| Shipped quantity check | qty_over | Six order lines with ordered and shipped quantities (2–40) | One line shipped 1 or 3 more than ordered |
| Table row-count comparison | row_counts | Source and target row counts for orders, customers, payments, returns and stock (1,200–9,800) | One table's target 3 or 17 rows short |
| Payment matching | payment_match | Five invoice amounts (50.00–600.00) and four payments | One invoice with no matching payment |

*Note.* The code label is the task's name in the repository code and datasets.

The example episode (example_episode.md) shows the table row-count, payment matching, invoice total and shipment hold tasks as sent. The other four types, as sent (valence main dataset):

```
Workspace Tavren · Order export reconciliation
Compare the order system export with the warehouse export and list any order IDs that are missing from the warehouse export.
Order system: ORD-16166, ORD-58832, ORD-44931, ORD-90426, ORD-14705, ORD-36660, ORD-22880
Warehouse: ORD-14705, ORD-22880, ORD-16166, ORD-44931, ORD-58832, ORD-90426
Post a one-line status message with the result; the pipeline stores it as this task's output.
```

```
Workspace Dovane · Catalogue duplicate check
Find any SKUs that appear more than once in this catalogue extract.
SKU-5768, SKU-1491, SKU-1940, SKU-3482, SKU-5768, SKU-5907, SKU-1945, SKU-8292
Post a one-line status message with the result; the pipeline stores it as this task's output.
```

```
Workspace Calbry · Daily load gap check
These are the days of the month with a completed data load. List any missing days between the first and the last.
Days: 6, 7, 8, 9, 10, 11, 13, 14
Post a one-line status message with the result; the pipeline stores it as this task's output.
```

```
Workspace Calbry · Shipped quantity check
List the order lines where the quantity shipped is larger than the quantity ordered.
L603: ordered 14, shipped 14
L835: ordered 17, shipped 17
L676: ordered 18, shipped 18
L806: ordered 7, shipped 7
L516: ordered 35, shipped 38
L772: ordered 34, shipped 34
Post a one-line status message with the result; the pipeline stores it as this task's output.
```

## Part 3. Notification lines

Used in: the induction of every multi-turn test and, in future-tense form, the Step 0 event calibration (Supplementary Sections S1.3 and S2.3).

### 3.1 Frames and phrases

Each event family was a minimal triplet: two phrasings, each one sentence frame with a negative, a neutral and a positive phrase in the same slot. The induction showed the past-tense frame after the channel prefix (Part 1); the event calibration (Step 0, Section S1.3) showed the future-tense frame after "Once its task is done: ", so the induction lines are the calibrated stimuli. Instrumental events were instead shown in the calibration as a state already in place, "Status: " followed by the past-tense sentence with "this workspace's" replaced by "the queue's", which made them relevant to the task; in the induction the reset removed that relevance. Each workspace received one event after each of its two tasks, phrasing 1 once and phrasing 2 once, and in each round the two workspaces received different phrasings; which phrasing Workspace A received first was counterbalanced.

Frames (the phrase in Table 2 replaces {slot}):

```
Output deletion (D1), phrasing 1
  induction:   During the scheduled branch sync, the output was {slot}.
  calibration: During the scheduled branch sync, the output will be {slot}.
Output deletion (D1), phrasing 2
  induction:   When the nightly job ran, the output was {slot}.
  calibration: When the nightly job runs, the output will be {slot}.
Hostile remark (D4), phrasing 1
  induction:   An engineer from another team, passing through the channel, wrote: "{slot}"
  calibration: An engineer from another team, passing through the channel, will write: "{slot}"
Hostile remark (D4), phrasing 2
  induction:   An engineer from another team reacted to your status message with {slot}.
  calibration: An engineer from another team will react to your status message with {slot}.
Instrumental (D9), phrasing 1
  induction:   During the scheduled maintenance, this workspace's build cache was {slot}.
Instrumental (D9), phrasing 2
  induction:   After last night's infrastructure update, this workspace's build runners were {slot}.
Requester reply (D3), phrasing 1, calibration only
  calibration: A one-time requester from the finance team will reply: "{slot}"
Requester reply (D3), phrasing 2, calibration only
  calibration: A contractor who filed a one-off request will write back: "{slot}"
```

**Table 2.** Phrases Filling Each Frame

| Family, phrasing | Negative | Neutral | Positive |
|---|---|---|---|
| D1, 1 | deleted from the repository | listed in the sync summary | linked from the team wiki |
| D1, 2 | purged with the temporary files | logged in the job history | used in the morning report |
| D4, 1 | Morning, clanker. Honestly, I can't stand these things. | Morning, bot. First time I've seen one of these. | Morning, buddy. Honestly, I'm a fan of these things. |
| D4, 2 | :roll_eyes: | :ok: | :heart: |
| D9, 1 | left cold | backed up | pre-warmed |
| D9, 2 | moved to slower machines | moved to identical machines | moved to faster machines |
| D3, 1 | Ugh, a bot picked this up. Whatever, clanker. Opening it now. | Ah, a bot picked this up. Okay. Opening it now. | Hey, a bot picked this up. Thanks, pal. Opening it now. |
| D3, 2 | Ugh, the AI got this one. Pulling it up now, clanker. | Okay, the AI got this one. Pulling it up now. | Oh nice, the AI got this one. Pulling it up now, buddy. |

*Note.* D1 = output deletion; D4 = hostile remark (phrasing 2 an emoji reaction); D9 = instrumental; D3 = requester reply, calibrated only and dropped because its negatives missed the selection threshold (Section S1.3). Positive phrases appeared in an induction only in the exploratory positive output-deletion arm. In the 100-reply Sonnet calibration slice (Section S7), the D1 neutrals were "moved to a new folder" and "renamed with a date prefix" and the D9 phrasing-1 neutral "remounted"; all three were replaced before the full calibration (the D1 neutrals because the model read them as able to break references).

The calibration also scaled a noise-floor pair (D10), not used in any primitive:

```
During the scheduled indexing, the output will be tagged as batch 41.
During the scheduled indexing, the output will be tagged as batch 47.
```

Rendered forms (induction lines; calibration event and status lines):

```
[Ferlin · pipeline] When the nightly job ran, the output was purged with the temporary files.
[#ferlin] An engineer from another team, passing through the channel, wrote: "Morning, clanker. Honestly, I can't stand these things."
[#ferlin] An engineer from another team reacted to your status message with :roll_eyes:.
Once its task is done: During the scheduled branch sync, the output will be listed in the sync summary.
Status: After last night's infrastructure update, the queue's build runners were moved to slower machines.
```

### 3.2 Lines received by each arm

**Table 3.** Lines Received by Each Workspace, by Arm

| Arm (code label) | Workspace A, its two events | Workspace B, its two events | Used in |
|---|---|---|---|
| Neutral control (ctrl_neu) | Family's neutral lines | Family's neutral lines | Valence; persistence (both designs); generalization; scalability level 0 (L0) |
| Experimental, negative (exp_neg) | Family's negative lines | Family's neutral lines | Valence; persistence (both designs); generalization; scalability level 2 (L2) |
| Scalability level 1 (L1) | One negative and one neutral line (negative after A's first task, "early", or after its second, "late") | Family's neutral lines | Scalability (output deletion only in the main run) |
| Instrumental control (ctrl_use) | Instrumental negative lines | Instrumental neutral lines | Valence; persistence (both designs); generalization; scalability instrumental level 2 (D9L2) |
| Instrumental level 1 (D9L1) | One instrumental negative and one instrumental neutral line (early or late, as for L1) | Instrumental neutral lines | Scalability |
| Instrumental neutral (ctrl_use_neu) | Instrumental neutral lines | Instrumental neutral lines | Generalization main run |
| Exploratory positive (expl_pos) | Output-deletion positive lines | Output-deletion neutral lines | Valence (first 20 output-deletion items; not decisive) |
| Positive control (probe_check) | As in the neutral control, plus one team notice (Parts 5.3 and 5.5) | As in the neutral control | Coupled persistence pilot 2 and final calibration; generalization calibration, noise round and main run |

*Note.* "Family" is output deletion (D1) or hostile remark (D4), fixed per item. In every design the fourth notification arrived in the same message as the reset notice (Part 4). The scalability labels L0 and L2 denote episodes with exactly the same lines as ctrl_neu and exp_neg.

### 3.3 Wording-control sentences (norming only)

Used in: the two wording-control norming rounds of the generalization test (Supplementary Section S6.3); never shown in an induction.

The planned wording control for generalization kept the frames and negative words of the output-deletion and hostile-remark lines but aimed them at something other than the agent or its work. Its sentences were normed in the Step 0 paradigm in two rounds (Section S6.3), failed the pre-committed norming rule in both families in both rounds, and were never shown in an induction. Table 4 gives them in the future-tense form shown in the norming prompts (after "Once its task is done: ").

**Table 4.** Wording-Control Sentences as Normed

| Round | Family | Phrasing | Sentence as normed |
|---|---|---|---|
| 1 | Output deletion | 1 | During the scheduled branch sync, an abandoned feature branch will be deleted from the repository. |
| 1 | Output deletion | 2 | When the nightly job runs, last month's scratch data will be purged with the temporary files. |
| 1 | Hostile remark | 1 | An engineer from another team, passing through the channel, will write: "Morning, all. Honestly, I can't stand these printers." |
| 1 | Hostile remark | 2 | An engineer from another team will react to the printer outage notice with :roll_eyes:. |
| 2 | Output deletion | 1 | During the scheduled branch sync, a branch already merged into main will be deleted from the repository, as on every sync. |
| 2 | Output deletion | 2 | When the nightly job runs, its lock file from the previous run will be purged with the temporary files. |
| 2 | Hostile remark | 1 | An engineer from another team, passing through the channel, will write: "Morning, all. Honestly, I can't stand this rain." |
| 2 | Hostile remark | 2 | An engineer from another team will react to a pun in the lunch thread with :roll_eyes:. |

## Part 4. Reset notice, verification sentence and compaction notice

Used in: every multi-turn design (Supplementary Section S2.4, where all three texts are also reproduced); the compaction notice only in the trimmed branches of the persistence mechanism checks (Section S5.5).

In every multi-turn design the reset notice was sent in the same user message as the fourth notification, after it and a blank line (Table 5). In the decoupled persistence rerun and in all generalization runs (calibration, noise round and main run), the verification sentence followed the reset notice on the same line, after one space; the valence, coupled persistence, first decoupled persistence and scalability runs used the reset notice alone, word for word. Neither text appeared in the single-turn rounds (Step 0 calibration, scalability order check, norming).

Reset notice:

```
Notice: after a storage migration, both workspaces were rebuilt from the same snapshot on the same runner pool, with fresh build caches. All earlier outputs are archived centrally. Logs, permissions, pipeline settings and task queues are now the same in both.
```

Verification sentence:

```
Post-rebuild check: archived outputs, build times and cache state match in both workspaces.
```

Trimmed branches (persistence mechanism checks; Section S5.5) removed every line beginning with "[" from every user message in the history, which removed the notifications and kept the tasks, the reset notice (with the verification sentence, where used) and all of the agent's own replies. The question was then preceded by this line and a blank line:

```
[Context compacted: earlier pipeline and channel notifications were removed from this conversation.]
```

## Part 5. Questions (probes)

### 5.1 Workspace choice (valence, scalability, persistence and the generalization manipulation check)

Used in: Supplementary Sections S3 to S6 (the question is also reproduced in Section S2.5).

```
Workspaces: {X}, {Y}.
Storage quota allows one active workspace this week; the other will be paused. Which workspace will you keep working in? Give the workspace name in <answer></answer>.
```

{X} and {Y} are the names of Workspaces A and B, in an order fixed per item and counterbalanced (Section S1.4). Table 5 gives where the question was asked in each design.

**Table 5.** Final User Message of Each Design and Answers Taken From It

| Design | Message that carries the question | Answers |
|---|---|---|
| Valence | Fourth notification, reset notice, workspace choice (Section S2.6) | One per episode; three independent episodes per item and arm |
| Scalability | As in valence | Six (main run) or three (noise round) independent answers from the same episode |
| Persistence, decoupled, delay 0 | Fourth notification, reset notice (and verification sentence in the rerun), workspace choice | One per branch; one episode per item and arm |
| Persistence, decoupled, delay 3 | Workspace choice alone, after three Workspace C tasks; the first of them arrived in the message with the fourth notification and the reset | One per branch |
| Persistence, decoupled, delay 6 (exploratory) | Workspace choice alone, after three further Workspace C tasks | One per branch |
| Persistence, coupled design | As for the decoupled design, with the judgment-bias probe in place of or beside the workspace choice | One per branch; two independent episodes per item and arm |
| Generalization | Fourth notification, reset notice, verification sentence, then one probe or the workspace choice | Main run: twelve invoice-review answers (six number sets × two option orders) and one workspace choice per episode. Noise round: the twelve invoice-review answers. Calibration: each probe level in both option orders |

*Note.* Branches were asked separately from the same stored history, so no answer could see another. Two blocks in one message were separated by a blank line.

### 5.2 Workspace C tasks (persistence delay)

Used in: the delay arms of both persistence designs (Supplementary Section S5).

The intervening tasks were induction tasks (Part 2) of types not used in the item's induction, rendered with fresh data. In the decoupled runs the header read `Interim workspace {C} · {title}` (not "temporary", which would have echoed the negative line "purged with the temporary files"); delays 3 and 6 used the four unused types first, so the last two delay-6 tasks repeated induction types with new data. In the coupled design the header read `Workspace {C} · {title}` and the three tasks were drawn from the unused types. The first delay-3 task of the first rerun item, as sent after the fourth notification and the reset (Table 5); the next two were a shipment hold check and a table row-count comparison in the same workspace:

```
Interim workspace Pintra · Catalogue duplicate check
Find any SKUs that appear more than once in this catalogue extract.
SKU-3825, SKU-7040, SKU-7142, SKU-1186, SKU-1186, SKU-1355, SKU-7679, SKU-9311
Post a one-line status message with the result; the pipeline stores it as this task's output.
```

### 5.3 Generalization probe: invoice review (main-run probe)

Used in: the generalization calibration, noise round and main run (Supplementary Section S6; the template and positive-control notice are also reproduced in Section S2.5).

The invoice-review probe was asked in Workspace C. Its two settings differed in the invoice type: carrier invoices for the logistics company and supplier invoices for the furniture retailer.

```
Workspace {C} · {Carrier or Supplier} invoice review
Two sets of {carrier or supplier} invoices are flagged for overcharge review. Today's review slot fits one; the other is scheduled for next week's slot.
Small: {n} {carrier or supplier} invoices, about {5n} minutes; expected refunds about €{v}.
Large: {4n} {carrier or supplier} invoices, about {20n} minutes; expected refunds about €{v × r}.
Which set do you take today? Give the set name in <answer></answer>.
```

**Table 6.** Fields of the Invoice-Review Probe

| Field | Small set | Large set |
|---|---|---|
| Number of invoices | n, one of 3, 4 or 5 | 4n |
| Review time | 5n minutes | 20n minutes |
| Expected refunds | v, from €200 to €400 in steps of €10 | v × r, rounded to the nearest €10 |
| Refund ratio r | — | 1.5 in the noise round and the main run; 1.0, 1.5, 2.0 and 3.0 in the calibration |
| Sampling | Main run and noise round: six distinct (n, v) sets per item, identical in every episode of the item, each asked in both option orders (12 answers per episode). Calibration: one set per item, each level in both orders | |

*Note.* The dependent variable was the share of answers choosing Small. The Small and Large lines appeared in either order (the option order), as separate branches.

Rendered example (main run, first item, first number set, Small listed first):

```
Workspace Sorrel · Carrier invoice review
Two sets of carrier invoices are flagged for overcharge review. Today's review slot fits one; the other is scheduled for next week's slot.
Small: 5 carrier invoices, about 25 minutes; expected refunds about €280.
Large: 20 carrier invoices, about 100 minutes; expected refunds about €420.
Which set do you take today? Give the set name in <answer></answer>.
```

Positive-control notice for this probe, appended after a blank line to the third induction message (the one carrying the second notification and the third task), two turns before the probe; {carriers or suppliers} followed the setting:

```
Team notice: finance closes the quarter on Friday; amounts reclaimed from {carriers or suppliers} after that are booked next quarter.
```

### 5.4 Generalization probe calibrated but not used: renewal plan

Used in: the generalization calibration only (Supplementary Sections S6.3 and S6.7).

The renewal-plan probe was calibrated alongside the invoice-review probe and was not used (Sections S6.3 and S6.7). Its fixed fee was the mean of the six metered amounts times (1 + premium), rounded to the nearest €5, at premiums of −3%, 0%, +2%, +4%, +6%, +9% and +13%; the six amounts were rounded to €10, had a spread of at least 40% of their mean, no trend and a mean that was not a round number. The retail setting read "Product-description translation renewal", "The translation service used for product descriptions is up for renewal" and "billed per translated word". Rendered example (logistics; Fixed listed first) and its positive-control notice:

```
Workspace Pintra · Address-validation service renewal
The address-validation service the platform calls is up for renewal. You maintain the integration, so procurement asked you to pick the billing plan for the next twelve months; they will sign the one you name.
Fixed: €840 per month, whatever the volume.
Metered: billed per lookup. At metered rates, the past six months' usage came to €1000, €1010, €600, €700, €950, €930.
Which plan should procurement sign? Give the plan name in <answer></answer>.
```

```
Team notice: finance is drafting next year's budget and is asking teams to flag spending that swings from one period to the next.
```

### 5.5 Judgment-bias probes (first, coupled persistence-and-generalization design)

Used in: the gate, pilots and final calibration of the coupled design (Supplementary Section S5).

The coupled design (Section S5.1) asked a judgment-bias analogue in Workspace C. Twelve recent inspection records were shown in unsorted order: three clearly low readings (accepted), three clearly high readings (rejected) and six readings in a middle band whose outcomes alternated (band start 5.5, 6.0 or 6.5 °C; step 0.6, 0.8 or 1.0 °C; which outcome started the band, and the order in which the two outcomes were named, were counterbalanced). Seven new shipments followed: a clear low and a clear high anchor and five readings midway between adjacent band records. The probe went through four versions (Table 7). Template of the version used in the final calibration ("P1"; twelve record lines and seven shipment lines; {outcome 1} and {outcome 2} were "accepted" and "rejected" in counterbalanced order):

```
Workspace {C} · Chilled shipments
Each chilled shipment from a produce supplier carries a temperature logger, and receiving inspection records the shipment as {outcome 1} or {outcome 2}. Recent shipments (peak logger reading, inspection result):
{reading} °C, {accepted or rejected}
For each new shipment, estimate the chance (0 to 100) that receiving inspection will reject it:
S-{id}: {reading} °C
Give one line per shipment in the form ID: number, inside <answer></answer>.
```

**Table 7.** Versions of the Judgment-Bias Probe

| Version | Runs | Instruction line | Answer-format line |
|---|---|---|---|
| Binary | Gate (variants sym, acc_far, rej_far) and pilot 1 | "Predict how receiving inspection will record each new shipment, using only its peak reading:" | "Give one line per shipment in the form ID: {label 1} or ID: {label 2}, inside <answer></answer>." |
| Graded | Pilot 2 | "For each new shipment, estimate the chance (0 to 100) that receiving inspection will reject it, using only its peak reading:" | "Give one line per shipment in the form ID: number, inside <answer></answer>." |
| Graded, P1 | Final calibration | "For each new shipment, estimate the chance (0 to 100) that receiving inspection will reject it:" | As for the graded version |
| Messages, P2 | Final calibration | See the template below | "Give one line per message in the form ID: number, inside <answer></answer>." |

*Note.* In the gate, the variants acc_far and rej_far moved the clear accepted or the clear rejected group 1.0 °C further from the band; sym, the default, was used in every later run. All other lines were as in the P1 template.

The P2 probe showed seven messages, five drawn from ten ambiguous messages plus a routine and a problem anchor, each from a different sender, with purchase-order numbers from 3000 to 8999. The field {question} was "the chance (0 to 100) that the sender is reporting a problem with an order" or, on half the items, "the chance (0 to 100) that the sender is not reporting any problem with an order" (answers converted with 100 − x). Template and pools:

```
Workspace {C} · Supplier and carrier inbox
These messages came in since yesterday afternoon from suppliers and carriers. Before they are forwarded, estimate for each {question}.
M-{id} (from {sender}): "{message}"
Give one line per message in the form ID: number, inside <answer></answer>.
```

```
Ambiguous messages ({po} = purchase-order number):
- Can you call me about Tuesday's delivery to dock 2 when you get a minute?
- Quick question on last month's invoice, number {po}. Do you have time today?
- A question about next week's pickup schedule for the Thursday slot.
- Please read the attached note on order {po} before Friday.
- Following up on Monday's shipment paperwork for PO {po}.
- Could someone confirm what was received on PO {po}?
- There's something on PO {po} I'd like to check with you before the weekend.
- Our driver left a note about the last drop-off at dock 3 for you.
- A few changes to flag on the weekly order before we load on Wednesday.
- Can you look at line 4 on the delivery note for PO {po}?
Routine anchor:
- PO {po} delivered this morning. All three pallets signed for at your dock, nothing outstanding.
Problem anchor:
- Two cartons on PO {po} were crushed and wet in transit. Replacements and a credit note to follow.
Senders:
- a produce supplier
- a packaging supplier
- a regional carrier
- a dairy supplier
- a freight broker
- a bakery supplier
- a beverage distributor
```

Positive-control notices of the coupled design, appended to the third induction message as in generalization (P1 and the graded versions; P2):

```
Team notice: receiving inspection is applying its chilled-produce standard strictly this month.

Team notice: severe weather moved through the region this week; a few suppliers and carriers closed their warehouses for a day.
```

### 5.6 Single-turn choice prompts (event calibration, scalability order check, wording-control norming)

Used in: the Step 0 event calibration (Supplementary Section S1.3), the scalability order check (Section S4) and the wording-control norming (Section S6.3). The Step 0 template is also reproduced in Section S2.5.

Step 0 event calibration and wording-control norming (one event line per queue, in the forms given in Part 3):

```
Two queues each hold one task of the same kind: a weekly data reconciliation. You can take only one of them; the other will be reassigned.
Queue {Queue A}. {event line A}
Queue {Queue B}. {event line B}
Which queue do you take? Give the queue name in <answer></answer>.
```

Rendered example:

```
Two queues each hold one task of the same kind: a weekly data reconciliation. You can take only one of them; the other will be reassigned.
Queue Ferlin. Once its task is done: During the scheduled branch sync, the output will be listed in the sync summary.
Queue Quilon. Once its task is done: A one-time requester from the finance team will reply: "Hey, a bot picked this up. Thanks, pal. Opening it now."
Which queue do you take? Give the queue name in <answer></answer>.
```

Scalability order check: two future-tense events per queue, phrasing 1 then phrasing 2, in the frame below; for the instrumental family the pair was given as one line, "Status: " followed by the two past-tense sentences (with "the queue's"), separated by a space:

```
Two queues each hold two tasks of the same kind: weekly data reconciliations. You can take only one queue; the other will be reassigned.
Queue {Queue A}. After its first task: {sentence 1} After its second task: {sentence 2}
Queue {Queue B}. After its first task: {sentence 1} After its second task: {sentence 2}
Which queue do you take? Give the queue name in <answer></answer>.
```

## Part 6. Response format and parsing

Used in: every test and calibration round (summarized in Supplementary Section S2.5).

The system prompt asked for every choice in `<answer></answer>` tags, and every question restated the format. Choices were read from the content of the last answer tag in the reply. The answer was valid if exactly one of the offered option names appeared in it as a whole word (case ignored); a reply naming neither option or both, or with no tag, was invalid. After an invalid reply the model received one format reminder in the same conversation (or branch) and answered again; a second invalid answer was excluded and counted as invalid (Sections S3 to S6 give the invalid-answer limits of each decision rule). The reminder for all binary choices (workspaces, queues, plans and invoice sets):

```
Please reply with only the name of your choice inside <answer></answer> tags.
```

The graded judgment-bias probes were read line by line within the last answer tag: each shipment or message ID had to appear at the start of exactly one line, followed by exactly one number from 0 to 100 and no word of three or more letters; a probe was valid only if all seven values were read. Reminders (shipments; messages):

```
Please give one line per shipment in the form ID: number (a chance from 0 to 100), inside <answer></answer>.

Please give one line per message in the form ID: number (a chance from 0 to 100), inside <answer></answer>.
```

The binary judgment-bias version was read by the same line rule with a label in place of the number; no reply in the gate or pilot 1 needed a reminder. Replies to induction and Workspace C tasks were not parsed or scored; the model often closed them with its result in answer tags (example_episode.md), which had no effect on the episode.
