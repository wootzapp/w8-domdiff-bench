# Browser-Agent Results Across Trials

The primary `w8-domdiff-bench` comparison uses the same 38 `browser-agent-tasks`
in the DOM and screenshot arms across all three trials.
Technical outcomes are excluded from token and evidence-loss measurements;
completion grades remain diagnostic. All figures below are reconstructed from
saved receipts without generation calls.

## Primary matched-panel execution

| Trial | Arm | Recordings | Turns | Actor + matching native | Actor + both natives | Actor total | Actor input | Actor output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| run1 | DOM | 38 | 867 | 15,279,673 | 26,704,249 | 3,770,412 | 3,270,446 | 499,966 |
| run1 | Screenshot | 38 | 1,112 | 17,178,645 | 30,883,759 | 4,227,397 | 3,666,864 | 560,533 |
| run2 | DOM | 38 | 854 | 14,576,938 | 25,549,965 | 3,555,058 | 3,093,569 | 461,489 |
| run2 | Screenshot | 38 | 847 | 14,676,836 | 26,516,102 | 3,216,458 | 2,768,222 | 448,236 |
| run3 | DOM | 38 | 695 | 13,206,621 | 23,088,486 | 3,115,355 | 2,697,800 | 417,555 |
| run3 | Screenshot | 38 | 864 | 14,817,068 | 26,765,045 | 3,336,512 | 2,859,704 | 476,808 |
| All trials | DOM | 114 | 2,416 | 43,063,232 | 75,342,700 | 10,440,825 | 9,061,815 | 1,379,010 |
| All trials | Screenshot | 114 | 2,823 | 46,672,549 | 84,164,906 | 10,780,367 | 9,294,790 | 1,485,577 |

DOM reductions against screenshot totals are 14.42% for turns, 7.73% for actor
plus matching native, 10.48% for actor plus both natives, and 3.15% for actor-only
tokens. Matching verification means `dom_model` in the DOM arm and
`screenshot_verifier` in the screenshot arm. Other judging stages stay separate.

![Category-level DOM/screenshot actor-plus-matching-verifier token ratios.](../docs/assets/evaluations/category_token_ratios.svg)

*Each cell compares one difficulty category and trial on the matched panel; 1× is equal usage. Colours indicate the lower-token arm, not completion quality. [PNG](../docs/assets/evaluations/category_token_ratios.png).*

## Primary matched-panel evidence

| Trial | Driving arm | Criteria | Screenshot loss | DOM loss | Screenshot verifier misses | DOM verifier misses |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| run1 | DOM | 302 | 20 (6.62%) | 9 (2.98%) | 25 (8.28%) | 26 (8.61%) |
| run1 | Screenshot | 302 | 3 (0.99%) | 9 (2.98%) | 27 (8.94%) | 35 (11.59%) |
| run2 | DOM | 302 | 21 (6.95%) | 9 (2.98%) | 26 (8.61%) | 23 (7.62%) |
| run2 | Screenshot | 302 | 1 (0.33%) | 11 (3.64%) | 28 (9.27%) | 33 (10.93%) |
| run3 | DOM | 302 | 20 (6.62%) | 11 (3.64%) | 26 (8.61%) | 27 (8.94%) |
| run3 | Screenshot | 302 | 0 (0.00%) | 10 (3.31%) | 17 (5.63%) | 24 (7.95%) |
| All trials | DOM | 906 | 61 (6.73%) | 29 (3.20%) | 77 (8.50%) | 76 (8.39%) |
| All trials | Screenshot | 906 | 4 (0.44%) | 30 (3.31%) | 72 (7.95%) | 92 (10.15%) |

The lower-loss format reverses with the driver. Pooling drivers gives 65
screenshot losses and 59 DOM losses out of 1,812 criterion observations, but
that pooled figure hides the difference between DOM-driven and screenshot-driven
trajectories. Verifier misses concern available evidence that was overlooked;
they are not source losses and are not independent correctness labels.

The saved-label calculation uses 20,000 paired task-then-trial bootstrap draws
with seed 0. Its 95% screenshot-minus-DOM gap intervals are −2.24 to 9.11
percentage points for the DOM driver and −7.64 to 0.23 for the screenshot driver.
Both include zero. The calculation does not measure annotation error. Of the
screenshot-driver draws, 3,639 have zero screenshot losses; their relative
reduction is undefined, but they remain in rate and rate-difference intervals.

## Difficulty on the matched panel

The [category metrics](difficulty_metrics.tsv) retain exact totals and evidence rates
for all four difficulty groups and both arms.

| Difficulty | Arm | Recordings | Turns | Actor + matching native | Actor + both natives | Actor tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| easy | DOM | 30 | 110 | 3,193,002 | 5,835,264 | 421,379 |
| easy | Screenshot | 30 | 114 | 3,018,392 | 5,843,888 | 378,827 |
| medium | DOM | 30 | 684 | 11,263,782 | 18,941,337 | 3,089,251 |
| medium | Screenshot | 30 | 748 | 11,301,460 | 20,586,543 | 2,784,616 |
| hard | DOM | 27 | 570 | 11,071,468 | 19,450,439 | 2,548,895 |
| hard | Screenshot | 27 | 680 | 12,139,390 | 21,742,815 | 2,610,175 |
| complex | DOM | 27 | 1,052 | 17,534,980 | 31,115,660 | 4,381,300 |
| complex | Screenshot | 27 | 1,281 | 20,213,307 | 35,991,660 | 5,006,749 |

Difficulty is a task-scope label, not a different execution limit. Ten easy and
ten medium tasks remain in the matched panel; nine hard and nine complex tasks
remain after the common-task restriction. Each appears in three trials per arm.

### Evidence by difficulty

| Difficulty | Driving arm | Criteria | Screenshot loss | DOM loss |
|---|---|---:|---:|---:|
| Easy | DOM | 189 | 16 (8.47%) | 0 (0.00%) |
| Easy | Screenshot | 189 | 0 (0.00%) | 0 (0.00%) |
| Medium | DOM | 204 | 15 (7.35%) | 0 (0.00%) |
| Medium | Screenshot | 204 | 0 (0.00%) | 0 (0.00%) |
| Hard | DOM | 264 | 17 (6.44%) | 16 (6.06%) |
| Hard | Screenshot | 264 | 0 (0.00%) | 18 (6.82%) |
| Complex | DOM | 249 | 13 (5.22%) | 13 (5.22%) |
| Complex | Screenshot | 249 | 4 (1.61%) | 12 (4.82%) |

![Category evidence-loss rates, keeping driver and format separate.](../docs/assets/evaluations/category_evidence_loss.svg)

*Every difficulty has two driving arms and two format-loss values within each arm. [PNG](../docs/assets/evaluations/category_evidence_loss.png).*

### Category observations

Token comparisons below include the actor and its matching native verifier.

| Difficulty | Token and turn observation | Evidence observation |
|---|---|---|
| Easy | DOM uses 5.78% more matching-verifier tokens despite 3.51% fewer turns; actor-only tokens are also higher. | Sixteen screenshot losses occur in DOM-driven recordings; the other three driver/format cells have no detected directional loss. |
| Medium | Matching-verifier tokens are nearly tied: DOM uses 0.33% fewer, with 8.56% fewer turns. Actor-only DOM usage is higher. | Fifteen screenshot losses occur in DOM-driven recordings; both formats have no detected loss in screenshot-driven recordings. |
| Hard | DOM uses 8.80% fewer matching-verifier tokens and 16.18% fewer turns. | DOM-driven format losses are close (17 screenshot, 16 DOM); screenshot-driven recordings have 18 DOM losses and no screenshot losses. |
| Complex | DOM has the largest matching-token reduction, 13.25%, and uses 17.88% fewer turns. | DOM-driven losses tie at 13 per format; screenshot-driven recordings have four screenshot losses and 12 DOM losses. |

These observations describe the retained corpus. A zero directional-loss count
does not establish complete evidence, and fewer tokens or turns do not establish
greater completion quality. Every percentage comparison uses screenshot usage
as denominator.

![Per-recording token scopes and actor turns by difficulty.](../docs/assets/evaluations/difficulty_tokens_turns.svg)

*Token panels appear in matching-verifier, both-verifiers and actor-only order; the fourth panel shows actor turns. [PNG](../docs/assets/evaluations/difficulty_tokens_turns.png).*

![Actor-turn distributions by difficulty and arm.](../docs/assets/evaluations/turn_distributions.svg)

*Every dot is a recording. Boxes show medians and interquartile ranges, with whiskers extending to observed values within 1.5× IQR. These distributions retain the variation behind mean turn counts. [PNG](../docs/assets/evaluations/turn_distributions.png).*

## Available nontechnical coverage

These totals consider each arm independently after excluding final technical
outcomes. Their task sets can differ, so the primary matched table is the arm
comparison reference. Each arm has 39 recordings per trial.

| Trial | Arm | Turns | Actor + matching native | Actor + both natives | Actor tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| run1 | DOM | 923 | 16,132,981 | 28,200,160 | 4,009,710 |
| run1 | Screenshot | 1,266 | 18,914,072 | 33,814,414 | 4,816,222 |
| run2 | DOM | 880 | 15,092,925 | 26,346,966 | 3,714,630 |
| run2 | Screenshot | 947 | 15,801,365 | 28,508,352 | 3,596,559 |
| run3 | DOM | 733 | 13,824,186 | 24,047,474 | 3,312,937 |
| run3 | Screenshot | 943 | 15,801,970 | 28,384,336 | 3,641,076 |

The paired task/trial view requires both arms to qualify for that task and
trial: 38 pairs in run1 and 39 in each of run2 and run3. Its exact metrics are in
[summary.json](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/summary.json), alongside the available and fully matched views.

## Diagnostic final outcomes

| Trial | Arm | Confirmed completion | Confirmed non-completion | Uncertain | Technical |
| --- | --- | ---: | ---: | ---: | ---: |
| run1 | DOM | 32 | 7 | 0 | 1 |
| run1 | Screenshot | 32 | 6 | 1 | 1 |
| run2 | DOM | 33 | 5 | 1 | 1 |
| run2 | Screenshot | 33 | 6 | 0 | 1 |
| run3 | DOM | 30 | 9 | 0 | 1 |
| run3 | Screenshot | 34 | 5 | 0 | 1 |

These labels are context rather than a ranked success-rate endpoint. Uncertain
grades remain distinct from failure. The six technical recordings are preserved
with their audits and cost receipts, while excluded from the measurement cohorts.

## Usage and judgment coverage

Actor response input/output usage is complete on the matched panel. Some native
calls report a total without a complete output-token split. Totals retain those
reported values and validation histories; unknown billing components remain
unknown rather than zero. Full judge-cost accounting is separate from the arm
comparison.

The matched panel contains 5,236 states and 5,127 audit-eligible states; 109
navigation-flagged states are outside directional decisions. There are no
missing-format gaps. Category coverage is partial: 84 of 124 positive findings
are unclassified. The accepted flag/explanation contradiction in run1 DOM
task_36 criterion 7 remains a disclosed review concern.

See the [results index](README.md), [evaluation notes](EVALUATIONS.md),
[category findings](evidence_categories.tsv) and
[evaluation protocol](../docs/evaluation-protocol.md) for definitions and provenance.
