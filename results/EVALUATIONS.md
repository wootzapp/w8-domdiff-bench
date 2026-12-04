# Browser-Agent Evaluation

The `browser-agent-tasks` dataset contains 240 finalized `w8-core` recordings: 40 tasks, both DOM and
screenshot arms, and three trials. The `w8-domdiff-bench` pipeline supplies each final recording with common
paired completion, both native verifier results, an evidence inventory and
completed adjudication. The primary evidence and token comparison excludes technical
outcomes and uses the same 38 tasks in every arm and trial.

## Evaluation stages

| Stage | Model | Role in the reported measurements |
| --- | --- | --- |
| Paired completion | `gemini-3.6-flash` | Diagnostic criterion verdicts; not a ranked endpoint. |
| Native screenshot verifier | `gemini-3.5-flash-lite` | Screenshot rubric assessment and its separately accounted usage. |
| Native DOM verifier | `gemini-3.5-flash-lite` | DOM rubric assessment and its separately accounted usage. |
| Evidence inventory | `gemini-3.1-pro-preview` | Preliminary within-recording evidence findings. |
| Evidence adjudication | `gemini-4-argon` | Final directional loss and verifier-miss flags. |

The native `pro` profile uses `gemini-3.1-pro-preview` and has isolated outputs.
It is not mixed into the reported primary profile. All model stages use direct
GenerateContent requests. Configured and returned model IDs, generation settings,
validation attempts and usage remain in their call receipts.

## Source-loss interpretation

For each criterion, the audit compares the screenshot and DOM states from one
recording with the same task, rubric, executed history and verified URL timeline.
A fact present in one format and absent from the other can establish directional
loss. A fact absent from both is not detectable through this comparison. Native
verifiers overlooking available evidence produce separate verifier-miss flags;
a difference in their scores is not itself source loss.

States with both captures and no navigation during acquisition are eligible for
directional decisions. Empty DOM exports count as captured. Missing captures,
navigation flags and audit coverage remain explicit. Content/paint-instability
metadata is diagnostic rather than an additional eligibility rule.

## Accounting and exclusions

Technical-failure recordings are outside token/evidence comparisons. Ordinary
unsuccessful and uncertain recordings remain included. Actor-plus-matching-native usage, actor-plus-both-natives usage and actor-only
usage are distinct views. Every recorded native validation call remains in its stage's usage.
Completion, inventory, adjudication and rubric preparation are evaluation
overhead rather than actor tokens.

Provider-reported totals remain authoritative where component coverage is
partial. Cached input is a subset of input, and reasoning is a subset of output;
neither is added twice. Per-turn input and output use actor received-response
counts with known-usage coverage. Costs cannot be assumed exact solely because a
provider supplied a token total.

## Results and verification

The [results index](README.md) defines the three reporting cohorts and links the
[exact summary](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/summary.json), [comparison](comparison.md), and
[category findings](evidence_categories.tsv). The [root report](../README.md)
follows the study design through the recorded findings and limitations. The
[evaluation protocol](../docs/evaluation-protocol.md) specifies stage validation,
usage, eligibility and source bindings.

Source and category hashes establish artifact identity. They do not independently
validate model-generated findings. Partial category coverage and the known
run1 DOM task_36 criterion 7 flag/explanation conflict remain disclosed without
changing the saved decisions.
