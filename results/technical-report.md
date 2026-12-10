# Efficiency and Evidence Retention in Browser-Agent Evaluation: A Paired Audit of Screenshots and DOM

**w8-domdiff-bench · Technical report · WootzApp**

Efficiency is best assessed by comparing separate runs ostensibly attempting to achieve the same goal while retention of information is best assessed by comparing different representations available from the same run (e.g., making identical choices of where to navigate and how much to scroll). We undertake both types of assessment using w8-domdiff-bench. In particular, after actors browse with either DOM/reference or screenshot/coordinate policies, we assess efficiency using two verifiers that natively align with each actor policy as well as retention using an audit of information sources available in recordings. Assessments adhere to a common rubric that’s finalised prior to use.

The collection has 40 tasks, ten per difficulty, executed in both arms across
three trials. The primary panel contains the same 38 tasks in every arm and
trial: 228 recordings and 302 frozen criteria per driving arm per trial. Final
technical failures are excluded from efficiency and evidence-loss comparisons;
ordinary unsuccessful and uncertain recordings remain included. Completion is
reported as a diagnostic, not a ranked endpoint.

## Study design

Both arms use `gemini-3.8-flash`, MEDIUM thinking, a 200-turn cap and a
10,000-token output limit. The screenshot arm uses HIGH media resolution. The DOM arm targets executable
`agent-browser` references; the screenshot arm uses normalized coordinates.
Each attempt has a fresh browser profile, independent memory and its own action
history. Arm order alternates across tasks and trials.

Each recording receives the same frozen task rubric, common paired completion,
both native verifiers, evidence inventory and adjudication. The audit compares
only that recording's screenshots and DOM. Its two directional-loss values are
reported under the driving arm that produced the trajectory. The
[datacard](../docs/datacard.md) specifies models, controls and observation
boundaries; the [evaluation protocol](../docs/evaluation-protocol.md) specifies
stage validation and eligibility.

DOM-diff associates actions with changes between browser states. DOM-diff
Optimized, stored as `dom_model.txt`, organizes each captured state into compact
content, tables, controls and relationships. The
[representation and benchmark history](../docs/architecture.md#evolution-of-the-representation-and-benchmark)
traces this development through paired actor execution and evidence auditing.

## Measurement definitions

Let task `t`, trial `r`, driving arm `a` and evidence format `m` identify an
observation. Both `a` and `m` range over DOM (`D`) and screenshot (`S`), but they
serve different roles: the driver chooses actions, while the format identifies
one of that execution's saved representations.

### Comparison cohort

Let `e(t,r,a)` be one when a final recording exists with a nontechnical outcome.
For an explicitly chosen positive trial count `k`, the matched task set is

```math
\mathcal P=\{t:e(t,r,a)=1\ \text{for every }r\in\{1,\ldots,k\},\ a\in\{D,S\}\},
\qquad N_a=|\mathcal P|k.
```

Here, `k = 3`, `|P| = 38` and `N_a = 114`. The panel excludes `task_27` and
`task_33` symmetrically across arms and trials. Available nontechnical analysis
has 234 recordings; requiring both arms within each task/trial gives 116 pairs,
or 232 recordings. These are separate coverage views, not interchangeable totals.

### Model turns and token scopes

A model turn is one received actor response, including rejected proposals,
parse failures and termination. Failed transport attempts do not consume turns.
For recording `i`, let `J_i` be its received responses, `z_j` the reported total
tokens for response `j`, and `V_i^D` and `V_i^S` the two native verifiers' reported
token totals, including validation calls.

```math
M_i=|J_i|,\qquad A_i=\sum_{j\in J_i}z_j,
```

```math
T_i^{\mathrm{matching}}=A_i+V_i^{a_i},\qquad
T_i^{\mathrm{both}}=A_i+V_i^D+V_i^S,\qquad
T_i^{\mathrm{actor}}=A_i.
```

Token results appear in this order: actor plus matching verifier, actor plus
both verifiers, then actor only. Completion, inventory, adjudication, rubric
preparation and technical-attempt costs are separately accounted overhead.

For responses with known input `x_j` and output `y_j`, tokens per turn use their
respective known-usage response sets `J_i^x` and `J_i^y`:

```math
\overline x_i=\frac{\sum_{j\in J_i^x}x_j}{|J_i^x|},\qquad
\overline y_i=\frac{\sum_{j\in J_i^y}y_j}{|J_i^y|}.
```

Missing usage remains unknown; an empty known-usage set has no mean. Cached input
is part of input and reasoning is part of output. Neither is added twice. Native
provider totals remain authoritative when their component split is incomplete.

### Relative differences and plot scales

For comparable arm totals `X_D` and `X_S`, the DOM reduction is

```math
R_X=100\frac{X_S-X_D}{X_S}.
```

A negative reduction means greater DOM usage. Hence, it can be informative to separately summarize metrics pertaining to size of information pertaining to approaches, metrics pertaining to efficiency of interactions with websites, and overall usage metrics. Category means divide a category's
total by its recording count. Ratio heatmaps show `X_D / X_S` on a
`log2(X_D / X_S)` colour scale centred on equal usage.

### Directional evidence loss

The evidence categories were defined before the three runs. Individual findings are annotated using the same category definitions in both formats.

The defined-scope metric counts exact text and values, URLs, control states, table entries, label–value links, capture omissions and operative rules or conditions, using the same scope in both formats. Original automated audit responses remain intact. Reported flags use recorded human decisions where available and automated decisions otherwise; category annotations identify the counted findings. All audited frozen criteria remain in the denominator. We define source loss as at most one per criterion per source. Different criteria may still fail in each source, resulting in dual source-loss flags. Absence of loss flags does not imply agreement because evidence may be missing from both sources. Source losses are distinct from verifier misses, in which the verifier ignores or misunderstands evidence present in its source. The 52 outside-scope assignments comprise six screenshot-side and 46 DOM-side findings concerning definitions, causal explanations and methodological qualifications. Unscoped reported values accompany the defined-scope results. The criterion export preserves automated flags in `screenshot_evidence_loss` and `dom_model_evidence_loss`, reported source flags and human decisions separately; `screenshot_counted_loss` and `dom_model_counted_loss` contain the indicators used in the formulas below.

For criterion `c`, let `I_c` contain its required evidence items. For fully
annotated comparisons, let `h_{t,r,a,c,m}` be one when the source finding's primary
annotation meets a counted evidence type. Availability
`A(t,r,a,c,u,m)` is one when item `u` is supported at the criterion's required
specificity by format `m`, including the shared task, executed-action history and
verified URL timeline. The unscoped view sets `h = 1`; the defined-scope view uses
the annotation indicator. Directional loss in either stated view is

```math
\ell_{t,r,a,c,S}=h_{t,r,a,c,S}\,\mathbf1\{\exists u\in I_c:
A(t,r,a,c,u,S)=0\land A(t,r,a,c,u,D)=1\},
```

```math
\ell_{t,r,a,c,D}=h_{t,r,a,c,D}\,\mathbf1\{\exists u\in I_c:
A(t,r,a,c,u,D)=0\land A(t,r,a,c,u,S)=1\}.
```

For audited criterion observations `C_a` under driver `a`, the count, percentage
rate and screenshot-minus-DOM gap are

```math
L_{a,m}=\sum_{(t,r,c)\in C_a}\ell_{t,r,a,c,m},\qquad
p_{a,m}=100\frac{L_{a,m}}{|C_a|},\qquad
\Delta_a=p_{a,S}-p_{a,D}.
```

The gap is in percentage points. Relative DOM loss reduction is
`100 × (L_a,S − L_a,D) / L_a,S` when the screenshot count is positive and the
criterion denominators match. Each criterion contributes at most one loss per
format. Different required items can be lost on each side. Items missing from
both formats remain undetected by this directional measure.

### Coverage and uncertainty

An audit state is eligible when both formats were captured and no navigation
occurred during acquisition. A saved empty DOM export counts as present.

```math
Q_a=100\frac{\sum_{i:a_i=a}\#\{\text{audit-eligible states in }i\}}
{\sum_{i:a_i=a}\#\{\text{captured states in }i\}}.
```

We estimate uncertainty using task-then-trial bootstrapping (sample tasks with replacement, then sample trials within tasks; criteria and both sources move together), recomputing pooled rates and ∆ a from bootstrapped criteria-level losses (Equation 10), and usage differences from bootstrapped aggregated usage (Equation 7) using both actor conditions within task/trial bootstrap samples for computational efficiency. We use 20,000 bootstrap replicates (seed 0) and report empirical inclusive 2.5th and 97.5th percentiles as uncertainty intervals. For bootstrap statistic `b`,

```math
\mathrm{CI}_{95\%}(b)=\left[Q_{0.025}(b^{(1)},\ldots,b^{(20000)}),
Q_{0.975}(b^{(1)},\ldots,b^{(20000)})\right].
```

Rates for each representation format, as well as their relative reduction, are also computed from resampled counts of criteria. We used Python’s random.Random(0) pseudo-random number generator and computed percentiles with statistics.quantiles(..., n=40, method="inclusive") , taking the extreme values as bounds of 95% confidence intervals. For each agent, formats were kept paired. There were 3,639 iterations with no loss using screenshots for the screenshot-conditioned agent. We kept them when computing confidence intervals around (differences in) rates but excluded them for computing (undefined) confidence intervals around relative reductions.

## Execution efficiency

| Arm | Recordings | Model turns | Actor + matching verifier tokens | Actor + both verifiers tokens | Actor-only tokens |
|---|---:|---:|---:|---:|---:|
| DOM | 114 | 2,416 | 43,063,232 | 75,342,700 | 10,440,825 |
| Screenshot | 114 | 2,823 | 46,672,549 | 84,164,906 | 10,780,367 |
| DOM reduction | — | 14.42% | 7.73% | 10.48% | 3.15% |

![Matched-panel model turns and token scopes.](../docs/assets/evaluations/comparison_overview.svg)

*Screenshot totals are indexed to 100. Labels show measured totals. Dark red
identifies DOM and orange identifies screenshots throughout the paired charts.*

Mean turns per recording are 21.19 for DOM and 24.76 for screenshots. Mean actor
usage per turn is higher for DOM, 4,321.53 versus 3,818.76 tokens. Execution length and per-turn
context therefore describe different effects. Trial 2 has
slightly more DOM turns, although the aggregate across trials favours DOM.

### Actor and matching-verifier decomposition

| Arm | Actor tokens | Matching-verifier tokens | Captured states | Matching-verifier tokens per captured state |
|---|---:|---:|---:|---:|
| DOM | 10,440,825 | 32,622,407 | 2,413 | 13,519.44 |
| Screenshot | 10,780,367 | 35,892,182 | 2,823 | 12,714.20 |

Matching-verifier usage supplies 90.59% of the net matching-inclusive saving.
DOM retains fewer states but has a higher aggregate verifier-token/state ratio.
The ratio includes global stages and selection, so it is descriptive, not a
marginal per-state cost or a causal attribution to shorter trajectories.

### Distribution and diagnostic comparisons

| Measurement | Observed DOM reduction | Paired 95% interval |
|---|---:|---:|
| Actor + matching verifier | 7.73% | −15.18% to 24.78% |
| Actor + both verifiers | 10.48% | −9.90% to 25.97% |
| Actor only | 3.15% | −33.70% to 28.20% |
| Model turns | 14.42% | −23.40% to 39.05% |

These are 20,000 paired task-then-trial draws (seed 0), with both arms kept
together before recomputing the ratio of totals. All intervals include zero.
Median paired reductions are 2.11% for matching-verifier tokens and 5.74% for
turns; DOM has fewer turns in 59 pairs, screenshots in 30, with 25 ties.

| Diagnostic view | Pairs | DOM turn reduction | DOM matching-token reduction |
|---|---:|---:|---:|
| Full matched panel | 114 | 14.42% | 7.73% |
| Both completion grades successful | 88 | 14.55% | 4.93% |
| Outside the three largest positive turn gaps | 111 | 0.94% | −0.36% |
| Neither arm reaches 160 turns | 112 | 16.08% | 8.90% |

Longer screenshot trajectories reflect real incurred compute, and we retain them in our primary analyses; these additional quantities provide insight into sensitivity and concentration. The ≥160-turn view applies the same threshold to both arms; no retained run ended by the turn cap, although some reached 199 or 200 responses. These diagnostics do not replace the full totals.

Completion (across task×trial pairs) was success 95, uncertain 1, failure 18 for DOM and success 98, uncertain 1, failure 15 for screenshot. Restricting to the 88 task×trial pairs where both methods succeeded, compared to screenshot, DOM incurred 14.55% fewer model turns, 4.93% fewer tokens including matching verifier, 9.26% fewer tokens including both verifiers, and 1.48% more actor-only tokens. These quantities conditioned on both methods succeeding provide diagnostic insight, but are not the basis of our primary analyses.

## Evidence retention

| Evidence view | Driving arm | Criteria | Screenshot loss | DOM loss | Gap 95% interval (pp) |
|---|---|---:|---:|---:|---:|
| Unscoped evidence | DOM | 906 | 59 (6.51%) | 29 (3.20%) | −2.35 to 8.79 |
| Unscoped evidence | Screenshot | 906 | 4 (0.44%) | 30 (3.31%) | −7.64 to 0.23 |
| Defined counted scope | DOM | 906 | 53 (5.85%) | 7 (0.77%) | 1.85 to 9.12 |
| Defined counted scope | Screenshot | 906 | 4 (0.44%) | 6 (0.66%) | −1.32 to 0.76 |

![Directional loss rates and paired uncertainty by driving arm.](../docs/assets/evaluations/evidence_loss_intervals.svg)

*The figure shows the defined-counted-scope sensitivity within each driver's recordings. Whiskers show
95% task-and-trial intervals with saved audit labels fixed.*

Across all (unscoped) criteria there were 63 instances (out of 1,812 criteria assessed) (3.48%) of loss of evidence for screenshot and 59 (3.26%) for DOM, corresponding to a 6.35% (relative) decrease in loss of evidence for DOM. Adjusting for counted scope of criteria assessment, there were 57 instances (out of 1,812 criteria assessed) (3.15%) of loss of evidence for screenshot and 13 (0.72%) for DOM, corresponding to a 77.19% (relative) decrease in loss of evidence for DOM. Both unscoped gap intervals include zero. The [evidence sensitivity table](evidence_sensitivity.tsv) retains both views and every leave-one-task-out calculation, with affected-task and distinct task/criterion-label counts. Distinct labels are not independent facts.

The lower-loss point estimate reverses between drivers. Pooling drivers gives
57 screenshot losses (3.15%) and 13 DOM losses (0.72%) among 1,812 criterion
observations, a relative DOM reduction of 77.19%; this pooled value obscures the
driver-specific pattern. The DOM-driven gap interval is positive, while the
screenshot-driven interval includes zero. These observations concern the counted
evidence types and configured pipeline; they do not establish a population-level
format ranking or verifier accuracy.

## Results by difficulty

| Difficulty | Recordings per arm | DOM matching-token reduction | DOM turn reduction | Criteria per driver | DOM-driven screenshot / DOM losses | Screenshot-driven screenshot / DOM losses |
|---|---:|---:|---:|---:|---:|---:|
| Easy | 30 | −5.78% | 3.51% | 189 | 16 / 0 | 0 / 0 |
| Medium | 30 | 0.33% | 8.56% | 204 | 9 / 0 | 0 / 0 |
| Hard | 27 | 8.80% | 16.18% | 264 | 17 / 0 | 0 / 0 |
| Complex | 27 | 13.25% | 17.88% | 249 | 11 / 7 | 4 / 6 |

![Token means and model turns by task difficulty.](../docs/assets/evaluations/difficulty_tokens_turns.svg)

*Every category uses the same tasks and trial count in both arms. Token panels
show matching-verifier, both-verifiers and actor-only scopes before model turns.*

Easy DOM recordings use more matching-verifier tokens despite fewer turns.
Actor-only DOM usage is higher for easy (11.23%) and medium (10.94%) tasks.
Medium matching-token totals are nearly equal; hard and complex tasks show larger
DOM reductions. Each difficulty shares the same execution cap.

![Evidence loss by difficulty, driver and saved format.](../docs/assets/evaluations/category_evidence_loss.svg)

*The defined-counted-scope sensitivity retains each difficulty and driver;
colours identify the representation losing criterion-required evidence.*

## Stored observation sizes

Sizes cover all 5,236 manifest-listed states of the matched 228 final recordings,
including navigation-flagged states. Each of the five artifacts is present at every
state. File sizes are logical on-disk bytes, divided by 1,024 for KiB; the mean
weights individual state files, and p95 uses inclusive linear interpolation.
Technical attempts and excluded final recordings do not contribute.

| Artifact | Mean KiB | Median KiB | p95 KiB |
|---|---:|---:|---:|
| `dom.json` | 162.26 | 132.55 | 412.41 |
| `dom_full.txt` | 37.28 | 29.75 | 100.12 |
| `dom_model.json` | 5.71 | 4.95 | 11.31 |
| `dom_model.txt` | 4.46 | 3.79 | 9.46 |
| `screenshot.png` | 231.74 | 162.97 | 681.75 |

`dom.json` is the structured DOM export, `dom_full.txt` its viewport text,
`dom_model.json` the compact structured projection, and `dom_model.txt` its readable
form. The PNG is the paired saved viewport, 1365 × 768 pixels at every state.
Across the same state population, compact JSON occupies **96.48% fewer bytes**
than the structured DOM export; compact text occupies **88.04% fewer bytes**
than the readable DOM export. These ratios describe storage, not token consumption
or equivalent information coverage. The actor receives DOM-model text plus
executable references, or its screenshot; the raw and readable DOM exports are
private capture artifacts.

![Stored observation sizes across the matched state population.](../docs/assets/evaluations/representation_sizes.svg)

*The chart shows mean stored KiB for all five artifacts on one zero-based linear
axis, with values beside the bars. The table retains medians and p95 values for
the same 5,236 paired states.*

The 2,413 reference files available for DOM-conditioned agents (agent_browser_actions.txt ) contain references used interactively through the CLI and weigh on average 0.98 KiB; they do not contain any instruction written by agents to be programmatically executed. It is not part of the five-artifact population comparison. DOM-diff describes the representation’s development; the selected states contain no stored DOM-diff artifacts. While this gives an idea of the weight of observations, this is far from an exhaustive accounting of the tokenization process since context also contains task instructions, schemas, memories, previous actions and their results, etc. Capturing states by itself does not involve any calls to actors’ LLMs.

## Coverage and audit limitations

The matched panel contains 5,236 states and 5,127 audit-eligible states. Its 109
navigation-flagged states remain available to native verifiers but are outside
directional-loss decisions. There are no missing-format gaps on this panel.

![Paired-state coverage and navigation exclusions.](../docs/assets/evaluations/capture_coverage.svg)

*The left panel shows eligible shares; the right shows excluded navigation-state
counts without truncating their scale.*

In total there were 70 findings of loss of evidence assessed within counted scope of criteria assessment (57 and 13 findings pertaining to loss of evidence for screenshot and DOM, respectively), each of which we categorized descriptively (primary category shown in Table 8). Findings of loss of evidence pertained primarily to failure to support determining precise quantities or information in tables, determining and applying relevant instructions or policies, or information not captured in the approach’s source of information. These categories describe the type of piece of information for which there was loss of evidence, not potential reasons (e.g., technical challenges) as to why there may have been loss of evidence. The findings comprise 30 exact-text/value losses, three table-entry losses, six capture omissions and 31 rule/condition losses.

In the defined scope, DOM-driven screenshot findings affect 15 tasks and 31
distinct task/criterion labels, while DOM findings affect four tasks and five
labels. Screenshot-driven findings affect two tasks and three labels per format.
`task_30`, `task_10` and `task_36` contribute 25 of 53 DOM-driven screenshot
findings. `task_38` criterion 5 contributes six DOM findings across six records;
without that task, screenshot/DOM counts are 51/4 under the DOM driver and 4/3
under the screenshot driver. This is diagnostic; repeated labels and records are
not independent omissions.

Rules and conditions account for 29 screenshot losses across seven tasks and
two DOM losses on `task_32` and `task_36`, giving eight tasks across formats. Football restart rules (`task_30`) contribute 11 screenshot findings,
and museum reuse policies (`task_36`) contribute five; the remaining 13 span
trail access, WCAG exceptions, database export restrictions, deposit insurance and
baggage conditions. The common mechanisms are viewport cutoffs and collapsed
sections whose text remains present in the DOM. The [category table](evidence_categories.tsv)
provides each assignment, its rationale and its source audit.

![Evidence-loss categories by driving arm and format.](../docs/assets/evaluations/evidence_loss_categories.svg)

*Both formats use the same category vocabulary. All 70 counted findings have descriptive
annotations; zero-count categories remain visible. A category does not alter a saved loss flag.*

Inventory and adjudication receive native judgments and can share anchoring errors. Source-loss flags and verifier misses remain separate fields.

NPS/Bodie Island captures expose a compact-projection boundary: browser-side
table-cell clipping at 180 characters and coverage marking can omit article
text that survives in the structured/full DOM. This is upstream of the Python
text renderer. The existing observations remain the measured interface.

Sequential capture, viewport selection, compact text projection and screenshot
resolution affect coverage. PDFs can supply a valid empty DOM observation while
the screenshot preserves visible content. Zero directional loss does not imply
complete evidence, and lower usage does not imply higher answer accuracy.
Actor response usage is complete on the matched panel; some native totals have
incomplete input/output billing splits. Token totals and exact monetary costs
therefore have different coverage.

## Reproduction and artifacts

The [results index](README.md) links the numerical tables, full summary and
figures. The [`browser-agent-tasks` dataset](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks)
contains all 240 final recordings and evaluations, including the six technical
outcomes outside the comparison cohorts. Both native verifiers still run on
each recording; matching-verifier accounting changes only which usage enters
the arm comparison.

The [runbook](../docs/runbook.md#compare-recorded-runs) gives the offline
aggregation command. It reads saved ledgers and judgments without generation
calls. The [evaluation protocol](../docs/evaluation-protocol.md#measurements)
defines accounting and exclusions; the [datacard](../docs/datacard.md) is the
configuration reference. References and related work are in the
[project study](../README.md#2-related-work).
