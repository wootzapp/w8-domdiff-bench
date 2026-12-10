# w8-domdiff-bench Results

The [technical report](technical-report.md) presents the study design,
measurement formulas, execution results, evidence-loss analysis and limitations.
It covers aggregate and difficulty-level findings without a task-by-task table.
The [project README](../README.md) provides the broader study and related work.

## Numerical artifacts

| Artifact | Contents |
|---|---|
| [Recording metrics](recording_metrics.tsv) | Task, arm and trial usage, model turns and comparison-cohort membership. |
| [Observation sizes](representation_sizes.tsv) | Per-arm and pooled artifact counts, stored bytes, means, medians and percentiles. |
| [Evidence categories](evidence_categories.tsv) | All 70 counted primary source-loss annotations, finding identities and rationale. |
| [Evidence sensitivity](evidence_sensitivity.tsv) | Unscoped and defined-scope counts, rates and affected-task/criterion-label coverage, including each leave-one-task-out view. |
| [Full summary](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/summary.json) | Unrounded measurements, comparison cohorts and coverage. |
| [Criterion results](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/criterion_results.tsv) | Original source-loss and verifier-miss flags, plus the counted loss flags used by the metric. |
| [Difficulty metrics](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/difficulty_metrics.tsv) | Per-category token scopes, turns and evidence rates. |
| [Available-cohort categories](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/available_evidence_categories.tsv) | All available nontechnical-audit category findings; comparison-cohort membership remains explicit. |
| [Dataset artifacts](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks) | Catalog, frozen rubrics, recordings, paired trajectories and evaluations. |

Token scopes appear in actor-plus-matching-verifier, actor-plus-both-verifiers,
then actor-only order. Validation calls appear in their native token usage units; we otherwise report tokens separately for judging and technical-attempt calls. The report retains the full matched cohort, paired
efficiency intervals and completion/outlier diagnostics. It presents unscoped reported losses
alongside the defined-scope results, with annotation provenance explicit.

In `criterion_results.tsv`, `screenshot_evidence_loss` and
`dom_model_evidence_loss` retain the automated source audit flags.
`screenshot_reported_source_loss` and `dom_model_reported_source_loss` apply
recorded human decisions; human-decision and validator columns retain provenance.
`screenshot_counted_loss` and `dom_model_counted_loss` identify findings of the
[counted evidence types](../docs/evidence-categories.md#categories) used by the
reported rates. Recording and difficulty tables use the counted metric, while
audited frozen criteria supply its denominator.

## Figures

Dark red identifies DOM and orange identifies screenshots. Driver panels remain
separate in evidence plots. Text labels, panel titles and marker patterns provide
additional identification. SVG and PNG versions contain the same measurements.

| Figure | SVG | PNG |
|---|---|---|
| Model turns and token scopes | [SVG](../docs/assets/evaluations/comparison_overview.svg) | [PNG](../docs/assets/evaluations/comparison_overview.png) |
| Trial comparison | [SVG](../docs/assets/evaluations/trial_tokens_turns.svg) | [PNG](../docs/assets/evaluations/trial_tokens_turns.png) |
| Directional evidence loss and intervals | [SVG](../docs/assets/evaluations/evidence_loss_intervals.svg) | [PNG](../docs/assets/evaluations/evidence_loss_intervals.png) |
| Resource use by difficulty | [SVG](../docs/assets/evaluations/difficulty_tokens_turns.svg) | [PNG](../docs/assets/evaluations/difficulty_tokens_turns.png) |
| Category token ratios | [SVG](../docs/assets/evaluations/category_token_ratios.svg) | [PNG](../docs/assets/evaluations/category_token_ratios.png) |
| Evidence loss by difficulty | [SVG](../docs/assets/evaluations/category_evidence_loss.svg) | [PNG](../docs/assets/evaluations/category_evidence_loss.png) |
| Turn distributions | [SVG](../docs/assets/evaluations/turn_distributions.svg) | [PNG](../docs/assets/evaluations/turn_distributions.png) |
| Evidence-loss categories | [SVG](../docs/assets/evaluations/evidence_loss_categories.svg) | [PNG](../docs/assets/evaluations/evidence_loss_categories.png) |
| Paired-state coverage | [SVG](../docs/assets/evaluations/capture_coverage.svg) | [PNG](../docs/assets/evaluations/capture_coverage.png) |
| Stored observation sizes | [SVG](../docs/assets/evaluations/representation_sizes.svg) | [PNG](../docs/assets/evaluations/representation_sizes.png) |

## Paper

The [paper PDF](paper/browser_observations_paper.pdf) and
[self-contained LaTeX source](paper/browser_observations_paper.tex) include all
figures. The source draws graphs with PGFplots and TikZ; it requires no separate
image files. The [figure PDFs](paper/browser_observations_figures/) provide
individual vector exports. On Overleaf, select the source as the main document
and use XeLaTeX.
With Tectonic installed, build it from the repository root:

```bash
cd results/paper
tectonic browser_observations_paper.tex
```

## Method and reproduction

The [runbook](../docs/runbook.md#compare-recorded-runs) gives the offline
aggregation command. The [evaluation protocol](../docs/evaluation-protocol.md)
defines validation and accounting, the [datacard](../docs/datacard.md) defines
settings, and the [architecture](../docs/architecture.md) describes the pipeline
and representation history.

Summary files contain aggregate metrics, coverage and source identities. Detailed
state receipts and citation diagnostics reside in the recording and evaluation
artifacts; recording and criterion tables provide their task/arm/trial identities.
