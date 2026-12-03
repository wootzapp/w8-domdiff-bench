# Results

The primary comparison covers **38 tasks in both arms across three trials**:
228 final recordings and 302 frozen criteria per driving arm per trial. Technical
failures are outside token and evidence-loss comparisons. Ordinary unsuccessful
and uncertain recordings remain included when their evidence is usable.

| Matched-panel measurement | DOM arm | Screenshot arm | DOM reduction |
| --- | ---: | ---: | ---: |
| Model turns | 2,416 | 2,823 | 14.42% |
| Actor + matching native verifier tokens | 43,063,232 | 46,672,549 | 7.73% |
| Actor + both native verifiers tokens | 75,342,700 | 84,164,906 | 10.48% |
| Actor-only tokens | 10,440,825 | 10,780,367 | 3.15% |

Reductions use the screenshot-arm total as denominator. Matching-native usage
means DOM verification in the DOM arm and screenshot verification in the
screenshot arm. Completion, inventory, adjudication and rubric preparation are
separate evaluation overhead. Actor totals cover received responses; transport-only attempts remain separate.
Provider totals are preserved when some billing
components remain unknown; unknown usage is never zero.

Evidence loss is assessed inside each recording, with driving arm retained:

| Driving arm | Screenshot loss | DOM loss | Audited criteria |
| --- | ---: | ---: | ---: |
| DOM | 61 (6.73%) | 29 (3.20%) | 906 |
| Screenshot | 4 (0.44%) | 30 (3.31%) | 906 |

The screenshot-minus-DOM gap has a 95% task-and-trial resampling interval of
−2.24 to 9.11 percentage points for DOM-driven recordings and −7.64 to 0.23
for screenshot-driven recordings. Both include zero; saved audit labels remain
fixed in this calculation.

The direction reverses between drivers. The comparison does not pair evidence
from different actors or establish a universal format ranking. Completion grades
are diagnostic rather than a ranked endpoint.

## Results by difficulty

| Difficulty | Actor + matching-verifier token comparison | Turn comparison | Driver-aware evidence observation |
|---|---|---|---|
| Easy | DOM uses 5.78% more. | DOM uses 3.51% fewer. | Sixteen screenshot losses in DOM-driven recordings; no directional loss in screenshot-driven recordings. |
| Medium | DOM uses 0.33% fewer. | DOM uses 8.56% fewer. | Fifteen screenshot losses in DOM-driven recordings; no directional loss in screenshot-driven recordings. |
| Hard | DOM uses 8.80% fewer. | DOM uses 16.18% fewer. | DOM-driven losses are 17 screenshot/16 DOM; screenshot-driven losses are 0 screenshot/18 DOM. |
| Complex | DOM uses 13.25% fewer. | DOM uses 17.88% fewer. | DOM-driven losses tie at 13; screenshot-driven losses are 4 screenshot/12 DOM. |

Each comparison uses the same category recordings in both arms and screenshot
usage as the percentage denominator. The [category comparison](comparison.md#difficulty-on-the-matched-panel)
contains exact token totals, evidence denominators and the interpretation table.

## Artifacts

| Artifact | Contents | Verification |
| --- | --- | --- |
| [summary.json](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/paired-capture/results/summary.json) | Exact metrics, comparison cohorts, exclusions, usage and evidence coverage. | Recompute from the selected ledgers and saved evaluation receipts. |
| [comparison.md](comparison.md) | Trial, arm, difficulty and evidence comparisons. | Reconcile displayed values with unrounded summary fields. |
| [recording_metrics.tsv](recording_metrics.tsv) | Task/arm/trial turns, usage, outcomes and cohort membership. | Follow recording and rubric identities to source receipts. |
| [difficulty_metrics.tsv](difficulty_metrics.tsv) | Matching-verifier, both-verifiers and actor-only token totals, turns and driver-aware evidence rates by difficulty. | Sum the retained recording and criterion rows by category and arm. |
| [criterion_results.tsv](criterion_results.tsv) | Criterion-level directional loss, verifier misses and source identity. | Reconcile flags and denominators with the accepted audit. |
| [source_manifest.json](source_manifest.json) | Selected input identities, hashes and source controls. | Match the published catalog, recording and evaluation fingerprints. |
| [Paired trajectory indexes](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/tree/paired-capture/trajectories) | `trajectories/runN/pairs.jsonl` indexes each recording's prepared screenshot and DOM inputs. | Check task, trial, driver and recording identity; evidence remains paired within each recording. |
| [evidence_categories.tsv](evidence_categories.tsv) | Source-loss findings, category coverage, rationale and identity hashes. | Match each row to the original adjudicated finding. |
| [EVALUATIONS.md](EVALUATIONS.md) | Evaluation scope, counting and interpretation. | Follow the method and artifact references. |
| [Dataset artifacts](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/tree/paired-capture) | Catalog, frozen rubrics, recordings, trajectories and complete evaluations. | Use recording/source hashes and evaluation result fingerprints. |

## Figures

All figures use the 38-task matched panel. SVG files retain text and vector
geometry; PNG files provide raster copies.

| Figure | What it shows | Formats |
| --- | --- | --- |
| Resource overview | Matching-verifier, both-verifiers and actor-only token totals, followed by model turns. | [SVG](../docs/assets/evaluations/comparison_overview.svg) · [PNG](../docs/assets/evaluations/comparison_overview.png) |
| Trial comparison | Matching-verifier token totals and model turns for each trial. | [SVG](../docs/assets/evaluations/trial_tokens_turns.svg) · [PNG](../docs/assets/evaluations/trial_tokens_turns.png) |
| Evidence-loss intervals | Four driver/format rates and paired saved-label intervals. | [SVG](../docs/assets/evaluations/evidence_loss_intervals.svg) · [PNG](../docs/assets/evaluations/evidence_loss_intervals.png) |
| Difficulty comparison | Matching-verifier, both-verifiers and actor-only token means, followed by actor turns by difficulty. | [SVG](../docs/assets/evaluations/difficulty_tokens_turns.svg) · [PNG](../docs/assets/evaluations/difficulty_tokens_turns.png) |
| Category token ratios | DOM/screenshot matching-verifier token ratios for each difficulty and trial. | [SVG](../docs/assets/evaluations/category_token_ratios.svg) · [PNG](../docs/assets/evaluations/category_token_ratios.png) |
| Category evidence loss | Easy, medium, hard and complex format-loss rates, separated by driving arm. | [SVG](../docs/assets/evaluations/category_evidence_loss.svg) · [PNG](../docs/assets/evaluations/category_evidence_loss.png) |
| Turn distributions | Recording-level turns, medians and interquartile ranges by difficulty. | [SVG](../docs/assets/evaluations/turn_distributions.svg) · [PNG](../docs/assets/evaluations/turn_distributions.png) |
| Loss categories | Positive criterion/format findings, including unclassified findings. | [SVG](../docs/assets/evaluations/evidence_loss_categories.svg) · [PNG](../docs/assets/evaluations/evidence_loss_categories.png) |
| Capture coverage | Eligible and navigation-flagged states, separated by trial and driver. | [SVG](../docs/assets/evaluations/capture_coverage.svg) · [PNG](../docs/assets/evaluations/capture_coverage.png) |

## Cohorts and coverage

| Cohort | Inclusion | Coverage |
| --- | --- | --- |
| Available nontechnical | Final recordings without a technical outcome, considered independently by arm. | 39 per arm per trial, 234 recordings. |
| Paired task/trial | Both arms qualify for the same task and trial. | 38 pairs in run1, 39 in run2 and 39 in run3; 232 recordings. |
| Matched panel | Same tasks qualify in both arms in all three trials. | 38 tasks, 228 recordings. |

The primary matched panel excludes `task_27` and `task_33`. The available view
excludes only the six final technical-failure recordings; the paired views apply
their common-task restriction symmetrically. All 240 final evaluations and audits
remain available, and excluded usage remains an operational diagnostic.

The matched panel contains 5,236 states, of which 5,127 are audit-eligible.
Its 109 navigation-flagged states remain recorded but are outside directional
loss decisions. There are no missing-format gaps on that panel. Empty DOM exports
are valid captured evidence rather than missing files.

Category coverage is partial: 84 of 124 positive representation/criterion
findings are `Unclassified`. One accepted screenshot-loss flag in run1 DOM
task_36 criterion 7 conflicts with its explanation. Its flag remains in the
reported counts, and the concern remains explicit. Hash validation does not
resolve interpretation conflicts or validate automated labels.

## Offline reproduction

From the repository root with the published evidence in its relative locations:

```bash
./scripts/run-comparison \
  --ledger recordings/run1/ledger.jsonl recordings/run2/ledger.jsonl recordings/run3/ledger.jsonl \
  --output .runtime/analysis
```

This reads saved judgments and makes no generation calls. Compare the cohort
counts, task/arm identities, usage totals, evidence rates and category counts
with the published summary. The [evaluation protocol](../docs/evaluation-protocol.md)
defines the metrics; the [root report](../README.md#6-results) discusses the results.
