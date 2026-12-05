# Efficiency and Evidence Retention in Browser-Agent Evaluation: A Paired Audit of Screenshots and DOM

**WootzApp**

## Contents

- [Abstract](#abstract)
- [1. Introduction](#1-introduction)
- [2. Related Work](#2-related-work)
- [3. Problem Definition](#3-problem-definition)
- [4. Study Design](#4-study-design)
- [5. Dataset and Experimental Setup](#5-dataset-and-experimental-setup)
- [6. Results](#6-results)
- [7. Discussion](#7-discussion)
- [Representation and Benchmark Development](#74-representation-and-benchmark-development)
- [8. Limitations](#8-limitations)
- [9. Conclusion](#9-conclusion)
- [Data and Code Availability](#data-and-code-availability)
- [Responsible Use](#responsible-use)
- [10. References](#10-references)
- [Appendix A. Formal Definitions and Equations](#appendix-a-formal-definitions-and-equations)
- [Appendix B. Recording and Verifier Implementation Details](#appendix-b-recording-and-verifier-implementation-details)
- [Appendix C. Dataset Provenance and Audit-Label Reconstruction](#appendix-c-dataset-provenance-and-audit-label-reconstruction)
- [Appendix D. Full Statistical Reanalysis](#appendix-d-full-statistical-reanalysis)
- [Appendix E. Complete Tables and Reproducibility Materials](#appendix-e-complete-tables-and-reproducibility-materials)

## Abstract

`w8-domdiff-bench` compares independent DOM-conditioned and screenshot-conditioned browser agents through the `w8-core` Chromium stack, privately recording both representations of each visited state. The companion [`browser-agent-tasks`](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks) collection contains 40 tasks, three trials per arm and 240 final recordings. On the matched 38-task panel, DOM uses **14.42% fewer model turns** and **7.73% fewer actor-plus-matching-verifier tokens**. Paired 95% efficiency intervals include zero, and a few long screenshot trajectories account for much of the aggregate difference; their costs remain in the full totals. Source audits compare formats within each recording. Unscoped findings give 63 screenshot and 59 DOM losses, a **6.35% relative DOM reduction**. An outcome-informed seven-type scope gives 57 and 13, respectively (**77.19%**); that exploratory analysis conditions on categories assigned after the results were visible. Both views retain the driving arm and full criterion denominators; the study author validated two no-loss decisions. Completion grades, scope selection and uncertainty qualify the findings: these results characterize the configured pipeline and observed workload rather than equivalent answer quality or universal format superiority.

## 1. Introduction

A browser agent may claim that it read a price, applied a filter or checked every entry in a list. A verifier must decide whether the recorded execution supports that claim. Its decision depends on whether the required facts were recorded and whether it interpreted them correctly. The observation format also affects the acting agent: what it can inspect, how it targets controls and how many model turns it takes to finish.

Screenshots preserve rendered layout, images and visual context. DOM-derived text can retain exact names, values and accessible relationships from captured page elements. These representations can differ both in the actions they support and in the evidence they preserve. We ask:

> How do DOM-conditioned and screenshot-conditioned browser agents differ in model turns and token usage, and which required facts does each representation preserve along their trajectories?

We implement the comparison in `w8-domdiff-bench`, using Wootzapp Browser through the `w8-core` recording stack. The same agent model performs each task in two independent arms with shared task criteria and execution controls. The DOM arm receives compact DOM text and executable `agent-browser` references; the screenshot arm receives viewport images and acts through coordinates. Each arm has a fresh browser profile, its own memory and an independent action history.

Both formats are captured at every recorded state, but only the arm's designated observation is supplied to the acting model. Each source audit compares screenshots and DOM from one execution under the same frozen rubric. It never pairs one agent's screenshots with the other agent's DOM. This holds the visited pages and actions fixed when measuring evidence loss, while preserving the driving arm for comparisons between trajectories.

Alongside the framework, we release [`browser-agent-tasks`](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks), containing task definitions, paired observations, action histories, final answers, frozen rubrics and saved verifier and audit outputs. The recordings connect aggregate results to individual browser states and provide fixed inputs for further verifier comparisons.

The study makes three contributions:

- A browser-agent comparison with independent DOM and screenshot arms, common execution controls, and recorded model turns and token usage.
- A paired source-audit protocol that separates missing evidence from verifier interpretation while holding each execution and rubric fixed.
- The open `browser-agent-tasks` dataset and reproducible analysis of 40 public-web tasks across three trials per arm, including difficulty-level results, evidence categories and task-and-trial uncertainty estimates.

## 2. Related Work

### 2.1 Browser Benchmarks and Observation Interfaces

WebArena evaluates functional task completion in reproducible browser environments ([Zhou et al. 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html)). VisualWebArena includes tasks requiring visual understanding ([Koh et al. 2024](https://doi.org/10.18653/v1/2024.acl-long.50)). BrowserGym standardizes browser task interfaces and exposes screenshots, DOM and accessibility structures, tab metadata and action feedback ([Le Sellier de Chezelles et al. 2025](https://openreview.net/forum?id=5298fKGmv3)).

These systems provide tasks and observation interfaces. The `w8-domdiff-bench` comparison measures execution work and evidence retention separately, using paired observations of each visited state.

### 2.2 Trajectory Verification

WebVoyager uses multimodal evaluation for live-web tasks ([He et al. 2024](https://doi.org/10.18653/v1/2024.acl-long.371)). WebJudge selects relevant intermediate screenshots to assess completion ([Xue et al. 2025](https://openreview.net/forum?id=6jZi4HSs6o)). The native screenshot verifier follows Universal Verifier's rubric-centered workflow ([Rosset et al. 2026](#ref-rosset-2026)).

Verifier disagreement alone does not establish missing evidence. The source audit in `w8-domdiff-bench` checks whether rubric-required facts are available in the saved observations. Missing source evidence and verifier misses are recorded separately.

### 2.3 Observation Reduction and Evidence Retention

Observation reduction changes both model context and the facts available for retrospective verification. DOM-model text groups captured content, tables, media, controls and scroll regions into a compact state description. This study compares that representation with screenshots; it does not isolate its contribution against an ordinary DOM dump, an accessibility tree or another text projection.

### 2.4 Positioning DOM-diff Optimized

DOM-diff Optimized is the compact text representation evaluated in `w8-domdiff-bench`. The `w8-core` recording stack captures structured Chromium state, which the renderer organizes into content, tables, media, controls, relationships and scroll regions in `dom_model.txt`. Each file describes a complete captured state and can be read independently.

Selection and grouping use the captured browser snapshot rather than a later read of the live page. A screenshot records the rendered viewport within the same capture interval. The paired artifacts share a state identity, although their retained information and coverage can differ.

## 3. Problem Definition

A **task** specifies the instruction, start URL, stopping condition and constraints. A **trial** repeats the task in both actor arms. A **recording** is one actor attempt, consisting of the initial state, executed actions, subsequent states and final answer. A frozen **rubric** supplies the same criteria across arms and trials.

A **unscoped directional evidence loss** occurs when criterion-required support is absent from one representation but present in the other representation of the same recording. A defined-scope sensitivity counts findings whose primary annotations concern exact text and values, URLs, control states, table entries, label–value links, capture omissions or operative rules and conditions. Each criterion contributes at most one loss per format. Different required items can be lost on each side, so a criterion can have both loss flags.

An item absent from both formats is not detectable as directional loss. A no-loss flag therefore does not establish complete evidence. Availability is assessed with the shared task, executed-action history and verified observed-URL timeline. An instruction is not proof that its requested action occurred, and an actor's final claim is not independent page evidence.

**Model turns** count received actor responses, including rejected proposals, malformed responses and termination. Failed transport attempts are separate. **Arm comparison tokens** include the actor and only its matching native verifier: DOM verification in the DOM arm and screenshot verification in the screenshot arm. **Actor-plus-both-verifiers tokens** additionally include the opposite native verifier. **Actor-only tokens** are provider-reported input and output tokens for received responses; cached input and reasoning are subsets, not additional usage. Transport-only attempts and the other judge stages remain separately accounted overhead.

## 4. Study Design

### 4.1 Paired Comparison

The two actors independently perform each task. The first arm alternates across tasks and trials, and every actor attempt starts with a fresh browser profile. Task definitions and frozen rubrics are shared. The actor model and common request controls are equal; modality-specific observations and targeting differ.

```mermaid
flowchart TD
    T["Task definition"] --> A["DOM actor: text + executable refs"]
    T --> B["Screenshot actor: viewport image"]
    K["Frozen rubric"] -.-> E
    K -.-> F
    K -.-> G
    K -.-> H
    A --> C["Private paired states<br/>DOM-driven recording"]
    B --> D["Private paired states<br/>Screenshot-driven recording"]
    C --> E["DOM + screenshot native verifiers"]
    D --> F["DOM + screenshot native verifiers"]
    C --> G["Inventory + adjudication<br/>Same-run DOM and screenshot loss"]
    D --> H["Inventory + adjudication<br/>Same-run DOM and screenshot loss"]
    E -.-> G
    F -.-> H
    A --> Q["Model turns<br/>Tokens: actor + DOM verifier"]
    E -->|"Matching verifier usage"| Q
    B --> R["Model turns<br/>Tokens: actor + screenshot verifier"]
    F -->|"Matching verifier usage"| R
    Q --> Z["Matched comparisons<br/>Usage, directional losses and coverage"]
    R --> Z
    G --> Z
    H --> Z
    C -.-> P["Separate paired-completion grades<br/>Diagnostic only"]
    D -.-> P
    K -.-> P
    classDef default fill:#faf8f5,stroke:#8c8c8c,color:#262626;
    classDef dom fill:#f9e3e7,stroke:#aa243b,color:#262626;
    classDef screen fill:#fff0df,stroke:#f28e2b,color:#262626;
    class A,C,E,G,Q dom;
    class B,D,F,H,R screen;
```

*Figure 1. Each actor receives its own observation and task context; the frozen rubric enters judging. Paired capture supplies both formats to that recording's judges. Matching-verifier usage enters the arm token comparison, while completion stays diagnostic.*

### 4.2 Recording Channels

The DOM actor sees `dom_model.txt` and viewport-filtered executable references. Numeric ChromiumRL IDs are masked in model text. The screenshot actor sees the saved viewport PNG once per request with global `MEDIA_RESOLUTION_HIGH`. Both receive the task, current URL, turn budget, memory and standardized recent action statuses. Raw backend diagnostics, private target descriptions and stall advisories do not reach either actor.

Selection is viewport-oriented, but retained content differs inherently. DOM can include accessible names, collapsed content or text extending beyond selected element bounds. Screenshots can show iframe, shadow-root, image, canvas and CSS-generated content absent from the DOM projection. The browser's visible-text handling for scrolled inline-rich paragraphs covers `<p>` elements; other blocks have separate capture behavior. An empty export, including a PDF viewer, is a valid DOM observation with `[No exportable DOM content]`; it is not supplemented with OCR or extracted PDF text.

Raw DOM, screenshot and DOM-arm references are acquired before bulk projection and writing. Capture metadata records target identity, ordering, timings, URL/loader changes and observed content/paint activity. Sequential capture can still record temporal differences. Audit decisions use states with both formats captured and no navigation during acquisition; a captured empty DOM export counts as present.

### 4.3 Source Audit

Both native verifiers use the same frozen rubric and executed-action history. The screenshot verifier receives its saved images, and the DOM verifier receives its saved text. Inventory and adjudication receive both formats from that recording, the shared context and both native results. The native evidence selection budget is five items per criterion with one voting instance; the audit receives the full eligible paired evidence rather than only the nominated items.

Inventory uses `gemini-3.1-pro-preview` and adjudication uses `gemini-4-argon`. Saved findings include configured and returned models, generation settings, usage, validation attempts, rubric/source fingerprints, explanations and citations. These are automated judgments; artifact checks do not independently establish annotation accuracy.

### 4.4 Loss Categories and Coverage

Each counted representation/criterion finding receives one primary evidence category, linked to the saved adjudicated finding by hash. The same counted evidence types apply to both formats. Categories describe the missing support rather than its capture mechanism.

| Category | Required evidence concerned |
|---|---|
| Exact text and values | Precise names, wording, numbers, dates or notation. |
| URLs | Exact page, record or endpoint identity and its association. |
| Control states | Whether a control is checked, selected, enabled or otherwise set. |
| Table entries | A row, required fields or their row-level associations. |
| Label–value links | The connection between a label or heading and its value. |
| Capture omissions | A required record, section, list boundary or substantial field description. |
| Rules and conditions | A requirement, exception, permission or restriction. |

The table defines the counted evidence types for an exploratory scoped analysis. An AI assistant assigned the categories after the outcomes were visible; they are neither blinded human labels nor a prespecified classification, and required no separate paid annotation calls. The 52 outside-scope assignments concern definitions, causal explanations and methodological qualifications: six screenshot-side and 46 DOM-side findings. Original automated flags remain intact and are reported alongside the scoped values. Unannotated findings remain `Unclassified` with their flags retained and coverage reported. [Evidence categories](docs/evidence-categories.md) defines annotation identity and validation rules. Coverage records distinguish missing files, valid empty exports and navigation-flagged states.

### 4.5 Counts and Rates

The final technical outcome determines exclusion from token and evidence-loss comparisons. There are six technical-failure recordings, one per arm in each trial. Their artifacts and usage remain available as diagnostics and execution overhead. Ordinary unsuccessful and uncertain recordings remain eligible when their evidence is usable; selection is not conditioned on completion success.

Three cohorts separate coverage from comparability:

| Cohort | Inclusion | Size |
|---|---|---:|
| Available nontechnical | Each arm's finalized nontechnical recordings. | 39 per arm per trial; 234 recordings. |
| Paired task/trial | Both arms must have a nontechnical recording for the same task and trial. | 38, 39 and 39 task pairs; 232 recordings. |
| Matched panel | The same tasks must qualify in both arms in all three trials. | 38 tasks; 228 recordings. |

The matched panel is the primary comparison. It excludes `task_27` and `task_33`. The available and paired task/trial views retain the remaining coverage explicitly. Within each cohort, evidence-loss denominators are audited criteria, and driver arms remain separate. [Appendix A](#appendix-a-formal-definitions-and-equations) gives the arithmetic.

## 5. Dataset and Experimental Setup

### 5.1 Task Corpus

The catalog contains 40 public, read-only research and extraction tasks: 10 easy (`task_01`–`task_10`), 10 medium (`task_11`–`task_20`), 10 hard (`task_21`–`task_30`) and 10 complex (`task_31`–`task_40`). Difficulty describes required research scope rather than a different execution cap. The same 200-turn maximum applies to every task.

Tasks span official documentation, science, reference material, product information, public services and multi-source comparisons. Their instructions, stopping conditions and six common constraints use one eight-field schema. Start pages and requested content can change on the public web; recording-time evidence remains authoritative for the saved evaluation. The [catalog guide](data/README.md) defines the schema and difficulty guidance.

### 5.2 Dataset Contents and Reuse

The [`browser-agent-tasks` dataset](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks) contains the task catalog, recordings and evaluation artifacts. The `w8-domdiff-bench` repository provides the recorder, verifiers and analysis programs.

| Dataset path | Released material | Purpose |
|---|---|---|
| `tasks.jsonl` and `rubrics/` | Forty task definitions and their frozen criteria/bindings. | Inspect task scope and fixed evaluation requirements. |
| `recordings/runN/<arm>/<task>/` | Final actor attempts with decisions, states, manifests and final answers. | Trace model requests, actions and observations. |
| `recordings/runN/ledger.jsonl` | Complete task/arm schedule and technical-attempt history. | Reconstruct the attempted denominator and final outcome. |
| `trajectories/runN/<arm>/<task>/` | Paired flat screenshot and DOM verifier inputs and their source receipt. | Inspect the same recording through both formats. |
| `evaluations/runN/<arm>/<task>/` | Common completion, native outputs, inventory and adjudicated audit. | Follow criteria, usage and citations to saved evidence. |
| `results/` | Summary, comparisons, category assignments and provenance. | Recompute and inspect the published measurements. |

Technical-attempt histories are stored under each run folder's `attempts/` path, separately from final recordings. `web_surfer.log` is action history. Operational logs, credentials, private curation and solution notes are not dataset artifacts. [Recordings](docs/recordings.md) specifies the artifact contracts.

### 5.3 Trajectory Generation

Both actors use `gemini-3.8-flash` with MEDIUM thinking, omitted temperature, a 10,000-token output limit and an 8,000-character task memory limit. The saved screenshot is 1365 × 768 pixels at device pixel ratio 1. Screenshot coordinates are integers on a 0–1000 scale, converted once to CSS coordinates using the captured viewport. The DOM actor executes `agent-browser` references; reference clicks can scroll targets into view, whereas screenshot targeting uses raw CDP coordinates.

The browser agents run in Wootzapp Browser through the `w8-core:domdiff-bench` container. ChromiumRL provides structured capture, and CDP provides target, input and screenshot operations. Fresh-browser provenance records the actual container/image identity, browser settings and source controls. The launcher permits one fresh additional attempt for a technical failure, retains both attempts and uses the final outcome for the run. [Appendix B](#appendix-b-recording-and-verifier-implementation-details) summarizes the execution controls.

### 5.4 Verifier Setup

| Stage | Configured model | Delivery |
|---|---|---|
| Actor, both arms | `gemini-3.8-flash` | Direct GenerateContent |
| Rubric generation and dependency check | `gemini-3.1-pro-preview` | Direct GenerateContent |
| Native screenshot and DOM verifiers, all stages | `gemini-3.5-flash-lite` | Direct GenerateContent |
| Optional native `pro` profile | `gemini-3.1-pro-preview` | Direct GenerateContent |
| Common paired completion | `gemini-3.6-flash` | Direct GenerateContent |
| Evidence inventory | `gemini-3.1-pro-preview` | Direct GenerateContent |
| Evidence adjudication | `gemini-4-argon` | Direct GenerateContent |

The reported evidence audits use the `primary` native profile. The optional `pro` profile writes isolated outputs and is not mixed into its totals. Rubrics are generated from the task instruction and start URL, dependency-checked and frozen before execution. Native scoring remains auxiliary: source-loss flags come from the within-recording audit, not a difference between native scores.

### 5.5 Provenance and Quality Controls

Input validation checks task/arm identity, action/state alignment, recording and artifact hashes, frozen rubric signatures and request isolation. Effective settings guards refuse incompatible controls during resume and aggregation. Credentials, deployment names, image tags, ports and file locations do not define the methodological comparison.

The dataset includes evaluation and adjudication artifacts for all 240 final recordings, including those outside the primary analysis. Provenance checks establish input identity; judgment accuracy requires separate validation. [Appendix C](#appendix-c-dataset-provenance-and-audit-label-reconstruction) describes reconstruction, and [Appendix E](#appendix-e-complete-tables-and-reproducibility-materials) links the results.

<a id="evaluation-results"></a>

## 6. Results

### 6.1 Model Turns and Token Usage

![Matched-panel resource use in the two actor arms.](docs/assets/evaluations/comparison_overview.svg)

*Figure 2. Screenshot totals are indexed to 100. Token panels show actor plus matching verifier, actor plus both verifiers, then actor only; the final panel shows received actor responses. Labels retain measured totals. [PNG](docs/assets/evaluations/comparison_overview.png).*

The matched panel contains 114 final recordings per arm: the same 38 tasks in each of three trials. Actor response usage is complete. Native provider totals are retained where their input/output billing split is incomplete; unknown components are not treated as zero.

| Trial | Arm | Turns | Actor + matching native | Actor + both natives | Actor tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| run1 | DOM | 867 | 15,279,673 | 26,704,249 | 3,770,412 |
| run1 | Screenshot | 1,112 | 17,178,645 | 30,883,759 | 4,227,397 |
| run2 | DOM | 854 | 14,576,938 | 25,549,965 | 3,555,058 |
| run2 | Screenshot | 847 | 14,676,836 | 26,516,102 | 3,216,458 |
| run3 | DOM | 695 | 13,206,621 | 23,088,486 | 3,115,355 |
| run3 | Screenshot | 864 | 14,817,068 | 26,765,045 | 3,336,512 |
| All trials | **DOM** | **2,416** | **43,063,232** | **75,342,700** | **10,440,825** |
| All trials | **Screenshot** | **2,823** | **46,672,549** | **84,164,906** | **10,780,367** |

*Table 1. Primary matched-panel totals. Tokens include received-response usage from the final actor recording and provider-reported totals from the specified native verifier streams. Validation calls remain counted. Completion, inventory, adjudication and rubric preparation are separate evaluation overhead.*

Across the matched panel, DOM uses **14.42% fewer turns**, **7.73% fewer actor-plus-matching-verifier tokens**, **10.48% fewer actor-plus-both-verifiers tokens** and **3.15% fewer actor-only tokens**. Every reduction uses the screenshot total as denominator. The mean is 21.19 versus 24.76 turns per recording. Mean actor usage is higher per DOM turn: 4,321.53 tokens, compared with 3,818.76 per screenshot turn. The total reduction is therefore associated with fewer turns rather than lower mean token use per turn.

![Matching-verifier token usage and model turns across the three trials.](docs/assets/evaluations/trial_tokens_turns.svg)

*Figure 3. Each trial contains the same 38 matched tasks in both arms. Token totals include the actor and its matching native verifier. [PNG](docs/assets/evaluations/trial_tokens_turns.png).*


#### Actor and matching-verifier decomposition

| Arm | Actor tokens | Matching-verifier tokens | Captured states | Matching-verifier tokens per captured state |
|---|---:|---:|---:|---:|
| DOM | 10,440,825 | 32,622,407 | 2,413 | 13,519.44 |
| Screenshot | 10,780,367 | 35,892,182 | 2,823 | 12,714.20 |

The native-verifier difference accounts for **90.59%** of the net actor-plus-matching-verifier token saving. DOM has fewer captured states but a higher aggregate verifier-token/state ratio. This decomposition is descriptive: verifier stages include global judgments and selection, so the ratio is not a marginal per-state cost or proof that shorter execution alone caused the saving.

#### Uncertainty and paired diagnostics

| Measurement | Observed DOM reduction | Paired 95% interval |
|---|---:|---:|
| Actor + matching verifier tokens | 7.73% | −15.18% to 24.78% |
| Actor + both verifiers tokens | 10.48% | −9.90% to 25.97% |
| Actor-only tokens | 3.15% | −33.70% to 28.20% |
| Model turns | 14.42% | −23.40% to 39.05% |

Intervals use 20,000 paired task-then-trial bootstrap draws with seed 0. Each draw preserves both arms before applying the ratio of totals. The intervals include zero; they describe this task/trial sample with recorded usage fixed, not a population-wide efficiency guarantee. Median paired reductions are 2.11% for matching-verifier tokens and 5.74% for turns. DOM uses fewer turns in 59 pairs, screenshots in 30, with 25 ties.

| Diagnostic view | Task/trial pairs | DOM turn reduction | DOM matching-token reduction |
|---|---:|---:|---:|
| Full matched panel | 114 | 14.42% | 7.73% |
| Both completion grades successful | 88 | 14.55% | 4.93% |
| Outside the three largest positive turn gaps | 111 | 0.94% | −0.36% |
| Neither arm reaches 160 turns | 112 | 16.08% | 8.90% |

The full panel remains the primary efficiency comparison. Three positive turn-gap pairs contribute 385 of the 407 net saved turns (94.6%); long screenshot runs are legitimate observed costs and remain counted. The ≥160-turn check is symmetric and diagnostic. No retained run ended because of the turn limit; some reached 199 or 200 responses before ending normally.

Completion diagnostics on the matched panel are **95 success / 18 failure / one uncertain** for DOM and **98 / 15 / one** for screenshots. Conditioning on the 88 jointly successful pairs gives 9.26% fewer actor-plus-both-verifiers tokens but 1.48% more actor-only tokens for DOM. This outcome-conditioned view does not replace the full panel or establish equal answer quality.

### 6.2 Evidence Loss Across Driving Arms

Each trial contributes the same 302 frozen criteria per driving arm. Pooling three trials gives 906 criterion observations per driver. The two formats in each comparison are retained from the same execution; only the aggregate comparison between driver groups spans independently chosen trajectories.

Unscoped and defined-scope values use the same recordings and full criterion denominators:

| Evidence view | Driving arm | Criteria | Screenshot loss | DOM loss |
|---|---|---:|---:|---:|
| Unscoped evidence | DOM | 906 | 59 (6.51%) | 29 (3.20%) |
| Unscoped evidence | Screenshot | 906 | 4 (0.44%) | 30 (3.31%) |
| Defined counted scope | DOM | 906 | 53 (5.85%) | 7 (0.77%) |
| Defined counted scope | Screenshot | 906 | 4 (0.44%) | 6 (0.66%) |

Pooling drivers gives **63 screenshot versus 59 DOM unscoped losses** (3.48% versus 3.26%; **6.35% relative DOM reduction**). The defined scope gives **57 versus 13** (3.15% versus 0.72%; **77.19%**). The difference between these views is the outcome-informed category scope, not additional browser evidence or different source judgments. The scoped comparison is exploratory and does not establish a prespecified format advantage.

The per-trial table describes the defined counted scope:

| Trial | Driving arm | Criteria | Screenshot loss | DOM loss |
|---|---|---:|---:|---:|
| run1 | DOM | 302 | 16 (5.30%) | 3 (0.99%) |
| run1 | Screenshot | 302 | 3 (0.99%) | 1 (0.33%) |
| run2 | DOM | 302 | 19 (6.29%) | 1 (0.33%) |
| run2 | Screenshot | 302 | 1 (0.33%) | 3 (0.99%) |
| run3 | DOM | 302 | 18 (5.96%) | 3 (0.99%) |
| run3 | Screenshot | 302 | 0 (0.00%) | 2 (0.66%) |
| All trials | **DOM** | **906** | **53 (5.85%)** | **7 (0.77%)** |
| All trials | **Screenshot** | **906** | **4 (0.44%)** | **6 (0.66%)** |

*Table 2. Defined-scope source-loss counts and criterion-weighted rates on the primary matched panel. Both formats in a row come from the same recordings. Driver labels identify which actor selected those trajectories.*

Across DOM-driven recordings, screenshots lose counted support for **53/906 criteria (5.85%)**, compared with **7/906 (0.77%)** for DOM. Across screenshot-driven recordings, the counts are **4/906 (0.44%)** and **6/906 (0.66%)**, respectively. The lower-loss point estimate therefore depends on the driving arm. Pooling both driver groups gives **57 screenshot losses (3.15%)** and **13 DOM losses (0.72%)** out of 1,812 criterion observations, a **77.19% relative DOM reduction**. The pooled result obscures the driver-specific pattern.

The saved-label uncertainty calculation resamples tasks and trials within each
driving arm, preserving paired formats and whole criteria:

| Driving arm | Screenshot-loss 95% interval | DOM-loss 95% interval | Screenshot-minus-DOM gap 95% interval |
|---|---:|---:|---:|
| DOM | 2.67–9.89% | 0.00–1.73% | 1.85 to 9.12 percentage points |
| Screenshot | 0.00–1.30% | 0.00–1.74% | −1.32 to 0.76 percentage points |

For unscoped decisions, the screenshot-minus-DOM gap intervals are −2.35 to 8.79 percentage points under the DOM driver and −7.64 to 0.23 under the screenshot driver; both include zero. In the defined scope, the DOM-driven gap interval is positive and the screenshot-driven interval includes zero. These intervals hold source labels and scope assignments fixed. They do not account for outcome-informed category selection, annotation error or judge accuracy. [Appendix D](#appendix-d-full-statistical-reanalysis) specifies the calculation.

![Directional evidence-loss rates and saved-label uncertainty by driving arm.](docs/assets/evaluations/evidence_loss_intervals.svg)

*Figure 4. Defined-counted-scope sensitivity: each driver has two within-recording format-loss rates. Whiskers show paired task-and-trial 95% intervals with audit labels fixed. The DOM-driven gap interval is positive and the screenshot-driven interval spans zero; individual rate bars do not establish format dominance. [PNG](docs/assets/evaluations/evidence_loss_intervals.png).*

### 6.3 Results by Task Difficulty

The matched panel retains 10 easy, 10 medium, nine hard and nine complex tasks.
Each appears in three trials per arm. Every difficulty uses the same 200-turn cap; the table reports observed
execution work under this shared budget.

| Difficulty | Recordings per arm | DOM actor + matching-verifier tokens versus screenshot | DOM model turns versus screenshot |
|---|---:|---:|---:|
| Easy | 30 | 5.78% more | 3.51% fewer |
| Medium | 30 | 0.33% fewer | 8.56% fewer |
| Hard | 27 | 8.80% fewer | 16.18% fewer |
| Complex | 27 | 13.25% fewer | 17.88% fewer |

*Table 3. Differences use screenshot totals as denominator. Matching verification means DOM verification in the DOM arm and screenshot verification in the screenshot arm. Full category totals and both secondary token scopes are in the [technical report](results/technical-report.md#results-by-difficulty).*

Easy tasks use more actor-plus-matching-verifier tokens in the DOM arm despite
slightly fewer turns. Actor-only usage is also higher for easy (11.23%) and medium
(10.94%) DOM tasks. Medium matching-verifier totals are nearly equal, while hard
and complex tasks show larger DOM reductions in both matching-verifier tokens and turns.
These aggregate differences do not establish greater answer accuracy.

![Per-recording token scopes and model turns by task difficulty.](docs/assets/evaluations/difficulty_tokens_turns.svg)

*Figure 5. Panels show actor plus matching verifier, actor plus both verifiers, actor only, and model turns, using the same category recordings in both arms. [PNG](docs/assets/evaluations/difficulty_tokens_turns.png).*

The defined-counted-scope sensitivity also varies by difficulty and driver:

- **Easy:** DOM-driven recordings have 16 screenshot losses and no DOM losses; screenshot-driven recordings have neither, across 189 criteria per driver.
- **Medium:** DOM-driven recordings have nine screenshot losses and no DOM losses; screenshot-driven recordings have neither, across 204 criteria per driver.
- **Hard:** DOM-driven recordings have 17 screenshot losses and no DOM losses; screenshot-driven recordings have neither, across 264 criteria per driver.
- **Complex:** DOM-driven recordings have 11 screenshot losses and seven DOM losses; screenshot-driven recordings have four screenshot and six DOM losses, across 249 criteria per driver.

![Directional evidence loss by task difficulty and driving arm.](docs/assets/evaluations/category_evidence_loss.svg)

*Figure 6. Defined-counted-scope sensitivity by difficulty. Every category retains both driving arms and its two within-recording format-loss values. Counts are rubric-criterion findings, not independent browser faults. [PNG](docs/assets/evaluations/category_evidence_loss.png).*

The [category ratio and turn-distribution figures](results/README.md#figures)
show trial variation and recording-level spread behind these totals.

### 6.4 Types of Losses

Each of the **70** counted representation/criterion findings in the matched panel has a primary evidence category. The findings concern exact values, table entries, rules and capture omissions; they do not count independent browser faults.

| Category | DOM-driven: screenshot | DOM-driven: DOM | Screenshot-driven: screenshot | Screenshot-driven: DOM |
|---|---:|---:|---:|---:|
| Exact text and values | 23 | 2 | 2 | 3 |
| URLs | 0 | 0 | 0 | 0 |
| Control states | 0 | 0 | 0 | 0 |
| Table entries | 3 | 0 | 0 | 0 |
| Label–value links | 0 | 0 | 0 | 0 |
| Capture omissions | 0 | 3 | 0 | 3 |
| Rules and conditions | 27 | 2 | 2 | 0 |
| Unclassified | 0 | 0 | 0 | 0 |
| Total | **53** | **7** | **4** | **6** |

*Table 4. Primary evidence-category counts on the matched panel, separated by driving arm and lost format. Category assignments do not alter saved loss flags, with recorded human validation decisions applied.*

![Evidence-loss categories by driving arm and lost format.](docs/assets/evaluations/evidence_loss_categories.svg)

*Figure 7. Category counts retain all 70 counted representation/criterion findings; all have descriptive annotations. Category assignments do not alter accepted flags. [PNG](docs/assets/evaluations/evidence_loss_categories.png).*

Counted screenshot losses in DOM-driven recordings affect 15 tasks and 31 distinct task/criterion labels; their DOM losses affect four tasks and five labels. Screenshot-driven losses affect two tasks and three labels per format. `task_30`, `task_10` and `task_36` contribute 25 of the 53 DOM-driven screenshot findings. `task_38` criterion 5 contributes six DOM findings across six recordings. A leave-one-task-out diagnostic for `task_38` gives screenshot/DOM counts of 51/4 under the DOM driver and 4/3 under the screenshot driver. These label and recording counts are not independent missing facts.

The [category table](results/evidence_categories.tsv) retains task, trial, driver, criterion, format and finding identity for each assignment. A criterion can lose different items in both formats; category totals describe representation-level criterion findings rather than independent browser faults.

Rules and conditions account for **29 screenshot losses across seven tasks** and **two DOM losses**. Football restart rules (`task_30`) contribute 11 screenshot findings and museum reuse policies (`task_36`) contribute five; the other 13 span five tasks. The screenshot findings often concern conditions outside the viewport or inside collapsed sections. Screenshot rule losses affect seven tasks; including the two DOM findings on `task_32` and `task_36` gives eight affected tasks across formats.

### 6.5 Available Coverage and Diagnostic Outcomes

Available nontechnical totals include 39 recordings per arm in each trial. Paired task/trial counts are 38 in `run1` and 39 in each of `run2` and `run3`. The primary panel retains the same 38 tasks across both arms and all trials. Exact results for all three views are in [summary.json](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/summary.json).

Completion is diagnostic, not a ranked endpoint. The 240 scheduled final outcomes include 194 confirmed completions, 38 confirmed non-completions, two uncertain grades and six technical outcomes after technical status is separated from completion. An uncertain grade records insufficient observation support rather than a confirmed failure. Ordinary unsuccessful and uncertain recordings remain in the token/evidence cohorts; technical failures do not.

The matched recordings contain 5,236 states: 2,413 DOM-driven and 2,823 screenshot-driven. Of these, 5,127 are audit-eligible; 109 navigation-flagged states are excluded from directional decisions. Neither format has a missing-file gap on this panel. Human validation by the study author covers two criterion/format decisions: `run1` and `run2`, DOM arm, `task_36`, zero-based criterion 7. Both have no decision-essential evidence loss. Reported loss flags use the human decision where available and the automated decision otherwise. Original automated responses and human validation records are retained separately. The broader validation sample is incomplete.

![Audit-eligible and navigation-flagged captured states by trial and arm.](docs/assets/evaluations/capture_coverage.svg)

*Figure 8. The matched panel contains 5,127 audit-eligible states and 109 navigation-flagged states. Both formats remain recorded; the flags affect directional-audit eligibility. [PNG](docs/assets/evaluations/capture_coverage.png).*

### 6.6 Stored Observation Sizes

The same 5,236 matched states retain each artifact below. Means weight individual
state files; KiB is stored bytes divided by 1,024.

| Artifact | Mean KiB | Median KiB | p95 KiB |
|---|---:|---:|---:|
| `dom.json` | 162.26 | 132.55 | 412.41 |
| `dom_full.txt` | 37.28 | 29.75 | 100.12 |
| `dom_model.json` | 5.71 | 4.95 | 11.31 |
| `dom_model.txt` | 4.46 | 3.79 | 9.46 |
| `screenshot.png` | 231.74 | 162.97 | 681.75 |

*Table 5. Stored artifact sizes on the matched panel; p95 uses inclusive linear
interpolation. All screenshots are 1365 × 768 pixels.*

Compact DOM-model JSON occupies **96.48% fewer bytes** than structured
DOM JSON, and compact text occupies **88.04% fewer bytes** than the readable
DOM export. File size is not token cost or a measure of equivalent evidence.
The [technical report](results/technical-report.md#stored-observation-sizes)
defines the population, file roles and executable-reference measurements.

![Mean sizes of paired observation artifacts.](docs/assets/evaluations/representation_sizes.svg)

*Figure 9. Mean stored KiB for the five artifacts, with labelled values on one
linear axis starting at zero. Every bar uses the same paired states. [PNG](docs/assets/evaluations/representation_sizes.png).*

## 7. Discussion

### 7.1 Execution Work and Evidence Availability

A compact observation can reduce repeated input while the actor still takes additional turns, overlooks a fact or supplies an unsupported answer. Turn counts, actor tokens and retained evidence consequently describe different properties. Actor-plus-matching-verifier usage adds the verification work associated with that arm's observation, while the opposite native verifier remains necessary for the paired audit.

Fewer tokens do not establish greater task quality. Completion diagnostics provide context for interpreting efficiency, and token totals remain distinct from monetary cost when usage components are incomplete. Likewise, a source-loss flag does not show whether the missing fact changed the actor's final answer.

### 7.2 Driver Dependence and Metadata Parity

The actors visit different states. Evidence-loss results therefore retain the driving arm even though each audit holds its own execution fixed. Comparing driver groups describes how the saved trajectories differ; it is not a controlled replay of identical actions under alternative observations.

Both actors and all judges receive the observed URL as shared context. A navigation argument is intent, while the verified state-indexed timeline establishes observed page identity. The audit credits shared context equally to both formats. A required URL or label–value association inside the page can still be absent from one channel independently of that shared timeline.

### 7.3 Implications for Benchmark and Verifier Design

Evidence availability can be inspected separately from verifier interpretation. The paired records and citations support checking exact values, coverage boundaries, control states, notation and associations. Native scores and recorded verifier misses do not independently establish verifier accuracy without external correctness labels.

Fresh profiles, explicit target identity and durable usage receipts also make execution comparisons inspectable. Matched task sets distinguish changes in work from differences in which tasks survived a technical exclusion. Excluded technical usage remains available for full operational accounting.

### 7.4 Representation and Benchmark Development

The capture pipeline progressed from detailed DOM snapshots to DOM-diff and then
DOM-model, the **DOM-diff Optimized** representation stored in `dom_model.txt`.
The benchmark combines this representation with independent browser actors and
paired source evaluation. Gemini models perform browser actions, rubric
preparation, verification and evidence auditing.

| Stage | Development | Role in the benchmark |
|---|---|---|
| Detailed DOM and DOM-diff | Structured text, attributes, relationships and geometry, with pre/post-action state comparisons. | Connects browser actions to changes in page content and controls. |
| DOM-model / DOM-diff Optimized | Compact per-state sections for content, tables, media, controls, relationships and scroll context. | Supplies a self-contained text observation without reconstructing a sequence of diffs. |
| Browser capture | Browser-native snapshot processing, visible paragraph text, exact target identity, document readiness and bounded crash recovery in `w8-core`. | Preserves captured-state identity and records observation boundaries and technical outcomes. |
| Task corpus | Initial 100-task source-loss collection; 40-task comparison catalog with ten tasks each at easy, medium, hard and complex difficulty. | Balances workload levels across independent arms and trials. |
| Paired execution | Independent DOM/reference and screenshot/coordinate actors, private capture of both formats, fresh profiles, alternating order and configurable trials. | Compares execution work while retaining paired evidence within each trajectory. |
| Evaluation and accounting | Frozen rubrics, native judge profiles, within-run loss audits, response-based turns and matching-verifier token accounting. | Separates execution efficiency, source availability, verifier interpretation and evaluation overhead. |

The [architecture history](docs/architecture.md#evolution-of-the-representation-and-benchmark)
describes the representation's progression. The study measures the complete
configuration rather than attributing a separate performance gain to each stage.

## 8. Limitations

**Corpus and models.** Forty selected public-web tasks and three trials provide limited evidence about other sites, transactional workflows, authenticated content or visually intensive tasks. Difficulty labels describe planned research scope. A single actor model and fixed native profile do not establish a general modality ranking. Public pages can change between independently executed trials. The release describes retained recordings and does not establish a preregistered sampling or analysis design.

**Completion and efficiency.** Completion grades are automated diagnostics. Lower token use can accompany an incomplete answer, and exclusion of technical outcomes is an analysis policy rather than proof of equivalent environment difficulty. The available, paired task/trial and fully matched cohorts have different denominators. Their totals must not be mixed.

**Audit validity.** Inventory and adjudication are model-generated, receive native judgments and can share anchoring errors. Human validation by the study author covers two criterion/format decisions. Complete blinded validation, independent agreement and calibrated no-loss accuracy are not established. Original automated responses and human decisions remain separately identifiable.

**Capture.** Sequential acquisition can retain different temporal content. Viewport filtering, selected-node text, media resolution, frame/shadow-root coverage and compact projection affect information availability. Valid empty DOM exports supply no page text. These are characteristics of the recorded interfaces rather than evidence that every page format is equally observable.

**Rates and costs.** Criteria can depend on the same missing fact. Loss rates measure affected rubric criteria, not independent technical events or absolute completeness. File size is not token cost. Provider totals can be known while input/output billing components are partly unknown; cost estimates must disclose that coverage.

**Reproduction.** Offline analysis reconstructs saved judgments. Repeating provider judgments can produce different labels, and repeating live tasks adds page drift. Source pins and hashes identify artifact identity rather than unchanged websites or validated interpretation.

## 9. Conclusion

`w8-domdiff-bench` provides a browser-agent recording and evaluation framework on the `w8-core` Chromium stack. Independent DOM and screenshot arms measure execution work, while paired observations support within-run evidence audits. The companion `browser-agent-tasks` dataset makes the trajectories, judgments and criterion-level findings available for inspection.

On the same 38 tasks across three trials, DOM uses 14.42% fewer turns and 7.73% fewer actor-plus-matching-verifier tokens. Evidence retention shows a different pattern: DOM has less recorded loss in DOM-driven trajectories, and screenshots have less in screenshot-driven trajectories. The released artifacts provide fixed inputs for inspecting these differences, checking coverage and testing alternative verifiers. They do not establish that one observation format is universally superior.

## Data and Code Availability

The [`w8-domdiff-bench` repository](https://github.com/wootzapp/w8-domdiff-bench) contains the recorder, evaluation workflow and analysis code. The [`browser-agent-tasks` dataset](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks) contains the catalog, frozen rubrics, recordings, trajectories and judgments. [Results](results/README.md) links the machine-readable summary and source-linked category findings.

| Documentation | Purpose |
|---|---|
| [Architecture](docs/architecture.md) | Representation history, components, execution flow and terminology. |
| [Technical report](results/technical-report.md) | Measurement formulas, figures, results and limitations. |
| [Datacard](docs/datacard.md) | Shared settings, observation differences, models and scope. |
| [Task catalog](data/README.md) | Task schema, difficulty and storage. |
| [Runbook](docs/runbook.md) | Setup, browser build, recording, evaluation and reporting commands. |
| [Recordings](docs/recordings.md) | Ledger, state, call and provenance contracts. |
| [Evaluation protocol](docs/evaluation-protocol.md) | Judgment rules, metrics, usage and denominators. |
| [Evidence categories](docs/evidence-categories.md) | Finding categories and annotation identity. |
| [Browser protocol](protocol/README.md) | Source and browser-build controls. |

## Responsible Use

The tasks concern public, read-only browsing. Browser states can contain identifying information or third-party content; redistribution should minimize sensitive material and respect source permissions. Audit labels are automated evidence findings, not validated rewards, expert annotations or application-state correctness oracles.

## 10. References

He, Hongliang, Wenlin Yao, Kaixin Ma, Wenhao Yu, Yong Dai, Hongming Zhang, Zhenzhong Lan, and Dong Yu. 2024. [WebVoyager: Building an End-to-End Web Agent with Large Multimodal Models.](https://doi.org/10.18653/v1/2024.acl-long.371) In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, 6864–90.

Koh, Jing Yu, Robert Lo, Lawrence Jang, Vikram Duvvur, Ming Lim, Po-Yu Huang, Graham Neubig, Shuyan Zhou, Russ Salakhutdinov, and Daniel Fried. 2024. [VisualWebArena: Evaluating Multimodal Agents on Realistic Visual Web Tasks.](https://doi.org/10.18653/v1/2024.acl-long.50) In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, 881–905.

Le Sellier de Chezelles, Thibault, Maxime Gasse, Alexandre Lacoste, Massimo Caccia, Alexandre Drouin, Léo Boisvert, Megh Thakkar, et al. 2025. [The BrowserGym Ecosystem for Web Agent Research.](https://openreview.net/forum?id=5298fKGmv3) *Transactions on Machine Learning Research*.

<a id="ref-rosset-2026"></a>

Rosset, Corby, Pratyusha Sharma, Andrew Zhao, Miguel Gonzalez-Fernandez, and Ahmed Awadallah. 2026. [The Art of Building Verifiers for Computer Use Agents.](https://doi.org/10.48550/arXiv.2604.06240) arXiv preprint arXiv:2604.06240.

WootzApp. [w8-domdiff-bench Benchmark Data and Criterion-Level Audit Records.](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks) Hugging Face dataset.

Xue, Tianci, Weijian Qi, Tianneng Shi, Chan Hee Song, Boyu Gou, Dawn Song, Huan Sun, and Yu Su. 2025. [An Illusion of Progress? Assessing the Current State of Web Agents.](https://openreview.net/forum?id=6jZi4HSs6o) In *Second Conference on Language Modeling*.

Zhou, Shuyan, Frank F. Xu, Hao Zhu, Xuhui Zhou, Robert Lo, Abishek Sridhar, Xianyi Cheng, et al. 2024. [WebArena: A Realistic Web Environment for Building Autonomous Agents.](https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html) In *The Twelfth International Conference on Learning Representations*.

## Appendix A. Formal Definitions and Equations

For task `t`, trial `r`, driving arm `a` and frozen criterion `c`, let `I_c`
contain its required evidence items. For fully annotated comparisons, let `h_{t,r,a,c,m}` be one when the source finding’s primary annotation meets a counted evidence type in [Section 4.4](#44-loss-categories-and-coverage). Availability `A(t,r,a,c,u,m)` is one when
item `u` is supported at the criterion's required specificity by saved format
`m`, including the shared task, executed history and verified URL timeline.
Driver `a` and format `m` each range over DOM (`D`) and screenshot (`S`). The unscoped view sets `h = 1`; the defined-scope view uses each finding's category indicator. Both retain every audited criterion in the denominator.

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

The gap is in percentage points. For equal criterion denominators and a positive
screenshot count, relative DOM loss reduction is

```math
R_a^{\mathrm{loss}}=100\frac{L_{a,S}-L_{a,D}}{L_{a,S}}.
```

For recording `i`, let `J_i` be its received actor responses, `z_j` the reported
response-token total, and `V_i^D` and `V_i^S` the two native verifier totals.
Failed transport attempts remain outside the turn count.

```math
M_i=|J_i|,\qquad A_i=\sum_{j\in J_i}z_j,
```

```math
T_i^{\mathrm{matching}}=A_i+V_i^{a_i},\qquad
T_i^{\mathrm{both}}=A_i+V_i^D+V_i^S,\qquad
T_i^{\mathrm{actor}}=A_i.
```

Input `x_j` and output `y_j` per-turn means use their respective known-usage
response sets. Empty known-usage sets have no mean. Cached input is included in
input; reasoning is included in output.

```math
\overline x_i=\frac{\sum_{j\in J_i^x}x_j}{|J_i^x|},\qquad
\overline y_i=\frac{\sum_{j\in J_i^y}y_j}{|J_i^y|}.
```

For comparable arm totals `X_D` and `X_S`, relative DOM reduction is

```math
R_X=100\frac{X_S-X_D}{X_S}.
```

Category means divide a category's total by its recording count. Ratio figures
show `X_D / X_S` on a `log2(X_D / X_S)` colour scale. The
[technical report](results/technical-report.md#measurement-definitions) defines
matched-cohort membership, coverage and bootstrap intervals alongside these
measurements.

## Appendix B. Recording and Verifier Implementation Details

### B.1 Execution and Recorded State

After an action, the recorder settles, synchronizes the exact target and waits for that target/loader to reach DOMContentLoaded or interactive/complete, followed by two animation frames. The wait reuses the 90-second CDP navigation deadline. Expiry captures the current state without failing the run, and same-document changes do not trigger another navigation wait.

Each state saves `dom.json`, viewport-scoped `dom_full.txt`, `dom_model.json`, `dom_model.txt`, `screenshot.png` and `capture.json`. The DOM arm additionally saves `agent_browser_actions.txt`. A source state's `action.json` describes the executed action from that state. `task.json`, `manifest.json`, `final.json`, `decisions.jsonl`, `trajectory.jsonl`, `web_surfer.log` and per-turn request/response receipts connect these files to the execution.

The common limits are 200 received actor turns, 10,000 output tokens, 8,000 memory characters and 1,200 action-thought characters. Raw structured capture requests at most 7,000 nodes and 200,000 text characters; projection and context policies are described in the [datacard](docs/datacard.md#recording-contract). The DOM projection's clipping and text limits can affect content without limiting screenshot painting in the same way.

### B.2 Scoring and Audit Settings

Native rubric controls specify five evidence items per criterion, screenshot keypoint threshold three, minimum relevance threshold zero and one voting instance. Native inputs retain a 115,000-token guard and modality-specific packing. All stages in the reported native profile use `gemini-3.5-flash-lite`; both native verifiers run on every recording regardless of actor modality.

Common paired completion receives screenshots plus DOM-model text, action records, final answer and status from that recording. Its criterion verdicts can be success, failure, uncertain or ungraded; they remain diagnostic. Native process scores, outcome judgments and frozen full-score checks are auxiliary and do not define source loss.

Inventory and adjudication retain three validation attempts per operation, with actual attempts and usage saved. Each native operation permits two validation attempts; grouped-analysis exhaustion can enter individual criterion/state fallback operations with their own budgets. Actor transport retries allow two further attempts only for the configured transient errors. These are not repeated model turns unless a response arrives. Model-ID and completion-status acceptance rules, native diagnostics and retry accounting are in the [evaluation protocol](docs/evaluation-protocol.md).

### B.3 Representation Sizes

The matched panel has these measured state-file sizes. Files, rather than tasks, have equal weight. One KiB equals 1,024 bytes.

| Driving arm | Artifact | Files | Mean KiB | Actor page input |
|---|---|---:|---:|---|
| DOM | `dom_model.txt` | 2,413 | 4.18 | Yes |
| DOM | `agent_browser_actions.txt` | 2,413 | 0.98 | Yes |
| DOM | `screenshot.png` | 2,413 | 273.39 | Passive |
| Screenshot | `screenshot.png` | 2,823 | 196.15 | Yes |
| Screenshot | `dom_model.txt` | 2,823 | 4.69 | Passive |

File sizes measure storage rather than model input tokens. Images and DOM text have different provider tokenization, and task memory, schemas, instructions and action history also consume actor context. Passive capture itself makes no actor model call.

<a id="7-run-the-benchmark"></a>

### B.4 Running Prepared-Pair Evaluation

Setup requires Linux or WSL 2, Python 3.10 or higher, Git and network access. Recording additionally uses Docker Engine with Compose and Buildx, `rsync`, a Chromium build and its local source overlay. The image is `w8-core:domdiff-bench`, with `SYS_NICE` configured for its browser service. Model requests use `GEMINI_API_KEY` through direct GenerateContent calls.

The [runbook](docs/runbook.md) specifies environment configuration, isolated container names/ports, browser payload preparation, image verification, frozen-rubric preparation, recording, judging and export. The pilot uses `task_01`, `task_12`, `task_29` and `task_35`, one per difficulty. The launcher supports any positive trial count `k`, paired alternating order and ledger resume. The reported collection has three trials per arm.

Evaluation uses `--stage evaluate` for common completion, both native verifiers and evidence inventory, and `--stage adjudicate` for final audit decisions from saved inventory. Final adjudication requires scheduled actors and technical continuations to finish. Offline reproduction of saved measurements is separate and makes no generation calls.

## Appendix C. Dataset Provenance and Audit-Label Reconstruction

Each recording binds its task and catalog, browser source, actor settings and observation artifacts. Each evaluation binds the recording, frozen rubric, judge profile, prompt/schema identities and result hashes. Published provenance identifies the selected artifacts independently of website changes.

Extraction reads the final adjudicated screenshot and DOM flags, checks duplicated criterion flags and preserves their driver identity. Native verifier misses remain separate. Source-loss categories join on run, arm, profile, task, criterion, format and the finding hash. States missing either format or navigating during acquisition remain outside audit directional decisions; the same state indices apply to both sides.

All 240 final audits remain available, including six technical-outcome diagnostics. Primary measurements use the matched 38-task panel, while available and paired task/trial summaries retain their explicit coverage. Missing results are never imputed as zero loss. These checks reproduce recorded decisions; they do not replace source interpretation with a hash comparison.

## Appendix D. Full Statistical Reanalysis

### D.1 Paired Counts and Usage

All arithmetic uses unrounded provider totals and saved criterion flags joined to the report annotations. Evidence rates count the types in [Section 4.4](#44-loss-categories-and-coverage), retaining all audited frozen criteria in each denominator. Aggregate counts sum criterion findings rather than treating multiple criteria affected by one omission as independent capture events. Token reductions compare the same task/trial pairs in their stated cohort.

The paired hierarchical calculation uses 20,000 resamples with seed 0. Each draw samples tasks and then trials within each sampled task, retaining all criteria and both formats together. Inclusive percentile bounds give the 95% intervals. The analysis holds saved audit labels fixed and does not model annotation error.

In the screenshot-driven group, 3,639 resamples contain zero screenshot losses, making relative reduction undefined. Those draws remain in the rate and rate-difference calculations and are excluded only from relative-reduction bounds. The machine-readable summary records this coverage. The DOM-driven rate-difference interval is positive, while the screenshot-driven interval includes zero. These intervals describe the outcome-informed counted scope with its assignments fixed; unscoped gap intervals span zero in both drivers. Neither view establishes population-level format dominance.

### D.2 Cohort Restrictions

The complete schedule contains 40 tasks × two arms × three trials. Available nontechnical analysis removes each final technical-failure recording independently. Paired task/trial analysis requires both arms of a task/trial to qualify. The primary panel intersects these tasks across every trial and both arms, leaving 38 tasks. `task_33` has a technical screenshot outcome in `run1` and technical outcomes in both arms in `run2` and `run3`; `task_27` has a technical DOM outcome in `run1`. These restrictions do not use completion grades or audit loss values.

### D.3 Offline Reproduction

From the repository root with the published recordings and evaluations in their relative locations:

```bash
./scripts/run-comparison \
  --ledger recordings/run1/ledger.jsonl recordings/run2/ledger.jsonl recordings/run3/ledger.jsonl \
  --output .runtime/analysis
```

The command validates recorded controls, reads the saved results and writes offline summaries. Its output path must be available; report collisions use the command's sequence naming. Compare the cohort counts, actor usage, matching-native usage, evidence denominators and category counts with [results/summary.json](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/summary.json). No actor or judge generation is needed to reproduce saved-label arithmetic.

### D.4 Source Verification

The recording manifest and capture receipts identify state artifacts and actual browser provenance. The ledger selects final attempts; evaluation receipts bind their completion, native and audit artifacts. The category TSV identifies each annotation's corresponding adjudicated finding. File-byte hashes and canonical JSON hashes are distinct: rubric, trajectory and finding identities use the relevant parsed object, while artifact hashes identify stored file bytes.

Verification covers input identity, frozen-rubric alignment, retained usage and counting rules. It does not independently establish the accuracy of image interpretation, page facts or model-generated judgments.

## Appendix E. Complete Tables and Reproducibility Materials

### E.1 Analysis Program

The [ledger aggregator](w8bench/verifier/run_full_comparison.py) validates scheduled recordings and effective controls. [Per-recording metrics](w8bench/verifier/run_metrics.py) accounts for actor and judge usage, and [paired metrics](w8bench/verifier/paired_metrics.py) computes arm/category summaries and matched comparisons. [Recorded audit aggregation](w8bench/verifier/aggregate_runs.py) supplies within-driver saved-label analysis.

### E.2 Criterion Records

Saved audits under `evaluations/runN/<arm>/<task>/primary/evidence_audit.json` retain every frozen criterion, including no-loss decisions, source explanations and citations. `criterion_index` is zero-based. The criterion export retains original `screenshot_evidence_loss` and `dom_model_evidence_loss` flags alongside reported source flags, human decisions and `screenshot_counted_loss` / `dom_model_counted_loss`, the scoped indicators used by the metric. The [category table](results/evidence_categories.tsv) contains counted representation-level findings and annotation identities. A source-loss flag and a verifier-miss flag describe different events.

### E.3 Task Summaries

[summary.json](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/summary.json) contains the exact aggregate metrics, stated cohorts, exclusions and coverage. Per-task and paired records are linked by the [results index](results/README.md). Their identities preserve task, trial, driver, recording fingerprint and frozen rubric.

### E.4 Reference Results

The [technical report](results/technical-report.md) presents the method, formulas, measured results and limitations. The [results index](results/README.md) links its figures and numerical artifacts. The published dataset contains the underlying raw, prepared and evaluated evidence. Rates are stored as fractions and rendered as percentages; calculations use unrounded counts.

### E.5 Source Records

The [browser build record](protocol/browser-build.json) pins the Chromium source, overlay and browser payload. The [package integrity manifests](manifests/) identify native-verifier implementation resources. Recording hashes, source receipts and evaluation fingerprints identify the inputs actually used for each reported result. The dataset revision identifies the published artifacts.
