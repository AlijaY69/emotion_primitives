# S8. Extended Notes to Table 4

This section gives the full note to Table 4 of the main text (the indicators of Butlin et al., 2023, applied to the reference cases and the hard negative) and the reasons for individual codes, labelled by indicator and case. The main-text note retains only the coding standard, the code definitions and the justifications of the LLM’s Met and Not met codes.

## S8.1 Full Table Note

Cells report whether each indicator is met by rats, by subject 2 of Shewmon et al. (1999), and by current Transformer-based large language models (LLMs). All three are coded on the same standard: an indicator is met only where there is functional or behavioral evidence for it, and the absence of the tissue in which a theory places a function counts as no evidence rather than as evidence of absence. For the LLM, the architecture specifies the computation itself, so architectural evidence can show an indicator to be absent; in biological systems, tissue location is only a proxy for function. Evidence for the LLM column comes from studies of recent frontier models closely related to the model triangulated here; Butlin et al. (2023) is cited only for architectural points that have not changed since 2023. Met = supported by evidence; Partly met = only one component of a conjunctive indicator is supported; Debated = the evidence is weak, partial or conflicting; Not met = absent or contradicted; No evidence = not examined or not testable in the available literature. Unresolved = Debated, Partly met or No evidence. Indicators are grouped by why they fail to separate the reference cases from the hard negative (see text). The two parts of AE-1 are listed separately but counted as one indicator, met when its basic requirement is met. RPT = recurrent processing theory; GWT = global workspace theory; HOT = higher-order theory; AST = attention schema theory; PP = predictive processing; AE = agency and embodiment.

## S8.2 Reasons for Individual Codes

**GWT-2, rat (Met).** In rats, spatial cues produce benefits for validly and costs for invalidly cued targets (Ward & Brown, 1996), indicating selective attention with limited capacity.

**GWT-2, subject 2 (Debated).** Subject 2 oriented selectively toward sounds, and Merker (2007) proposes a midbrain bottleneck for target and action selection, but neither has been tested as a limited-capacity workspace.

**GWT-2 and GWT-3, LLM (Met).** In Claude Sonnet 4.5, with key results corroborated in Haiku 4.5 and Opus 4.5, verbalizable representations form a limited-capacity subspace whose contents are broadcast to many downstream computations, within a single feedforward pass rather than through recurrence (Gurnee et al., 2026).

**GWT-4, LLM (Debated).** Instructions can raise a concept’s presence in the workspace, but control is imperfect, and sequential querying of modules was not tested (Gurnee et al., 2026).

**RPT-2, subject 2 (Debated).** Recognition of familiar people by voice and touch implies organized percepts, but how they are generated is unknown.

**RPT-2, LLM (Debated).** Models describe complex scenes but fail basic multi-object binding tasks (Campbell et al., 2024).

**HOT-2 and HOT-3, LLM (Debated).** Models show weak, unreliable monitoring of their own states and limited use of confidence to guide decisions (Ackerman, 2026; Lindsey, 2026).

**AST-1, LLM (Not met).** Self-attention includes no model of attention itself (Butlin et al., 2023); attention schemas have been added to small transformers experimentally but not found in LLMs (Farrell et al., 2024).

**RPT-1, LLM (Debated).** Transformers are not recurrent within a forward pass, but chain-of-thought generation approximates recurrence across steps (Zhang et al., 2024).

**GWT-1, LLM (Debated).** Attention heads can be read as modules (Butlin et al., 2023), but no separable input processors are evident (Gurnee et al., 2026).

**PP-1, LLM (Not met).** Predictive coding is a form of algorithmic recurrence (Butlin et al., 2023), which Transformers lack within a forward pass; next-token prediction does not pass prediction errors back to update input representations during processing.

**HOT-4, rat (Partly met).** Smoothness is supported by rodent amygdala coding; sparseness is not established.

**HOT-4, LLM (Partly met).** Deep neural networks use smooth representation spaces (Butlin et al., 2023); sparseness is not established.

**AE-1 agency, LLM (Met).** Frontier models are trained with reinforcement learning, including to use tools whose outputs affect later inputs (OpenAI, 2025); training details for the triangulated model are not public.

**AE-1 competing goals, LLM (Debated).** Reinforcement-learning fine-tuning balances competing objectives, such as helpfulness and harmlessness, but combines them into a single reward rather than separately weighted drives (cf. Dulberg et al., 2023).

**AE-2, subject 2 (Debated).** Orienting toward sound sources is consistent with, but does not demonstrate, a model of output-input contingencies (Merker, 2007).

**AE-2, LLM (Not met).** The triangulated model has no body; vision-language-action models control robots but are not described as modeling the consequences of their actions (Gemini Robotics Team, 2025).

