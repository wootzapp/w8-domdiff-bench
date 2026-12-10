# Efficiency and Evidence Retention in Browser-Agent Evaluation: A Paired Audit of Screenshots and DOM

WootzApp

##### Abstract

Efficiency claims are made from separate runs and retention claims from paired screenshots and DOM within w8-domdiff-bench’s recordings. All runs use the w8-core stack for Chromium-based browsing. Actors in separate runs that follow a DOM/reference policy or a screenshot/coordinate policy use the same model, tasks, and settings aside from observation and action space. At all visited web states both formats of observations are retained privately. Efficiency results on the 38-task panel (of the 40-task, three-trial-per-arm, 240-recording browser-agent-tasks) are 14.42% fewer model turns and 7.73% fewer actor-plus-matching-verifier tokens for DOM/reference. The 95% confidence intervals for efficiency include zero for paired differences and long trajectories with screenshots contribute substantially to summary differences though are included in summarised results. Retention results using an audit of sources of information available within each recording show 63 instances of information being unaccounted for with screenshots and 59 with DOM/reference (6.35% relatively fewer with DOM/reference). Adjusting for counted scope of criteria assessment, there were 57 instances (out of 1,812 criteria assessed) (3.15%) of loss of evidence for screenshot and 13 (0.72%) for DOM, corresponding to a 77.19% (relative) decrease in loss of evidence for DOM. In both analyses the driver is included and all criteria comprise the denominators. The study’s author double-checked two findings of no information lost. Results on retention and efficiency pertain to the choices made in implementing w8-domdiff-bench and the browser-agent-tasks (none of which affect task completion rates that are only reported for diagnosis) and should not be construed as evidence of similar task performance or the superiority of one observation type overall.

**Keywords:** browser agents; DOM representation; screenshot observations; model turns; token usage; evidence auditing.

### 1 Introduction

The information a browser agent receives from browsing informs its control of the browser as well as any ex-post assessment. Each interaction with the agent’s model necessitates a turn and incurs token usage. What’s retained about web states and the agent’s controls may be assessed for informing answers to questions. Different types of observations of a web state have different affordances for efficiency and retention of information.

Efficiency is best assessed by comparing separate runs ostensibly attempting to achieve the same goal while retention of information is best assessed by comparing different representations available from the same run (e.g., making identical choices of where to navigate and how much to scroll). We undertake both types of assessment using w8-domdiff-bench. In particular, after actors browse with either DOM/reference or screenshot/coordinate policies, we assess efficiency using two verifiers that natively align with each actor policy as well as retention using an audit of information sources available in recordings. Assessments adhere to a common rubric that’s finalised prior to use.

The companion `browser-agent-tasks` dataset contains 40 public tasks across four difficulty levels and three trials per arm. The matched panel retains 38 tasks, 114 recordings per arm and 906 criterion observations per driver. DOM uses fewer turns and actor-plus-matching-verifier tokens overall, while the lower-loss format's point estimate depends on the driver. The release separates execution work, recorded support and verifier interpretation. Completion grades remain diagnostic and do not determine inclusion or rank the arms.

### 2 Related Work

**Browser benchmarks and observation interfaces.** [Zhou et al. (2024)](#references) introduce WebArena for assessing functional completion of tasks using consistent instantiations of websites. [Koh et al. (2024)](#references) extend this line of work with VisualWebArena to incorporate tasks that necessitate visual comprehension. BrowserGym contributes interfaces for observations (including screenshots and the DOM) and tasks.

**Trajectory verification.** Some approaches to verifying trajectory-level task accomplishment in live websites include multimodal assessment ([He et al., 2024](#references)) or emphasising pertinent interim screenshots ([Xue et al., 2025](#references)). [Rosset et al. (2026)](#references) amalgamate facets of verification including authoring rubrics and appraising outcomes and processes as well as validity relative to circumstances and handling of information. Our verifier that natively aligns with screenshots heeds this rubric-centric procedure whereas the one that natively aligns with the DOM privileges sequenced textual evidence. Efforts to manually verify a subset of WebArena ([Gan et al., 2026](#references)) reveal differences from task accomplishment metrics. Before ascribing differences in verification to metrics we audit available sources of information.

**Observation reduction.** [Enomoto et al. (2026)](#references) appraise pared-down renditions of HTML partly through information pertinent to tasks that’s retained (Minimal Failure Sets) and correlations with efficacy. Our metric of retention is contingent on rubrics and assessed ex-post. It can ascertain lopsided retention between paired observations occasioned by a policy of browsing but isn’t substantiated as surrogating efficacy. We also appraise entire observation interfaces configured for w8-domdiff-bench instead of singling out condensed renditions of the DOM vis-à-vis accessibility trees or undifferentiated DOM.

### 3 Experiment and Recorded Interfaces

#### 3.1 Tasks, rubrics and trials

browser-agent-tasks documents 40 publicly accessible tasks to browse websites read-only. There are 10 tasks apiece considered easy, medium, hard and complex (IDs ascend accordingly). Aside from more onerous tasks tending to traverse more websites and solicit more pieces of information they may necessitate more manoeuvring, stipulations, appraisals or computations. All tasks tolerate 200 turns.

Each task features an injunction, inaugural website, cessation criterion and 6 stipulations appertaining to all tasks.

The catalog assigns `task_01`–`task_10` to easy, `task_11`–`task_20` to medium, `task_21`–`task_30` to hard and `task_31`–`task_40` to complex.

Rubrics per task encompass 5 to 16 summations (318 in aggregate) that are finalised. Rubrics are engendered leveraging augmented injunctions and inaugural websites; they’re scrutinised for congruence and interdependencies and finalised. Rubrics aren’t engendered leveraging what actors perceive or proffer. All trials and both actor policies per task appraise congruent finalised summations.

Trials per task and actor policy is a commensurately pre-chosen integer k ; for browser-agent-tasks k = 3. Per task and trial both actor policies’ efforts ensue one-after-another. Which actor policy inaugurates transmutates amongst tasks and trials. Efforts initiate employing a pristine perambulator persona devoid of antecedent recollections or manoeuvres. Transmutating which actor policy inaugurates ameliorates but doesn’t obviate an inauguration effect given websites aren’t arrested in time and are accessible to all.

#### 3.2 Representation and framework development

We desire representations conducive to discerning modifications wrought by manoeuvres hence pursue elaborately architected appraisals of websites. One such representation christened DOM-model (or DOM-diff Optimized) portrays appraisals discretely. Capabilities germane to browser-agent-tasks and w8-domdiff-bench are enumerated below.

| Stage | Capability |
| --- | --- |
| Detailed DOM and DOM-diff | Structured text, attributes, relationships and geometry, with pre/post-action comparisons. |
| DOM-model | Compact per-state content, tables, media, controls, relationships and scroll context, without reconstructing a diff sequence. |
| Browser capture | Browser-native snapshot processing, visible paragraph text, exact target identity, document readiness and bounded crash recovery in `w8-core`. |
| Task corpus | Initial 100-task source-loss collection; 40-task comparison catalog with ten tasks each at easy, medium, hard and complex difficulty. |
| Paired execution | Independent DOM/reference and screenshot/coordinate actors, private capture of both formats, fresh profiles, alternating order and configurable trials. |
| Evaluation and accounting | Frozen rubrics, native judge profiles, within-run loss audits, response-based turns and matching-verifier token accounting. |

**Table 1:** Representation and benchmark development. The measured configuration combines these capabilities; the study does not estimate a separate performance effect for each stage.

Gemini-based algorithms expound manoeuvres actors employ to perambulate websites; engender rubrics; verify congruously with actors that perceived screenshots or DOM-models; and audit information retention congruously with actors that perceived screenshots or DOM-models.

#### 3.3 DOM-model and screenshot observations

Wootzapp Browser runs in the Chromium-based `w8-core` container. ChromiumRL exports structured page state, while the Chrome DevTools Protocol (CDP) provides browser input, target control and screenshots. DOM-model selection and grouping operate on the captured Chromium snapshot. Each `dom_model.txt` is a self-contained observation of that state.

The DOM actor receives this compact text and a viewport-filtered interactive reference list. Numeric ChromiumRL identifiers are masked in actor-facing text; executable references belong to a separate namespace. The screenshot actor receives the saved viewport PNG once per request, using global `MEDIA_RESOLUTION_HIGH`. The viewport is $`1365\times768`$ CSS pixels at device pixel ratio one. Screenshot coordinates are integers in $`[0,1000]`$ on each axis and are converted once to the captured viewport's CSS coordinates. Reference clicks can scroll targets into view; coordinate clicks operate at a viewport point. This targeting difference is part of the interface comparison.

Both actors receive the task, current document URL, turn budget, bounded memory and standardized recent action statuses. Private DOM context, backend diagnostics and stall advisories do not enter either actor's history. DOM requests contain no image, and screenshot requests contain no extracted page text or references. Table 2 lists the model roles. Common actor settings are MEDIUM thinking, a 10,000-token output maximum and an 8,000-character task memory.

| Role | Configured model |
| --- | --- |
| Actor, both arms | `gemini-3.8-flash` |
| Rubric generation and dependency check | `gemini-3.1-pro-preview` |
| Native DOM and screenshot verifiers | `gemini-3.5-flash-lite` |
| Common paired completion | `gemini-3.6-flash` |
| Evidence inventory | `gemini-3.1-pro-preview` |
| Evidence adjudication | `gemini-4-argon` |

**Table 2:** Model roles in the reported collection. Requests use Google's direct GenerateContent API. Configured and returned identities and usage are retained in call receipts. The optional native Pro profile is not included in the reported primary-profile results.

#### 3.4 Paired capture and eligibility

After browser input, the recorder settles and synchronizes the exact page target. For a navigation, it waits for the target/frame/loader to reach DOMContentLoaded or an interactive/complete readiness state, then two animation frames. The wait reuses the 90-second CDP navigation deadline. Expiry permits capture of the current state; same-document changes do not trigger another navigation wait.

Raw DOM, screenshot and DOM-arm references are acquired before bulk projection and writing. Per-state receipts record target identity, acquisition order, timings, observed URLs and navigation during capture. Sequential acquisition can retain different temporal content even without a URL change; observed content and paint activity remain diagnostic.

An empty structured export is a valid observation, distinct from a missing file. A PDF viewer can therefore produce an explicit `[No exportable DOM content]` marker while its screenshot shows the rendered document. The actor receives no OCR or extracted PDF text. The structured capture is viewport-oriented and bounded; selected-node text can retain hidden, collapsed or partly offscreen content. Screenshots can preserve painted frame, shadow-tree, image, canvas and CSS-generated content absent from the text projection. Visible-text handling for scrolled inline-rich paragraphs covers `<p>` elements.

Native verifiers retain all available states in their format, including navigation-flagged ones. Audit eligibility requires paired capture without navigation during acquisition and uses identical state indices on both sides. A saved empty export counts as present. Unavailable audits have no loss value.

#### 3.5 Evaluation and operational outcomes

Both native verifiers receive the same task, executed-action history, final answer and frozen rubric, with their own representation as page evidence. The controlled native configuration uses up to five evidence items per criterion, one voting instance, a screenshot keypoint threshold of three and a 115,000-token input guard. Inventory and adjudication receive all eligible paired evidence from that recording, beyond the native selections, together with both native results. The common completion judge receives screenshots and DOM-model text from the same run in both arms. Completion and native process or outcome scores remain auxiliary to the source-loss measurement.

Judges share a verified URL timeline, including the initial state. Navigation arguments express intent; observed metadata establishes location. A required URL already supplied by shared context need not appear in screenshot pixels, but page-specific facts and action effects require evidence. Instructions and final claims do not prove execution.

Native validation operations permit an initial response and one correction. Grouped-analysis fallback can create individual criterion/state operations with the same budget. Audit validation has a separate three-attempt budget. All recorded validation usage is included in its stage's totals. Failed actor transport attempts are separately recorded, with bounded retries for transient errors. A first technical failure permits one fresh additional attempt under the launcher's shared policy. If that attempt is also technical, the final outcome remains technical. Final-attempt efficiency and earlier technical usage remain separate. Figure 1 shows the measurement boundary.

```mermaid
---
config:
  theme: base
  themeVariables:
    background: "#ffffff"
    primaryTextColor: "#111111"
    lineColor: "#111111"
  flowchart:
    htmlLabels: false
---
flowchart TB
    subgraph panel[" "]
    direction TB
    task("Task definition and shared actor settings")
    da("`DOM actor
Text and executable references`")
    sa("`Screenshot actor
Image and coordinate actions`")
    dr("`DOM-driven recording
Private screenshot–DOM pairs`")
    sr("`Screenshot-driven recording
Private screenshot–DOM pairs`")
    dv("`Evaluation of this recording
Frozen rubric; both native verifiers
Completion; inventory and adjudication`")
    sv("`Evaluation of this recording
Frozen rubric; both native verifiers
Completion; inventory and adjudication`")
    dout("`Turns and matching-verifier tokens
Screenshot loss; DOM loss`")
    sout("`Turns and matching-verifier tokens
Screenshot loss; DOM loss`")
    task --> da
    task --> sa
    da --> dr
    dr --> dv
    dv --> dout
    sa --> sr
    sr --> sv
    sv --> sout
    end
    style panel fill:#FFFFFF,stroke:#FFFFFF,color:#111111
    classDef common fill:#FAFAFA,stroke:#8C8C8C,color:#111111
    classDef dom fill:#F9F0F1,stroke:#AA243B,color:#111111
    classDef screenshot fill:#FEF4EA,stroke:#F28E2B,color:#111111
    class task common
    class da,dr,dv,dout dom
    class sa,sr,sv,sout screenshot
    linkStyle 2,3,4 stroke:#AA243B
    linkStyle 5,6,7 stroke:#F28E2B
```

**Figure 1:** Independent executions, paired evidence within each execution. The same frozen task rubric is used in both branches. Each audit compares only its own recording's formats; the arm comparison retains which actor selected the trajectory. No source evidence crosses between the recordings.

### 4 Measures and Analysis

#### 4.1 Units and comparison cohorts

Index a final recording by task $`t`$, trial $`r\in\{1,\ldots,k\}`$ and driver $`a\in\{D,S\}`$. Each retains formats $`m\in\{D,S\}`$ regardless of its driver: either driver can produce a loss in either format.

Let $`e_{t,r,a}=1`$ when a final recording exists with a nontechnical outcome. The fully matched task panel is

```math
\mathcal P=\{t:e_{t,r,a}=1\text{ for every }r,a\},\qquad N_a=|\mathcal P|k.
```

This panel holds task membership fixed across arms and trials. We also retain available nontechnical recordings and task/trial pairs where both arms qualify as separate coverage views. Table 3 reconciles their denominators. Completion grades and loss values are not selection criteria.

| Coverage view | Recordings | Task/trial pairs |
| --- | ---: | ---: |
| Complete schedule: 40 tasks, two arms, three trials | 240 | 120 |
| Available final nontechnical recordings | 234 | — |
| Nontechnical in both arms within a task/trial | 232 | 116 |
| Same tasks in both arms in every trial | 228 | 114 |

**Table 3:** Comparison cohorts. There are six final technical outcomes. The primary panel excludes `task_27` and `task_33` across all arms and trials, leaving 38 tasks and 302 frozen criteria per driving arm per trial. The 114 pairs give 114 recordings in each arm.

#### 4.2 Model turns and token usage

A model turn is one received actor response, including a rejected proposal, a parse failure or a terminal answer. Failed transport attempts do not consume a turn. For recording $`i=(t,r,a)`$, let $`J_i`$ contain its received responses, $`z_j`$ their reported total tokens, and $`V_i^D,V_i^S`$ the two native verifier totals, including validation calls. Then

```math
M_i=|J_i|,\qquad A_i=\sum_{j\in J_i}z_j.
```

The three token scopes, reported in this order, are

```math
\begin{aligned}
T_i^{\mathrm{matching}} &= A_i+V_i^{a}, \\
T_i^{\mathrm{both}} &= A_i+V_i^D+V_i^S, \\
T_i^{\mathrm{actor}} &= A_i.
\end{aligned}
```

The matching verifier is DOM for a DOM driver and screenshot for a screenshot driver. Both verifiers run on every recording. Common completion, inventory, adjudication, rubrics and technical attempts are separately accounted overhead.

Cached input belongs to input tokens, and reasoning belongs to output tokens; neither is added twice. Provider totals are preserved when native input/output components are incomplete. Missing usage is unknown. For known input $`x_j`$ and output $`y_j`$, per-turn means use their respective known-usage response sets:

```math
\bar x_i=\frac{\sum_{j\in J_i^x}x_j}{|J_i^x|},\qquad \bar y_i=\frac{\sum_{j\in J_i^y}y_j}{|J_i^y|}.
```

An empty known-usage set has no mean. For comparable arm totals $`X_D,X_S`$, the relative DOM reduction is

```math
R_X=100\frac{X_S-X_D}{X_S}. \qquad \text{(7)}
```

Negative values indicate greater DOM usage. Categories use per-recording means because the retained hard and complex groups contain fewer tasks than the easy and medium groups. Tokens measure recorded model work; they do not establish monetary cost or task correctness.

#### 4.3 Directional evidence loss

Reported flags use a recorded human decision where available and the automated decision otherwise. Original automated responses and human validation records remain separately identifiable. The rule applies before either evidence scope.

Each frozen criterion $`c`$ specifies required evidence items $`\mathcal I_c`$. The unscoped view sets the scope indicator $`h_{t,r,a,c,m}=1`$. A defined-scope sensitivity sets it from the finding's primary category: exact text and values, URLs, control states, table entries, label–value links, capture omissions, or operative rules and conditions. Both formats use the same scope. Let $`B_{t,r,a,c,u,m}`$ be one when required item $`u`$ is available at the criterion's specificity in format $`m`$, including eligible shared context. A directional loss occurs when one representation omits an item the other preserves:

```math
\begin{aligned}
\ell_{t,r,a,c,S}&=h_{t,r,a,c,S}\,\mathbf1\{\exists u\in\mathcal I_c: B_{t,r,a,c,u,S}=0\land B_{t,r,a,c,u,D}=1\}, \qquad \text{(8)} \\
\ell_{t,r,a,c,D}&=h_{t,r,a,c,D}\,\mathbf1\{\exists u\in\mathcal I_c: B_{t,r,a,c,u,D}=0\land B_{t,r,a,c,u,S}=1\}. \qquad \text{(9)}
\end{aligned}
```

We define source loss as at most one per criterion per source. Different criteria may still fail in each source, resulting in dual source-loss flags. Absence of loss flags does not imply agreement because evidence may be missing from both sources.

Different required items can be missing on the two sides, producing both flags for the same criterion.

For audited criterion observations $`C_a`$ under driver $`a`$, define

```math
\begin{aligned}
L_{a,m}&=\sum_{(t,r,c)\in C_a}\ell_{t,r,a,c,m},& p_{a,m}&=100\frac{L_{a,m}}{|C_a|}, \\
\Delta_a&=p_{a,S}-p_{a,D},& R_a^{\mathrm{loss}}&=100\frac{L_{a,S}-L_{a,D}}{L_{a,S}} \quad(L_{a,S} > 0).
\end{aligned}
```

The gap $`\Delta_a`$ is in percentage points. Equation 10’s denominators include all criteria audited under frozen criteria sets, including those with losses in neither source, and native source-side penalty does not introduce audit source criteria. Loss rates weight criteria equally, so tasks with more criteria receive more weight in loss-rate pooling. A fact can influence loss flags for multiple criteria.

Source losses are distinct from verifier misses, in which the verifier ignores or misunderstands evidence present in its source.

#### 4.4 Categories, coverage and uncertainty

The evidence categories were defined before the three runs. Individual findings are annotated using the same category definitions in both formats.

The 52 outside-scope assignments concern definitions, causal explanations and methodological qualifications: six screenshot-side and 46 DOM-side findings. Original automated flags remain in the criterion export beside `screenshot_counted_loss` and `dom_model_counted_loss`. Unclassified findings retain their flags and annotation coverage.

We estimate uncertainty using task-then-trial bootstrapping (sample tasks with replacement, then sample trials within tasks; criteria and both sources move together), recomputing pooled rates and ∆ a from bootstrapped criteria-level losses (Equation 10), and usage differences from bootstrapped aggregated usage (Equation 7) using both actor conditions within task/trial bootstrap samples for computational efficiency. We use 20,000 bootstrap replicates (seed 0) and report empirical inclusive 2.5th and 97.5th percentiles as uncertainty intervals. Intervals hold source labels and scope assignments fixed; they do not account for annotation error or shared-site effects.

### 5 Results

#### 5.1 Execution work on the matched panel

On the matched panel (n = 114 recordings per condition), screenshot condition incurs more actor model calls (mean 24.76; median 16) than the DOM condition (mean 21.19; median 14), but less tokens per model call (pooled across actors 3,818.76 screenshot vs. 4,321.53 DOM). Depending on aggregation, total screenshot actor token usage can be higher or lower than DOM. Actor usage includes all input/output tokens for responses in our matched panel; however, token accounting for costs may be incomplete because some LLM API calls provide usage information aggregated over billing-relevant units.

| Measurement | DOM | Screenshot | DOM reduction |
| --- | ---: | ---: | ---: |
| Actor + matching verifier tokens | 43,063,232 | 46,672,549 | 7.73% |
| Actor + both verifiers tokens | 75,342,700 | 84,164,906 | 10.48% |
| Actor-only tokens | 10,440,825 | 10,780,367 | 3.15% |
| Model turns | 2,416 | 2,823 | 14.42% |

**Table 4:** Primary matched-panel totals over three trials. Every percentage uses the screenshot total as its denominator. Validation calls remain in native usage; other judging and technical-attempt costs are separately retained.

Longer screenshot trajectories reflect real incurred compute, and we retain them in our primary analyses; these additional quantities provide insight into sensitivity and concentration. Trial 2 exhibits a slightly higher number of model turns for DOM compared to screenshot, but lower tokens incurred by matching verifier compared to screenshot. We report all quantities across trials in Appendix B including distributions of number of model turns.

| Arm | Actor tokens | Matching verifier | States | Verifier/state |
| --- | ---: | ---: | ---: | ---: |
| DOM | 10,440,825 | 32,622,407 | 2,413 | 13,519.44 |
| Screenshot | 10,780,367 | 35,892,182 | 2,823 | 12,714.20 |

**Table 5:** Actor/native decomposition. Verifier/state divides total native tokens by captured states, including global stages; it is not a marginal state cost.

The verifier difference supplies 90.59% of the matching-inclusive saving. DOM retains fewer states but has higher verifier tokens per state (Table 5); the decomposition does not establish that shorter execution alone caused the saving.

Paired 95% efficiency intervals span zero: matching-verifier tokens $`[-15.18,24.78]\%`$, both-verifier tokens $`[-9.90,25.97]\%`$, actor-only tokens $`[-33.70,28.20]\%`$, and turns $`[-23.40,39.05]\%`$. Median paired reductions are 2.11% for matching-verifier tokens and 5.74% for turns. In 59 task×trial pairs DOM required fewer turns, in 30 screenshot did, and 25 were tied.

Completion (across task×trial pairs) was success 95, uncertain 1, failure 18 for DOM and success 98, uncertain 1, failure 15 for screenshot. Restricting to the 88 task×trial pairs where both methods succeeded, compared to screenshot, DOM incurred 14.55% fewer model turns, 4.93% fewer tokens including matching verifier, 9.26% fewer tokens including both verifiers, and 1.48% more actor-only tokens. These quantities conditioned on both methods succeeding provide diagnostic insight, but are not the basis of our primary analyses.

On the matched panel, the largest source of difference in model turns and tokens including only matching verifiers are concentrated in a few task×trials. Excluding three task×trials that account for most of the advantage in model turns for DOM compared to screenshot (together these three account for 385 of the 407 difference in summed model turns; 94.6%), over the remaining 111 task×trials DOM incurs 0.94% fewer model turns and 0.36% more tokens including matching verifier than screenshot.

Symmetrically retaining pairs where neither arm reaches 160 turns gives 112 pairs and reductions of 16.08% and 8.90%, respectively. No retained run ended by the turn cap, though some reached 199 or 200 responses.

```mermaid
---
config:
  xyChart:
    width: 900
    height: 520
    xAxis:
      titlePadding: 20
      labelPadding: 12
      showAxisLine: false
      showTick: false
      labelFontSize: 15
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B, #808080"
---
xychart-beta horizontal
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Actor + matching verifier"
    x-axis "Red: DOM · Orange: Screenshot" ["​", "​​", "DOM (43.06M)", "Screenshot (46.67M)", "​​​", "​​​​"]
    y-axis "Screenshot = 100" 5 --> 132
    bar [0, 0, 92.2667240651, 0, 0, 0]
    bar [0, 0, 0, 100.0000000000, 0, 0]
    line [100, 100, 100, 100, 100, 100]
```

```mermaid
---
config:
  xyChart:
    width: 900
    height: 520
    xAxis:
      titlePadding: 20
      labelPadding: 12
      showAxisLine: false
      showTick: false
      labelFontSize: 15
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B, #808080"
---
xychart-beta horizontal
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Actor + both verifiers"
    x-axis "Red: DOM · Orange: Screenshot" ["​", "​​", "DOM (75.34M)", "Screenshot (84.16M)", "​​​", "​​​​"]
    y-axis "Screenshot = 100" 5 --> 132
    bar [0, 0, 89.5179518171, 0, 0, 0]
    bar [0, 0, 0, 100.0000000000, 0, 0]
    line [100, 100, 100, 100, 100, 100]
```

```mermaid
---
config:
  xyChart:
    width: 900
    height: 520
    xAxis:
      titlePadding: 20
      labelPadding: 12
      showAxisLine: false
      showTick: false
      labelFontSize: 15
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B, #808080"
---
xychart-beta horizontal
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Actor only"
    x-axis "Red: DOM · Orange: Screenshot" ["​", "​​", "DOM (10.44M)", "Screenshot (10.78M)", "​​​", "​​​​"]
    y-axis "Screenshot = 100" 5 --> 132
    bar [0, 0, 96.8503669680, 0, 0, 0]
    bar [0, 0, 0, 100.0000000000, 0, 0]
    line [100, 100, 100, 100, 100, 100]
```

```mermaid
---
config:
  xyChart:
    width: 900
    height: 520
    xAxis:
      titlePadding: 20
      labelPadding: 12
      showAxisLine: false
      showTick: false
      labelFontSize: 15
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B, #808080"
---
xychart-beta horizontal
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Model turns"
    x-axis "Red: DOM · Orange: Screenshot" ["​", "​​", "DOM (2,416)", "Screenshot (2,823)", "​​​", "​​​​"]
    y-axis "Screenshot = 100" 5 --> 132
    bar [0, 0, 85.5827134254, 0, 0, 0]
    bar [0, 0, 0, 100.0000000000, 0, 0]
    line [100, 100, 100, 100, 100, 100]
```

**Figure 2:** Resource use on the matched panel. Each panel indexes the screenshot total to 100 and labels both recorded totals. Token scopes are actor plus matching verifier, actor plus both verifiers, and actor only, followed by model turns.

#### 5.2 Loss of evidence is source-dependent

Each driver contributes 302 frozen criteria per trial and 906 overall. Table 6 retains unscoped reported decisions alongside the defined counted scope, using identical recordings and denominators. The lower-loss point estimate reverses between driving arms in both views.

| View / driver | Screenshot loss | DOM loss | Gap: pp [95% interval] |
| --- | ---: | ---: | --- |
| Unscoped / DOM | 59/906 (6.51%) | 29/906 (3.20%) | $`3.31\;[-2.35,\,8.79]`$ |
| Unscoped / Screenshot | 4/906 (0.44%) | 30/906 (3.31%) | $`-2.87\;[-7.64,\,0.23]`$ |
| Scope / DOM | 53/906 (5.85%) | 7/906 (0.77%) | $`5.08\;[1.85,\,9.12]`$ |
| Scope / Screenshot | 4/906 (0.44%) | 6/906 (0.66%) | $`-0.22\;[-1.32,\,0.76]`$ |

**Table 6:** Raw and defined-scope source-loss rates. Gaps are screenshot minus DOM in percentage points. Both unscoped intervals span zero; only the scoped DOM-driven interval is positive. Intervals do not adjust for category selection.

Across all (unscoped) criteria there were 63 instances (out of 1,812 criteria assessed) (3.48%) of loss of evidence for screenshot and 59 (3.26%) for DOM, corresponding to a 6.35% (relative) decrease in loss of evidence for DOM. Adjusting for counted scope of criteria assessment, there were 57 instances (out of 1,812 criteria assessed) (3.15%) of loss of evidence for screenshot and 13 (0.72%) for DOM, corresponding to a 77.19% (relative) decrease in loss of evidence for DOM.

Moreover, across both scopes of criteria considered, pooling across sources of criteria assessment obscures that which approach had less loss of evidence reversed direction depending on the source of criteria assessment.

![Figure 3: Defined-counted-scope sensitivity within each driver’s trajectories.](docs/assets/paper/figure_3.png)

**Figure 3:** Defined-counted-scope sensitivity within each driver's trajectories. Points label counted findings and rates; whiskers show paired task-and-trial 95% intervals. Colours identify the format losing evidence, not the driver. Rate bars alone are not a test of their paired difference.

#### 5.3 Analyses stratified by task difficulty

Stratifying by prespecified task difficulty (retaining 10 easy, 10 medium, 9 hard, and 9 complex tasks; three task×trials per retained task for each method), and comparing tasks within difficulty strata, compared to screenshot DOM incurred fewer tokens including matching verifier (actor and matching verifier’s tokens summed) for hard and complex tasks, similar numbers of such tokens for medium tasks, and more such tokens despite fewer model turns for easy tasks (Table 7).

| Difficulty | Recordings/arm | Matching-token reduction | Turn reduction |
| --- | ---: | ---: | ---: |
| Easy | 30 | −5.78% | 3.51% |
| Medium | 30 | 0.33% | 8.56% |
| Hard | 27 | 8.80% | 16.18% |
| Complex | 27 | 13.25% | 17.88% |

**Table 7:** DOM reductions relative to screenshots by difficulty. Matching-token usage includes the actor and its matching native verifier. Negative values mean greater DOM usage. The common turn cap is unchanged across categories.

Easy DOM recordings use more matching-verifier tokens despite fewer turns. Medium matching-token totals are nearly equal; hard and complex tasks show larger DOM reductions. Actor-only DOM usage is higher for easy (11.23%) and medium (10.94%) tasks. Easy both-verifier totals are nearly equal. Figure 4 reports means without conflating unequal category sizes with research workload.

For DOM as source of criteria assessment, restricting attention to tasks assessed within counted scope of criteria assessment (adjusted-for-scope analysis) there were 16 and nine instances of loss of evidence for screenshot for easy and medium tasks, respectively, and no instances of loss of evidence for DOM; there were no instances of loss of evidence assessed within counted scope of criteria assessment for either approach for corresponding tasks when screenshot was the source of criteria assessment. For hard tasks assessed within counted scope of criteria assessment there were 17 instances of loss of evidence for screenshot (and none for DOM) when DOM was the source of criteria assessment and none for either approach when screenshot was the source of criteria assessment. For complex tasks assessed within counted scope of criteria assessment there were 11 and seven instances of loss of evidence for screenshot and DOM, respectively, when DOM was the source of criteria assessment, and four and six such instances when screenshot was the source of criteria assessment. The respective number of criteria assessed (denominators) when DOM and screenshot were the sources of criteria assessment ranged from 189 (easy tasks) to 204 (medium), 264 (hard), and 249 (complex).

```mermaid
---
config:
  xyChart:
    width: 1100
    height: 550
    xAxis:
      showAxisLine: false
      showTick: false
      labelFontSize: 13
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B"
---
xychart-beta
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Actor + matching verifier"
    x-axis "Red: DOM · Orange: Screenshot" ["Easy (106.4 / 100.6)", "​", "​​", "Medium (375.5 / 376.7)", "​​​", "​​​​", "Hard (410.1 / 449.6)", "​​​​​", "​​​​​​", "Complex (649.4 / 748.6)", "​​​​​​​"]
    y-axis "Mean tokens per recording (thousands)" 40 --> 935.801250000
    bar [106.4334000000, 0, 0, 375.4594000000, 0, 0, 410.0543703704, 0, 0, 649.4437037037, 0]
    bar [0, 100.6130666667, 0, 0, 376.7153333333, 0, 0, 449.6070370370, 0, 0, 748.6410000000]
```

```mermaid
---
config:
  xyChart:
    width: 1100
    height: 550
    xAxis:
      showAxisLine: false
      showTick: false
      labelFontSize: 13
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B"
---
xychart-beta
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Model turns"
    x-axis "Red: DOM · Orange: Screenshot" ["Easy (3.7 / 3.8)", "​", "​​", "Medium (22.8 / 24.9)", "​​​", "​​​​", "Hard (21.1 / 25.2)", "​​​​​", "​​​​​​", "Complex (39.0 / 47.4)", "​​​​​​​"]
    y-axis "Mean turns per recording" 2 --> 59.305555556
    bar [3.6666666667, 0, 0, 22.8000000000, 0, 0, 21.1111111111, 0, 0, 38.9629629630, 0]
    bar [0, 3.8000000000, 0, 0, 24.9333333333, 0, 0, 25.1851851852, 0, 0, 47.4444444444]
```

**Figure 4:** Mean actor-plus-matching-verifier tokens and model turns by difficulty. The same tasks and trials contribute to both arms within each category. Means use 30 recordings per easy/medium arm and 27 per hard/complex arm.

```mermaid
---
config:
  xyChart:
    width: 1100
    height: 550
    xAxis:
      showAxisLine: false
      showTick: false
      labelFontSize: 13
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B"
---
xychart-beta
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "DOM-driven"
    x-axis "Red: DOM loss · Orange: Screenshot loss" ["Easy (0 / 16)", "​", "​​", "Medium (0 / 9)", "​​​", "​​​​", "Hard (0 / 17)", "​​​​​", "​​​​​​", "Complex (7 / 11)", "​​​​​​​"]
    y-axis "Criterion loss rate (%)" 0.4 --> 10.5
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 2.8112449799, 0]
    bar [0, 8.4656084656, 0, 0, 4.4117647059, 0, 0, 6.4393939394, 0, 0, 4.4176706827]
```

```mermaid
---
config:
  xyChart:
    width: 1100
    height: 550
    xAxis:
      showAxisLine: false
      showTick: false
      labelFontSize: 13
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#AA243B, #F28E2B"
---
xychart-beta
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    title "Screenshot-driven"
    x-axis "Red: DOM loss · Orange: Screenshot loss" ["Easy (0 / 0)", "​", "​​", "Medium (0 / 0)", "​​​", "​​​​", "Hard (0 / 0)", "​​​​​", "​​​​​​", "Complex (6 / 4)", "​​​​​​​"]
    y-axis "Criterion loss rate (%)" 0.4 --> 10.5
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 2.4096385542, 0]
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1.6064257028]
```

**Figure 5:** Defined-counted-scope sensitivity by difficulty and driver, with findings above bars. Dark red denotes DOM-format loss and orange screenshot-format loss. Each panel compares formats within its own recordings; zero bars do not imply complete evidence. No category-specific uncertainty interval is estimated.

#### 5.4 Interpretation of loss of evidence findings by difficulty stratum

In total there were 70 findings of loss of evidence assessed within counted scope of criteria assessment (57 and 13 findings pertaining to loss of evidence for screenshot and DOM, respectively), each of which we categorized descriptively (primary category shown in Table 8). Findings of loss of evidence pertained primarily to failure to support determining precise quantities or information in tables, determining and applying relevant instructions or policies, or information not captured in the approach’s source of information. These categories describe the type of piece of information for which there was loss of evidence, not potential reasons (e.g., technical challenges) as to why there may have been loss of evidence.

|  | DOM-driven | DOM-driven | Screenshot-driven | Screenshot-driven |
| --- | ---: | ---: | ---: | ---: |
| Category | Screenshot | DOM | Screenshot | DOM |
| Exact text and values | 23 | 2 | 2 | 3 |
| Table entries | 3 | 0 | 0 | 0 |
| Capture omissions | 0 | 3 | 0 | 3 |
| Rules and conditions | 27 | 2 | 2 | 0 |
| Total | 53 | 7 | 4 | 6 |

**Table 8:** Categories of positive representation–criterion findings. Category assignment does not alter accepted flags. All 70 counted findings have descriptive annotations. URLs, control states, label–value links and Unclassified have zero counted findings. Counts are criterion/format observations, not independent facts.

Counted DOM-driven screenshot losses affect 15 tasks and 31 distinct task/criterion labels; DOM losses affect four tasks and five labels.

Screenshot-driven losses affect two tasks and three labels per format.

Findings of loss of evidence assessed within counted scope of criteria assessment when screenshot was the source of criteria assessment (regardless of format for which loss of evidence pertained) spanned three task descriptions and two tasks for each format. Three tasks ( task_30 , task_10 , task_36 ) accounted for 25 of the 53 findings pertaining to loss of evidence for screenshot when DOM was the source of criteria assessment; findings pertaining to failure to support applying instructions or policies spanned eight tasks (seven for loss of evidence for screenshot; the two findings pertaining to loss of evidence for DOM arose from task_32 and task_36 ), with loss of evidence pertaining to instructions for restarting and policies applicable to museums accounting for 16 of the 29 such findings pertaining to screenshot; and criterion 5 for task_38 gave rise to six findings of loss of evidence for DOM (each arising from a different record). Excluding findings pertaining to task_38 results in 51/4 and 4/3 such findings pertaining to loss of evidence for screenshot/DOM when DOM and screenshot, respectively, were the source of criteria assessment. These findings are not necessarily independent given that multiple findings could pertain to the same piece of information not being supported (either because multiple criteria descriptions invoked such a piece of information or because we did not pool across repeated assessments pertaining to a given task).

#### 5.5 Information pertaining to all states (including those flagged pertaining to navigation)

Table 9 summarizes information pertaining to all states for which we had paired information pertaining to both approaches (including states we flagged pertaining to navigation).

Both formats are present in all 5,236 matched states. The audit uses 5,127; 109 navigation-flagged states remain available to native verifiers but outside directional decisions.

| Driver | Captured states | Audit-eligible | Navigation-flagged |
| --- | ---: | ---: | ---: |
| DOM | 2,413 | 2,388 | 25 |
| Screenshot | 2,823 | 2,739 | 84 |
| Total | 5,236 | 5,127 | 109 |

**Table 9:** State coverage on the matched panel. Navigation counts describe capture eligibility, not task failure. A captured empty DOM export is present evidence; there are no missing-format gaps on this panel.

#### 5.6 Sizes of information pertaining to different approaches

Table 10 summarizes sizes (in KiB) of different pieces of information pertaining to approaches (across all states listed in manifest files pertaining to the subset of 228 recordings for which we had paired assessments, including states flagged pertaining to navigation). dom_model.json (dom_model.txt) files took up 96.48% (88.04%) less space than dom.json (dom_full.txt) files. These comparisons pertain to sizes of different pieces of information pertaining to approaches (across the same set of states), and are not comparisons pertaining to amount of tokens used when interacting with models nor amount of information supported by different approaches.

Every artifact in Table 10 is present in all 5,236 manifest-listed states of the matched 228 recordings, including navigation-flagged states. Sizes are logical file bytes divided by 1,024 for KiB; means weight files and p95 uses inclusive linear interpolation. Technical attempts are outside this population.

| Artifact | Mean KiB | Median KiB | p95 KiB |
| --- | ---: | ---: | ---: |
| `dom.json` | 162.26 | 132.55 | 412.41 |
| `dom_full.txt` | 37.28 | 29.75 | 100.12 |
| `dom_model.json` | 5.71 | 4.95 | 11.31 |
| `dom_model.txt` | 4.46 | 3.79 | 9.46 |
| `screenshot.png` | 231.74 | 162.97 | 681.75 |

**Table 10:** Stored sizes of paired observation artifacts. Each row has 5,236 files; all PNG screenshots are $`1365\times768`$ pixels. Byte sizes are not token counts.

The actor receives compact text plus executable references, or its screenshot; raw and readable DOM exports are private capture artifacts.

```mermaid
---
config:
  xyChart:
    width: 1400
    height: 650
    yAxis:
      labelFontSize: 11
    xAxis:
      showAxisLine: false
      showTick: false
      labelFontSize: 13
      labelPadding: 100
  themeVariables:
    xyChart:
      backgroundColor: "#ffffff"
      titleColor: "#111111"
      xAxisLabelColor: "#111111"
      xAxisTitleColor: "#111111"
      xAxisTickColor: "#111111"
      xAxisLineColor: "#111111"
      yAxisLabelColor: "#111111"
      yAxisTitleColor: "#111111"
      yAxisTickColor: "#111111"
      yAxisLineColor: "#111111"
      plotColorPalette: "#C87180, #BD5466, #B23A4F, #AA243B, #F28E2B"
---
xychart-beta horizontal
    %% Layout notes: labels that look empty are zero-width spaces (U+200B), used as blank
    %% spacer slots between bar groups. The value axis starts just above 0 so that
    %% zero-value bars are not drawn at all.
    x-axis ["dom.json (162.26)", "dom_full.txt (37.28)", "dom_model.json (5.71)", "dom_model.txt (4.46)", "screenshot.png (231.74)"]
    y-axis "Mean stored size (KiB)" 2.7 --> 270
    bar [162.2573512626, 0, 0, 0, 0]
    bar [0, 37.2764057949, 0, 0, 0]
    bar [0, 0, 5.7141447133, 0, 0]
    bar [0, 0, 0, 4.4567725617, 0]
    bar [0, 0, 0, 0, 231.7438058409]
```

**Figure 6:** Mean stored KiB for five observation artifacts on a linear axis starting at zero. Every bar uses the same 5,236 paired states; labels retain mean values, and Table 10 gives the median and p95.

Executable-reference snapshots occur only in the 2,413 DOM-driven states; `agent_browser_actions.txt` averages 0.98 KiB there. It is outside the five-artifact population comparison. DOM-diff is part of the representation's development history; no DOM-diff artifacts occur in these selected states.

### 6 Discussion and Limitations

**Efficiency and answer quality.** Taken together, our results suggest that there are trade-offs pertaining to approaches to interfacing with websites in terms of their effects on efficiency metrics and metrics pertaining to information supported for answering questions pertaining to tasks (with no approach dominating in terms of all such metrics). Even when there is a trade-off in terms of efficiency metrics (e.g., pertaining to number of turns or tokens per turn), it need not manifest itself in terms of metrics pertaining to accuracy of answers (e.g., there were more tokens per turn on average when interfacing with websites based on DOM). Hence, it can be informative to separately summarize metrics pertaining to size of information pertaining to approaches, metrics pertaining to efficiency of interactions with websites, and overall usage metrics.

**Driving policy and capture boundaries.** Independent actors visit different pages, scroll differently and terminate at different points. The driver-specific reversal does not isolate navigation, scroll depth, stopping behaviour or page drift as its cause. Reference clicks can scroll targets into view, unlike coordinate clicks. Viewport selection, accessible names, text projection, media resolution and frame coverage also alter what survives; PDF empty exports are one example. Sequential capture and eligibility further constrain the record. The comparison concerns complete configured interfaces, not an isolated substitution of pixels for text or an intrinsic limit of all DOM and screenshot representations.

NPS/Bodie Island captures expose a compact-projection boundary: browser-side table-cell clipping at 180 characters and coverage marking can omit article text preserved in the structured/full DOM. This is upstream of the Python text renderer. These recordings measure this compact projection.

**Judgment validity.** Native results can anchor automated inventory and adjudication. Source labels and category annotations are retained separately. Provenance checks and bootstrap intervals describe the saved judgments and do not establish universal format superiority.

**Corpus and analysis policy.** Forty read-only research tasks and three trials provide little basis for extrapolation to authenticated, transactional or visually intensive work. No probability-sampling or preregistered collection design is established; difficulty labels describe scope rather than an externally calibrated scale. Fresh profiles and alternating order address browser-local state and fixed sequencing, not changing pages or model aliases. The matched panel balances task membership after technical exclusion without establishing equivalent technical exposure in both arms.

**Reproduction and cost.** Whereas characterizing differences pertaining to metrics based on calculations based on summarized information pertaining to w8-domdiff-bench does not entail interacting with language models, characterizing differences pertaining to metrics based on re-assessing summaries pertaining to interacting with websites based on different approaches to summarizing information pertaining to interacting with websites as well as characterizing differences pertaining to metrics based on summarizing information pertaining to additional interactions with websites could give rise to different summarized information pertaining to such metrics as opposed to summarized information pertaining to such metrics based on w8-domdiff-bench (as well as summarized information pertaining to interacting with websites based on changes pertaining to websites). Known provider totals can coexist with missing billing components, so token comparisons are stronger than exact dollar-cost claims. Judge stages and technical attempts remain in full operational accounting, separately from the arm comparison.

### 7 Conclusion

w8-domdiff-bench summarizes information pertaining to interacting with websites based on both approaches pertaining to interfacing with websites (pertaining to summarizing information pertaining to interacting with websites based on screenshots and summarizing information pertaining to interacting with websites based on DOM), with information pertaining to interacting with websites based on different approaches pertaining to interfacing with websites summarized information pertaining to in tandem. When interfacing with websites based on summarizing information pertaining to interacting with websites based on DOM as opposed to summarizing information pertaining to interacting with websites based on screenshots pertaining to 3 different interactions pertaining to accomplishing 38 different tasks, there were on average 14.42% fewer turns interacting with language models (with differences pertaining to paired interactions spanning 0) and 7.73% fewer tokens being sent to language models pertaining to interacting with websites as well as assessing whether summaries pertaining to interactions with language models satisfied criteria descriptions pertaining to tasks (with differences pertaining to paired interactions spanning 0).

Retention results using an audit of sources of information available within each recording show 63 instances of information being unaccounted for with screenshots and 59 with DOM/reference (6.35% relatively fewer with DOM/reference). Adjusting for counted scope of criteria assessment, there were 57 instances (out of 1,812 criteria assessed) (3.15%) of loss of evidence for screenshot and 13 (0.72%) for DOM, corresponding to a 77.19% (relative) decrease in loss of evidence for DOM.

Driver identity and within-recording pairing distinguish representation gaps from trajectory selection. Results on retention and efficiency pertain to the choices made in implementing w8-domdiff-bench and the browser-agent-tasks (none of which affect task completion rates that are only reported for diagnosis) and should not be construed as evidence of similar task performance or the superiority of one observation type overall.

### Data and Code Availability

The [`w8-domdiff-bench` repository](https://github.com/wootzapp/w8-domdiff-bench) contains browser recording, trajectory preparation, evaluation and offline aggregation code. The [`browser-agent-tasks` dataset](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks) contains task definitions, frozen rubrics, recordings, paired trajectories, judgments and numerical results. The [technical report](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/blob/main/results/technical-report.md) provides the collection's published measurement record. The analysis inputs are identified by the [analysis code snapshot](https://github.com/wootzapp/w8-domdiff-bench/tree/1ed4bbdc2a333280095c016efe7f6e521f557730) and [dataset snapshot](https://huggingface.co/datasets/WootzappLab/browser-agent-tasks/tree/e3c0a655d97bb7af5f1edb8701c39d0271939740). Recordings, evaluation receipts and source citations bind each reported finding to its task, trial and driver.

The [runbook](docs/runbook.md) gives setup and commands. The [architecture](docs/architecture.md), [datacard](docs/datacard.md), [recording guide](docs/recordings.md) and [evaluation protocol](docs/evaluation-protocol.md) describe components, controls, artifacts and scoring. The [catalog guide](data/README.md) defines task fields and difficulty. The [results index](results/README.md) links the numerical artifacts and graphs. [Evidence categories](docs/evidence-categories.md) defines finding types; the [browser protocol](protocol/README.md) documents source and build controls.

### Responsible Use

The tasks concern public, read-only browsing. Browser records can nevertheless contain identifying or third-party page content; redistribution should minimize sensitive material and respect source permissions. Source-availability labels are not validated rewards, expert annotations or application-state correctness oracles. Facts absent from both representations can remain undetected.

### References

Masafumi Enomoto, Ryoma Obara, Haochen Zhang, and Masafumi Oyamada. Revisiting observation reduction for web agents: Comprehensive evaluation with a lightweight framework. *arXiv preprint arXiv:2605.29397*, 2026. [`https://arxiv.org/abs/2605.29397`](https://arxiv.org/abs/2605.29397).

Chengguang Gan, Zimeng He, Yoshihiro Tsujii, Ken-ichiro Kobayashi, Hiroki Itoh, and Kotaro Funakoshi. Auditing web agent evaluation on WebArena-Lite: Human review of outcomes and trajectories. *arXiv preprint arXiv:2610.01491*, 2026. [`https://arxiv.org/abs/2610.01491`](https://arxiv.org/abs/2610.01491).

Hongliang He, Wenlin Yao, Kaixin Ma, Wenhao Yu, Yong Dai, Hongming Zhang, Zhenzhong Lan, and Dong Yu. WebVoyager: Building an end-to-end web agent with large multimodal models. In *Proceedings of ACL*, pages 6864–6890, 2024. [`https://doi.org/10.18653/v1/2024.acl-long.371`](https://doi.org/10.18653/v1/2024.acl-long.371).

Jing Yu Koh, Robert Lo, Lawrence Jang, Vikram Duvvur, Ming Lim, Po-Yu Huang, Graham Neubig, Shuyan Zhou, Russ Salakhutdinov, and Daniel Fried. VisualWebArena: Evaluating multimodal agents on realistic visual web tasks. In *Proceedings of ACL*, pages 881–905, 2024. [`https://doi.org/10.18653/v1/2024.acl-long.50`](https://doi.org/10.18653/v1/2024.acl-long.50).

Thibault Le Sellier de Chezelles, Maxime Gasse, Alexandre Lacoste, Massimo Caccia, Alexandre Drouin, Léo Boisvert, Megh Thakkar, et al. The BrowserGym ecosystem for web agent research. *Transactions on Machine Learning Research*, 2025. [`https://openreview.net/forum?id=5298fKGmv3`](https://openreview.net/forum?id=5298fKGmv3).

Corby Rosset, Pratyusha Sharma, Andrew Zhao, Miguel Gonzalez-Fernandez, and Ahmed Awadallah. The art of building verifiers for computer use agents. *arXiv preprint arXiv:2604.06240*, 2026. [`https://arxiv.org/abs/2604.06240`](https://arxiv.org/abs/2604.06240).

Tianci Xue, Weijian Qi, Tianneng Shi, Chan Hee Song, Boyu Gou, Dawn Song, Huan Sun, and Yu Su. An illusion of progress? Assessing the current state of web agents. In *Second Conference on Language Modeling*, 2025. [`https://openreview.net/forum?id=6jZi4HSs6o`](https://openreview.net/forum?id=6jZi4HSs6o).

Shuyan Zhou, Frank F. Xu, Hao Zhu, Xuhui Zhou, Robert Lo, Abishek Sridhar, Xianyi Cheng, et al. WebArena: A realistic web environment for building autonomous agents. In *The Twelfth International Conference on Learning Representations*, 2024. [`https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html`](https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html).

### A Reproducing the Saved-Label Analysis

**Input identity and extraction.** For each final attempt selected by the ledger, we separately maintain the technical history of the execution. Recording validation checks task/arm/trial identity, source artifacts, frozen rubric bindings, request isolation and effective controls. Criterion extraction reads the adjudicated directional flags, checks duplicated flags for agreement, and preserves the driving arm. Verifier misses and source-loss categories are separate fields. Category annotations join to the corresponding saved finding and supply the scope indicator $`h`$ in Equations 8–9; missing annotations do not imply zero loss. Prepared-pair exports remain outside the immutable recording tree.

The complete catalog has 318 criteria per driver/trial, or 1,908 observations over both arms and three trials. The matched panel has 302 per driver/trial, 1,812 overall and 906 per driver. All 240 final audits remain available, including the six technical-outcome diagnostics outside comparison cohorts.

**Exact bootstrap construction.** For task $`t`$ and trial $`r`$ under driver $`a`$, let $`n_t`$ be its frozen criterion count and $`s_{t,r,a},d_{t,r,a}`$ its screenshot and DOM loss counts. In draw $`b`$, sample $`T=|\mathcal P|`$ task indices $`I_{b,1},\ldots,I_{b,T}`$ uniformly with replacement. For each sampled task, draw $`k`$ trial indices $`R_{b,j,1},\ldots,R_{b,j,k}`$ with replacement from its trials. The paired difference is

```math
\Delta_a^{(b)}=100\, \frac{\displaystyle\sum_{j=1}^{T}\sum_{v=1}^{k} (s_{I_{b,j},R_{b,j,v},a}-d_{I_{b,j},R_{b,j,v},a})} {\displaystyle k\sum_{j=1}^{T}n_{I_{b,j}}}.
```

Rates for each representation format, as well as their relative reduction, are also computed from resampled counts of criteria. We used Python’s random.Random(0) pseudo-random number generator and computed percentiles with statistics.quantiles(..., n=40, method="inclusive") , taking the extreme values as bounds of 95% confidence intervals. For each agent, formats were kept paired. There were 3,639 iterations with no loss using screenshots for the screenshot-conditioned agent. We kept them when computing confidence intervals around (differences in) rates but excluded them for computing (undefined) confidence intervals around relative reductions.

**Offline reproduction.** From the repository root with the published recordings and evaluations in their relative locations:

```bash
./scripts/run-comparison \
  --ledger recordings/run1/ledger.jsonl \
  recordings/run2/ledger.jsonl recordings/run3/ledger.jsonl \
  --output .runtime/analysis
```

The command validates recorded controls, reads the saved results and writes offline summaries. No actor or judge generation is needed to reproduce saved-label arithmetic.

### B Trial and Operational Summaries

The 240 scheduled final outcomes include 194 confirmed completions, 38 confirmed non-completions, two uncertain grades and six technical outcomes after technical status is separated from completion. `task_33` has a technical screenshot outcome in `run1` and technical outcomes in both arms in `run2` and `run3`; `task_27` has a technical DOM outcome in `run1`. These restrictions do not use completion grades or audit loss values.

| Trial | Arm | Turns | Actor + matching | Actor + both | Actor only |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | DOM | 867 | 15,279,673 | 26,704,249 | 3,770,412 |
| 1 | Screenshot | 1,112 | 17,178,645 | 30,883,759 | 4,227,397 |
| 2 | DOM | 854 | 14,576,938 | 25,549,965 | 3,555,058 |
| 2 | Screenshot | 847 | 14,676,836 | 26,516,102 | 3,216,458 |
| 3 | DOM | 695 | 13,206,621 | 23,088,486 | 3,115,355 |
| 3 | Screenshot | 864 | 14,817,068 | 26,765,045 | 3,336,512 |

**Table 11:** Per-trial matched-panel token totals. Each row has 38 final nontechnical recordings. Tokens use provider-reported totals, not rounded figure labels.

| Trial | Driver | Criteria | Screenshot loss | DOM loss |
| --- | --- | ---: | ---: | ---: |
| run1 | DOM | 302 | 16 (5.30%) | 3 (0.99%) |
| run1 | Screenshot | 302 | 3 (0.99%) | 1 (0.33%) |
| run2 | DOM | 302 | 19 (6.29%) | 1 (0.33%) |
| run2 | Screenshot | 302 | 1 (0.33%) | 3 (0.99%) |
| run3 | DOM | 302 | 18 (5.96%) | 3 (0.99%) |
| run3 | Screenshot | 302 | 0 (0.00%) | 2 (0.66%) |

**Table 12:** Defined-scope source-loss counts and criterion-weighted rates by trial and driver. Both formats in a row come from the same recordings; the denominator includes every audited frozen criterion.

![Figure 7: Recording-level turn distributions by difficulty and arm.](docs/assets/paper/figure_7.png)

**Figure 7:** Recording-level turn distributions by difficulty and arm. Every point is retained. Boxes show medians and interquartile ranges; whiskers extend to observed values within 1.5 times the interquartile range. The maximum is 200 turns for DOM and 199 for screenshots on this panel.

**Recorded states and artifacts.** Except when rejected (which still count towards turns but do not lead to new actions or states), N actions correspond to N + 1 states. Although we refer to steps/step_001/ in raw data, processed data uses indexing starting from zero. An action.json file corresponds to the action leading out of a given state. Complete states retain structured DOM, detailed text, DOM-model JSON/text, PNG and capture metadata. DOM-only `agent_browser_actions.txt` contains the CLI's interactive references, not executable code authored by the actor.

**Observation sizes.** Mean DOM-model text sizes are 4.18 KiB for DOM-driven states and 4.69 KiB for screenshot-driven states; PNG means are 273.39 and 196.15 KiB, respectively. The 2,413 reference files available for DOM-conditioned agents (agent_browser_actions.txt ) contain references used interactively through the CLI and weigh on average 0.98 KiB; they do not contain any instruction written by agents to be programmatically executed. While this gives an idea of the weight of observations, this is far from an exhaustive accounting of the tokenization process since context also contains task instructions, schemas, memories, previous actions and their results, etc. Capturing states by itself does not involve any calls to actors’ LLMs.

**Shared limits and outcome separation.** The output cap includes thinking. Local input estimation can invoke `countTokens`; evidence is not silently truncated. Private stall advisories do not reject actions. Bounded recovery does not replay uncertain action delivery. Website blocks, actor failure and turn caps remain distinct from technical outcomes. Operational logs stay local; action histories, model receipts and evaluations accompany the dataset.

The common limits include 1,200 action-thought characters, 7,000 raw structured nodes and 200,000 requested text characters. Native minimum relevance is zero. Actor transport permits two further attempts for configured transient errors. The local input estimate allows 1,100 tokens per screenshot; this is an allowance, not measured provider usage.

**Dataset layout.** `recordings/runN/<arm>/<task>/`, `trajectories/runN/<arm>/<task>/` and `evaluations/runN/<arm>/<task>/` hold actor records, prepared paired inputs and judgments, respectively. `recordings/runN/ledger.jsonl` selects final attempts; technical-attempt histories remain under `recordings/runN/attempts/`. The catalog is `tasks.jsonl` and frozen criteria are in `rubrics/` on the dataset.
