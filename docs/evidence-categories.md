# Evidence categories

Evidence categories define the missing information counted by the evidence-loss
metric. They are report annotations of the source audit's decisive evidence and
citations. The same evidence types apply to both formats. Original audit flags,
completion grades, verifier scores, eligibility and criterion denominators remain intact. See the [evaluation protocol](evaluation-protocol.md#measurements).

## Scope and counting

Compare only the screenshots and DOM from the same recording. We define source loss as at most one per criterion per source. Different criteria may still fail in each source, resulting in dual source-loss flags. Absence of loss flags does not imply agreement because evidence may be missing from both sources. Source losses are distinct from verifier misses, in which the verifier ignores or misunderstands evidence present in its source.

Assign one primary counted category per affected criterion and representation. Several
criteria can depend on the same missing fact; these remain separate criterion
observations, not independent missing facts. A criterion can lose different
evidence in both formats and receive a different category on each side.

## Annotation provenance

The evidence categories were defined before the three runs. Individual findings are annotated using the same category definitions in both formats.

These categories describe the type of piece of information for which there was loss of evidence, not potential reasons (e.g., technical challenges) as to why there may have been loss of evidence.

Original automated flags remain available alongside counted flags; full criterion denominators apply to both. The 52 outside-scope assignments comprise six screenshot-side and 46 DOM-side findings concerning definitions, causal explanations and methodological qualifications.

## Categories

The following evidence types define the metric's scope. Categorize the required
missing item rather than its task name, website or capture mechanism. An item
must meet the category definition; a shared subject or page layout is insufficient.

| Category | Missing evidence |
| --- | --- |
| Exact text and values | A specific name, number, date, symbol or exact displayed wording within otherwise preserved context. |
| URLs | An exact URL, query parameter or its association with page content. |
| Control states | Whether a control is checked, selected, enabled, disabled or in another explicit state. A label alone does not establish state. |
| Table entries | A structured row, its fields or the row-level association needed to extract them. |
| Label–value links | The connection between a label or heading and its value, when disconnected text does not establish the association. |
| Capture omissions | A whole record, section, list boundary or substantial field description needed to establish coverage or completeness. |
| Rules and conditions | An operative requirement, exception, permission or restriction needed to decide what is allowed or required. |

Truncation, collapsed content, viewport clipping and text embedded in images are
capture mechanisms, not evidence categories. Classify the missing item: a clipped
date can be **Exact text and values**, a clipped table row **Table entries**, and
a missing record boundary **Capture omissions**. Use **Capture omissions** for
an absent record or section whose factual coverage is itself required.

## Annotating findings

Read each confirmed finding's `decisive_evidence`, citations and explanation.
Check the cited artifacts when the explanation is ambiguous or contradicts its
flag. Record that concern in the rationale; assigning a category does not resolve
a disputed audit decision or constitute human verification of the loss.

Each profile's `evidence_categories.tsv` sits alongside its `evidence_audit.json`
under `evaluations/<run>/<arm>/<task>/<profile>/`. Use one row per annotated
criterion/representation, with these columns:

| Field | Meaning |
| --- | --- |
| `run_name`, `actor_arm`, `judge_profile`, `recording_sha256`, `task` | Recording and evaluation identity. |
| `criterion_index` | Zero-based index in the frozen rubric. |
| `representation` | `screenshot` or `dom_model`. |
| `category`, `rationale` | A descriptive evidence type and why the missing item fits it. |
| `finding_sha256` | SHA-256 of sorted compact UTF-8 JSON containing `criterion` and the original adjudicated `finding`. |
| `source` | Path to the accepted audit. |

The [comparison command](runbook.md#compare-recorded-runs) exports counted
loss findings for the primary `matched_tasks` cohort to
`evidence_categories.tsv`. `available_evidence_categories.tsv` retains findings
from the available accepted audits in its coverage view; technical final
recordings remain outside the main comparison denominators. Without an annotation,
a finding stays `Unclassified`; its loss still counts. Assess those rows and
place each task's annotations beside its audit, then repeat comparison. Duplicate, stale or
mismatched annotations are rejected. A finding outside the counted types uses
`Outside scope` in its source annotation; category exports contain counted
findings. Audit JSON and recording files remain intact.

Comparison writes category counts per cohort, actor arm and representation to
`summary.json`; `report.md` presents the primary cohort. Each TSV retains the
finding's identity and rationale. Report labelled and `Unclassified` counts
together; a category count does not count independent facts. Keep primary and
Pro annotations in their respective profile folders.

## Human validation

A human-validated decision uses the same recording, criterion and source finding
identity as its annotation. Optional `human_source_loss` (`true` or `false`),
`human_validator` and `human_rationale` columns record the decision and its author.
A decision requires all three fields and takes precedence in reported loss
counts. Source audit JSON remains immutable. Unscoped source metrics include
these decisions; `automated_source_evidence_audit` retains the automated counts.
Criterion exports retain original flags, reported source flags and counted flags
separately. Category annotations and human decisions serve distinct purposes.
