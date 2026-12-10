# Recordings

`w8-domdiff-bench` records each browser-agent attempt for one task, arm and
trial. A recording contains the agent's observations and decisions, actions
executed in `w8-core`, the final answer and both evidence formats. The [datacard](datacard.md#observation-modes) defines
which observations reach each actor; passive artifacts remain recorder and judge
data.

The batch ledger accounts for every scheduled run, including runs that create no
recording directory. Use it with the recording manifest to follow execution
order, technical outcomes, grading and available cost information. Output
directories use numeric collision suffixes. `--resume` selects an existing ledger
or schedule preview and never chooses a different run implicitly. A preview is
not an execution ledger; rubric availability determines whether scheduling can
create the executable ledger. Comparison
output records its `browser_profile_policy`, including any explicit nonfresh
override; other browser build and environment checks still apply.

Except when rejected (which still count towards turns but do not lead to new actions or states), N actions correspond to N + 1 states. Although we refer to steps/step_001/ in raw data, processed data uses indexing starting from zero. An action.json file corresponds to the action leading out of a given state.

## Locate an attempt

```text
recordings/
  run1/
    catalog.jsonl
    ledger.jsonl
    dom/<task-id>/
    screenshot/<task-id>/
    attempts/<arm>/<task-id>/attempt_01/
  run2/
  ...
trajectories/run1/<arm>/<task-id>/
evaluations/run1/<arm>/<task-id>/
logs/run1/
```

Trial count is an explicitly chosen positive integer with no default. Scheduling
from `run1` creates adjacent trial folders `run1`, `run2` and so on. Each run
folder has its own catalog snapshot and ledger. Both arms' final attempts use
`recordings/<run-name>/<arm>/<task-id>/`. An earlier technical attempt stays under
`recordings/<run-name>/attempts/<arm>/<task-id>/attempt_01/`; it is not another
trial. Neither attempt is overwritten.

A standalone one-arm task uses the same final-attempt path and a local ledger
under `recordings/<run-name>/attempt_ledgers/<arm>/<task-id>.jsonl`. Diagnostic
logs are stored under `logs/<run-name>/` and are not uploaded. The recorded
`web_surfer.log` is action history and remains with each recording.

`ledger.jsonl` contains one JSON object per scheduled `(task, arm, trial)` run;
technical attempts remain in that row’s `attempts` list. `sequence`, `task_id`,
`arm`, `trial`, `trials`, `arm_order`, `run_name` and `recording` identify its
place in the schedule. Rows also freeze expanded task data, catalog hash,
`configuration`, rubric path/file hash and judge model. Both arms of a
task/trial are adjacent and finish their final attempts before their judges.

`technical_outcome` and `completed` track actor execution. `grade_outcome` and
`grade_completed` track grading. Rows may also contain launcher PID, start/end
timestamps, exit codes, log paths, judge timestamps and errors. An interruption
during judging preserves the completed actor outcome.

Resume retains completed final attempts. A row's `attempts` list retains each
attempt number, recording path and outcome; one technical failure permits a
fresh attempt. Resume reconciles an orphaned attempt and continues a pending
rerun before moving to unstarted work. A live owned recorder or grader blocks
resume. Runtime ownership markers are checked for staleness before they are
used. See the [runbook](runbook.md#resume-a-recording) for commands.

## Run-level artifacts

Normally finalized recordings contain the files below. Startup failures may have
no directory, and hard interruptions may leave a subset. Those attempts remain
in the ledger.

| Artifact | Contents | Availability and interpretation |
|---|---|---|
| `task.json` | `task_id`, `source_task_id`, `run_name`, `task_name`, expanded `instruction`, `start_url`, `observation_mode`, configured `model`. | Written when the recorder initializes. Constraints and stopping conditions are included in instruction text. |
| `manifest.json` | Task identity, schema/timestamps, `status`, `controls`, `states`, `steps`, turn/model metadata, provenance and `trajectory_export`. | Indexes the recording; finalization embeds the same `final` object as `final.json`. |
| `final.json` | Actor `status`, technical `run_status`, final answer, action/turn counts, termination metadata or error when applicable. | Actor output and recorder outcome, separately from independent grading. Its `completion_grade` field remains an ungraded placeholder. |
| `decisions.jsonl` | One row per received actor response: turn/state, decision, acceptance/rejection/error, prior memory, usage, response metadata, latency and `model_input`. | Includes invalid proposals and termination. Transport failures have separate receipts and do not add a model turn. |
| `turns/turn_NNNNNN/request.json` | Serialized text, instructions, schema and API settings, including global `MEDIA_RESOLUTION_HIGH`; images use a relative saved-artifact path/hash. | The API request encodes those image bytes as base64; the file avoids storing duplicate base64 per turn. |
| `turns/turn_NNNNNN/response.json` | Raw provider response, returned model, output items and usage. | Present when a response was received; no response is fabricated for a transport failure. |
| `turns/turn_NNNNNN/metadata.json` | Input preflight, pending transport identity, completed transport attempts and failure metadata. | Local estimates at or below 50% skip counting; confirmed or estimated overflow above 95% prevents generation. Failed transports retain duration, finish/parser metadata, sanitized failed responses and unknown usage unless reported. They do not add model turns. |
| `trajectory.jsonl` | Normalized action transitions, execution status/error, before/after observations, paired artifacts and capture metadata. | Exported during finalization; missing after-states make the export incomplete. |
| `web_surfer.log` | JSONL WebSurfer-style action events, model turns, arguments and delivery status. | Derived action log, not additional actor input or model calls. |
| `evaluations/<run-name>/<arm>/<task-id>/completion.json` | Primary `paired` grade, recording/rubric/prompt hashes, model IDs, criteria/verdict and judge usage. | Shared across native profiles, outside the actor recording. Missing, uncertain and ungraded are distinct from confirmed failure. |
| `evaluations/<run-name>/<arm>/<task-id>/completion_actor_native.json` | Optional secondary grade using `actor_native` evidence. | Separate from the primary grade and native profile folders. Both grades contribute to separate judge cost accounting. |
| `steps/step_NNN/` | One committed captured state. | `step_001` is the initial state; subsequent states follow executable action attempts. |

Diagnostic files live under `logs/<run-name>/<arm>/<task-id>/` and stay local:

| Artifact | Contents | Availability and interpretation |
|---|---|---|
| `cdp_calls.jsonl`, `agent_browser_calls.jsonl` | Per-call timing, status and method metadata. | CDP parameters and CLI arguments are excluded. |
| `browser_events.jsonl`, `target_identity.jsonl`, `target_registry.json`, `observation_recovery.jsonl` | Crash/detach/dialog events, exact target/opener identities and liveness/reattachment outcomes. | Private identity metadata is not actor evidence; dialog text is excluded. |
| `failure_health.json`, `interruption.json` | Available container health, bounded log tail and interruption status. | Missing diagnostics remain unavailable; credentials are redacted. |
| `capture_failures.jsonl` | Attempt, directory, timestamp, active error and partial capture metadata. | Failed after-action capture directories are retained under the next free `step_NNN_capture_attempt_XX` name before an existing transport retry; the diagnostic receipt remains local. |

`manifest.controls` records requested model/endpoint, turn and output budgets,
viewport, settle interval, memory limit, reasoning, temperature setting, locale,
action vocabulary, actor protocol, schema and prompt hashes.
`returned_actor_models` records provider model IDs. `dom_capture_parameters` and
`renderer_versions` describe saved DOM scope and rendering in both arms. The
prompt hash is modality-specific; shared controls must match for comparison.

`browser_profile_provenance` contains container ID/creation time, freshness and
prior-task count. Its `browser_build` object records immutable image ID, reference,
repository digests and available overlay/Chromium/protocol source labels.
`browser_environment` records selected locale, screen and Chromium runtime
settings. Absent source labels remain unknown. Controlled comparisons require
verified fresh profiles and matching browser builds/runtime environments.

## State artifacts

A successfully paired state contains the five evidence files below, plus its
capture metadata. The DOM arm also saves executable reference text.

| File | Meaning |
|---|---|
| `dom.json` | ChromiumRL structured snapshot under `result.snapshot`. |
| `dom_full.txt` | Detailed rendering of the viewport-scoped snapshot, with a default 1,200-character display cap per text field in addition to snapshot limits. “Full” refers to that captured snapshot, not whole-page HTML or all offscreen content. |
| `dom_model.json` | Model-oriented projection under `result.modelDOM`, including the explicit marker for an empty export. |
| `dom_model.txt` | Text rendering of the model-oriented representation. Actor formatting masks ChromiumRL numeric IDs and filters its inactive targeting/scroll instructions; the saved text remains intact. |
| `screenshot.png` | Viewport PNG at device pixel ratio 1. The screenshot actor receives these exact bytes with global `MEDIA_RESOLUTION_HIGH`. |
| `capture.json` | Interval, phase timing, target identity and completeness metadata, also stored under the manifest state's `capture` field. |
| `agent_browser_actions.txt` | DOM arm only: viewport-filtered interactive snapshot supplying executable `e` references. It is recorded agent-browser output, not code written by the actor. |
| `action.json` | Action attempted **from this state**, model turn, delivery status/error, timing and subsequent progress/state link; DOM target metadata where applicable. Screenshot actions keep raw model coordinates and executed CSS coordinates. |

ChromiumRL IDs and agent-browser references are separate namespaces. Screenshot
states contain no reference snapshot; targeting comes from the saved image, while
both arms' generated actions are stored in decision/action files.

Each committed manifest state has `state`, `directory`, `observation`,
`observation_sha256`, `artifacts` and `capture`. `observation` selects actor input;
`artifacts` maps saved filenames to relative paths and SHA-256 hashes. DOM states
also contain `agent_browser_action_snapshot`. A passive artifact's presence and
hash do not make it actor input.

## Capture intervals

`capture` records `target_id`, `session_id`, `capture_order`, interval
`started_at`/`ended_at`/`duration_seconds`, and a `captures` list. Each phase has
`kind`, start/end time, duration and status, plus an error when it failed.
The order is `structured_dom`, `screenshot`, DOM-arm `executable_refs`, then
`dom_model_artifacts` and the stored text projections.

`policy_version` is `paired-capture/v2`. The private `readiness` record contains
`target_id`, `frame_id`, `loader_id`, `timeout_seconds`, `wait_seconds`,
`ready_state`, `mime_type`, `animation_frames`, `navigation_changes` and a
status of `ready`, `timeout`, `same_document` or `unavailable`. A different
target/frame/loader waits for DOMContentLoaded or interactive/complete and then
two animation frames, within the existing CDP navigation timeout (90 seconds).
The settle interval is unchanged. Timeout permits capture as-is; same-document
updates skip the asynchronous wait. The interval duration includes readiness
waiting; individual phase durations start afterward. `navigation_changes`
identifies document-identity changes encountered during readiness.
Evidence-acquisition navigation has separate flags.

`document_mime_type` and `document_ready_state` describe the document before raw
acquisition. `dom_export` records `status` (`empty` or `content`), the empty marker
when applicable, and unmodified snapshot `stats`. An empty export still produces
`dom.json`, `dom_full.txt`, `dom_model.json` and `dom_model.txt`; the model text
contains `[No exportable DOM content]`. A saved screenshot plus that valid empty
export is paired-complete. Missing capture files remain incomplete. These rules
apply equally to active and passive evidence in both arms. MIME/readiness metadata
never enters actor requests.

The interval also records `url_before`, `url_after`, loader IDs,
`navigation_events` and `navigation_during_capture`. `metadata_errors`,
`setup_errors` and `url_metadata_complete` disclose metadata gaps. Available
`content_changed_during_capture` and `paint_changed_during_capture` record
observed activity without automatic recapture. Global flags are true on observed
activity and otherwise unknown. `content_change_monitor` identifies observed
main/known-frame contexts and discovered open shadow roots. Closed roots and
unreported remote frames are not covered; partial coverage does not prove
stability.
`document_language`, when available, is private capture metadata and is not
supplied to either actor.

Raw structured DOM, screenshot and DOM-arm references are captured before
stored DOM projections and bulk artifact writes. Per-call operational trace
writes remain durable during raw capture for crash receipts. Captures are sequential. Navigation flags identify observed navigation or URL
changes; they do not detect every DOM mutation or animation. Timing and flags
therefore matter when interpreting the two evidence formats for a state. Capturing states by itself does not involve any calls to actors’ LLMs.

A passive capture error sets `paired_complete: false`, removes the failed
phase's partial files and records its error. When the active observation is
usable, the actor continues without that error entering memory, prompt, progress
or rejection feedback. Valid empty exports do not enter this failure path. Such
a state can lack passive artifacts. An active observation error can end the run
or trigger a bounded read-only transport retry. We did not attempt to resend actions when we were unsure whether they had been carried out or not, within the limits discussed above.

## Follow actions and model calls

`steps/step_001/action.json` leads to the next captured state, normally
`steps/step_002/`. A terminal state normally has no outgoing `action.json`.
Normally N action attempts produce N+1 states. An action remains recorded if its
after-state capture fails; `trajectory_export.status` and `errors` disclose the
missing transition.

`action_succeeded` confirms browser input delivery. Page progress and task
completion are assessed separately. Actor-facing history includes standardized
execution outcomes and observation-change diagnostics, with no private target
descriptions, private stall advisories or raw backend advice. Model turns can
exceed action counts because received rejected proposals, parsing failures and
termination consume model turns without executing browser actions. Failed
transport attempts do not consume a turn.

Each decision records `response_status`, `incomplete_details`, `output_limit_hit`,
`returned_model`, `reasoning` and `usage`. Inspect response status and incomplete
reason before interpreting a limit hit as truncation. Cached-input and reasoning
counts are subsets of input/output totals.

Actor request receipts contain the Gemini `systemInstruction`, `contents` and
`generationConfig`. Image parts reference the saved PNG by path and SHA-256;
the transport sends that file's bytes as inline image data. Response receipts
retain native provider metadata alongside normalized input/output usage.
Normalized output includes reasoning tokens once, with reasoning also recorded
as a subset for reporting.

Start an inspection with the ledger row and log, then read `task.json`,
`manifest.json` and `final.json`. Follow state/action/turn references to inspect
the sequence, and read `completion.json` separately for the judge's assessment.
`task.json` and `manifest.json` record `catalog_sha256` for the exact source
catalog bytes. Manual tasks without a catalog record `null`; comparison checks
the hash against the schedule and across arms and trials.
Date-sensitive catalog tasks also record `valid_until`, `expiry_checked_at` and
`expiry_override`; these scheduling controls are not actor instructions.

Call timing files record CDP and agent-browser method, status, duration and
error metadata. Browser events include target/renderer crashes, detach and
dialog notifications. Failure receipts include available container memory,
shared-memory use, process count and a bounded log tail; unavailable diagnostics
are recorded as unavailable. Interruption receipts preserve partial attempt
status. Credential values are sanitized from diagnostic output.

Read-only observation timeouts/internal errors permit a 3-second liveness probe
and one reattachment/retry for a live target. Crash events stop further calls to
the failed page. An action with uncertain delivery ends the attempt; no action is
replayed. The schedule retains one fresh technical rerun and uses its final
attempt as the actor recording. Final technical outcomes stay outside turn,
token and evidence-loss comparisons, while all attempt costs remain accounted for.
Known target destruction or transport closure prevents another actor request
and prevents terminal acceptance. A response received before the failure check
remains in turn and usage accounting, while the attempt ends as technical failure.

## Integrity and export

`inspect_recording()` validates hashes, paths, actor request reconstruction,
image identity and action/turn relationships. The recording fingerprint excludes
the two completion files, allowing grading without changing actor evidence
identity. Changing hashed evidence afterward invalidates its saved grade.

A missing `final.json` makes an attempt incomplete rather than absent from the
schedule. Comparison retains parseable decision usage as lower bounds and labels
`recording_available`, `partial_recording`, `cost_coverage` and `turns_complete`.
Exact all-attempt means/medians are null where coverage is incomplete; see the
[evaluation protocol](evaluation-protocol.md#denominators-and-coverage) for details.

`prepare_recording()` stages flat verifier inputs under
`trajectories/<run-name>/<arm>/<task-id>/data-ss/` and matching `data-dom/`.
`input_receipt.json` binds both projections to source files,
observed URLs, validity date and per-state eligibility. Original state IDs and
full execution chronology survive gaps. Shared history carries no DOM target
descriptions or actor notes. Exports of pairs ready for comparison are not included in the invariant part of the record.
Validation establishes file consistency, while answer correctness is assessed by
the independent completion grade.

Each bound export folder contains `input_receipt.json` and the following flat
task projections:

| Projection | Files |
| --- | --- |
| `data-ss/` | `task_data.json`, `final_answer.json`, `web_surfer.log`, `screenshot<state-id>.png` |
| `data-dom/` | `task_data.json`, `final_answer.json`, `web_surfer.log`, `dom_model<state-id>.txt` |

Full evaluation writes `evaluation.json`, rubric bindings, both verifier
result/metrics folders, `audit_inventory.json` and `evidence_audit.json` under
`evaluations/<run-name>/<arm>/<task-id>/<profile>/`. Common `completion.json`
lives one level above the profile folders; judge diagnostics stay under
`logs/<run-name>/`. Completed result hashes are checked before reuse. Primary completion, auxiliary signals, fallback quality,
audit coverage and every cost stream remain distinct.
Optional `evidence_categories.tsv` annotations sit beside the accepted audit.
They bind each label and rationale to its original finding hash without altering
audit JSON; comparison exports counted findings, including `Unclassified` entries
with annotation coverage reported.
See the [category guide](evidence-categories.md#annotating-findings).
Each stage also records its normalized effective settings and returned-model
diagnostics. Ungraded stages retain failure reasons and attempt usage for resume;
native score fields remain null after scoring exhaustion. DOM citation diagnostics
live in `citation_checks` and `dom_model_evidence_audit.citation_checks` in the
native result. The controller copies them directly into the evaluation stage;
normalization and audit inputs do not consume them. Audit receipts use
`automated-evidence-audit/v9` and
`paired-capture-eligible-state-adjudication/v8`; an ungraded audit supplies no loss
rate. See the [effective settings contract](evaluation-protocol.md#effective-settings-contract)
for the settings compared across resumes, arms and trials.

## Judge profiles and call receipts

Evaluation outputs use the same run, driving arm and task as the recording.
Recording hashes remain in the receipts rather than directory names.

| Output | Location |
| --- | --- |
| Shared primary completion | `evaluations/<run-name>/<arm>/<task-id>/completion.json` |
| Optional actor-native completion | `evaluations/<run-name>/<arm>/<task-id>/completion_actor_native.json` |
| Primary native evaluation | `evaluations/<run-name>/<arm>/<task-id>/primary/` |
| Pro native evaluation | `evaluations/<run-name>/<arm>/<task-id>/pro/` |
| Earlier completion attempts | `evaluations/<run-name>/<arm>/<task-id>/_attempts/` |
| Earlier profile-stage attempts | Each profile's `_attempts/` folder. |
| Profile comparison | `evaluations/<run-name>/profile_comparison.json`, with a numeric collision suffix when needed |
| Prepared paired evidence | `trajectories/<run-name>/<arm>/<task-id>/` |
| Recording and judge diagnostics | Local `logs/<run-name>/` |

Each profile evaluation root also contains `audit_inventory.json`. Its content
hash, source/native/rubric fingerprints, accepted inventory response and usage
bind it to the recorded evidence. The audit stage references this file through
`inventory.result` and `inventory.result_sha256`. `awaiting_adjudication` is a
completed inventory with no directional-loss values. Final adjudication validates
and reuses the checkpoint; inventory calls stay in accounting once.

Judge usage includes provider totals, `unattributed_tokens` and
`token_components_reconcile`. Reporting records aggregate discrepancies against
per-call receipts in `usage_accounting`; unreconciled costs remain partial.

Per-run summaries retain `arm_token_usage` for actor plus matching verifier,
with actor-plus-both-verifiers totals in comparison summaries and actor-only
`token_usage` and `tokens_per_turn` alongside them. Comparison cohort membership does
not alter these receipts. `comparison_cohorts` selects the nontechnical records
used for published turn, token and evidence-loss comparisons, following the
[token accounting contract](evaluation-protocol.md#token-accounting).

| `arm_token_usage` field | Meaning |
| --- | --- |
| `policy` | `actor-plus-matching-verifier/v1`. |
| `matching_verifier` | `dom_model` for the DOM arm; `screenshot_verifier` for the screenshot arm. |
| `actor_usage`, `matching_verifier_usage` | Separate component totals underlying this view; coverage governs the exact combined values. |
| `usage` | Exact actor-plus-matching-verifier usage components, or null where required coverage is incomplete. |
| `known_usage_lower_bound`, `coverage` | Accounted usage and its completeness, without treating missing usage as zero. |
| `matching_verifier_status` | Status of the included verifier. |
| `included_streams`, `excluded_judge_streams` | Which streams enter this view and which remain evaluation overhead. |

The opposite-format verifier still runs and retains its receipts. Completion,
both verifiers, inventory, adjudication and rubric preparation remain visible in
their own usage/cost streams for full-experiment accounting. Completion and
pass@k remain diagnostics rather than comparison rankings. The
[denominator policy](evaluation-protocol.md#denominators-and-coverage) defines
the three comparison cohorts.

The two profiles preserve the same source hashes and validity date. Model
assignments belong in the [datacard](datacard.md#judge-delivery); invocation and
resume commands belong in the [runbook](runbook.md#controls-and-outputs).

Model call receipts identify task, driving arm, trial, recording hash, rubric
source hash, profile, stage and attempt. They retain configured and returned
models, request settings, provider usage, validation status and transport.
Functional call and interruption timestamps stay inside records. Direct requests
record `transport: normal`. The [evaluation protocol](evaluation-protocol.md#judge-delivery-and-profiles)
defines stage reuse and accounting.
