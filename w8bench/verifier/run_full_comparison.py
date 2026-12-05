#!/usr/bin/env python3
"""Aggregate actor efficiency, completion and within-run evaluation receipts."""
from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter
import json
import re
from pathlib import Path

from w8bench.task_recorder.prepare_verifier_data import inspect_recording
from w8bench.task_recorder.recorder_support import write_json
from .compare_results import compare
from .paired_metrics import aggregate, validate_settings_contracts, validate_recorded_settings
from .run_metrics import summarize, _price_stream
from w8bench.usage import valid_token_component
from w8bench.settings import normalized_settings, require_same_settings
from w8bench.run_paths import run_directory


def _read_ledger(path):
    paths = [path] if isinstance(path, (str, Path)) else path
    ledger = []
    for item in paths:
        ledger_path = Path(item).resolve()
        rows = [json.loads(line) for line in ledger_path.read_text().splitlines() if line.strip()]
        if ledger_path.parent.parent.name == "recordings":
            workspace = ledger_path.parents[2]
            for row in rows:
                recorded = Path(row["recording"])
                relative = Path("recordings", row["run_name"], row["arm"], row["task_id"])
                if (".." in recorded.parts or recorded.parts[-4:] != relative.parts
                        or row["run_name"] != ledger_path.parent.name):
                    raise ValueError("recording path differs from its ledger identity")
                original_workspace = recorded.parents[3]
                locations = [(row, "recording", relative), (row, "scheduled_recording", relative),
                    (row, "evaluation_path", Path("evaluations", row["run_name"], row["arm"], row["task_id"], "primary", "evaluation.json"))]
                if row.get("rubric"):
                    rubric = Path(row["rubric"])
                    if ".." in rubric.parts or not rubric.is_relative_to(original_workspace):
                        raise ValueError("rubric path escapes its recorded workspace")
                    locations.append((row, "rubric", rubric.relative_to(original_workspace)))
                for attempt in row.get("attempts", []):
                    attempt_relative = relative if Path(attempt["recording"]) == original_workspace / relative else Path(
                        "recordings", row["run_name"], "attempts", row["arm"], row["task_id"], f"attempt_{attempt['attempt_number']:02d}")
                    locations.append((attempt, "recording", attempt_relative))
                for owner, key, location in locations:
                    if not owner.get(key):
                        continue
                    stored = Path(owner[key])
                    if ".." in stored.parts or stored != original_workspace / location:
                        raise ValueError(f"{key} path differs from its ledger identity")
                    local = workspace / location
                    if key == "rubric" and location == Path("data", "rubrics", f"{row['task_id']}.json") and not local.is_file():
                        local = workspace / "rubrics" / f"{row['task_id']}.json"
                    if not local.resolve().is_relative_to(workspace):
                        raise ValueError(f"{key} path escapes the ledger workspace")
                    owner[key] = str(local)
        ledger.extend(rows)
    if not ledger:
        raise ValueError("empty attempt ledger")
    identities = [(row["task_id"], row["trial"], row["arm"]) for row in ledger]
    if len(set(identities)) != len(identities):
        raise ValueError("duplicate ledger task/arm/trial")
    trial_counts = {row["trials"] for row in ledger}
    if any(type(count) is not int or count <= 0 for count in trial_counts):
        raise ValueError("invalid configured trial count")
    selected_trials = {row["trial"] for row in ledger}
    if any(type(trial) is not int or trial <= 0 for trial in selected_trials):
        raise ValueError("invalid trial number")
    n = len(selected_trials)
    paths = [str(Path(row["recording"]).resolve()) for row in ledger]
    if len(set(paths)) != len(paths):
        raise ValueError("a recording path is reused across scheduled attempts")
    attempt_paths = []
    for row in ledger:
        attempts = row.get("attempts", [])
        if len(attempts) > 2 or [item.get("attempt_number") for item in attempts] != list(range(1, len(attempts) + 1)):
            raise ValueError("technical attempt ledger must contain at most two ordered attempts")
        if attempts and str(Path(attempts[-1]["recording"]).resolve()) != str(Path(row["recording"]).resolve()):
            raise ValueError("scheduled recording is not the final technical attempt")
        attempt_paths.extend(str(Path(item["recording"]).resolve()) for item in attempts)
    if len(attempt_paths) != len(set(attempt_paths)):
        raise ValueError("a technical attempt recording is reused across scheduled rows")
    task_ids = {row["task_id"] for row in ledger}
    if set(identities) != {(task, trial, arm) for task in task_ids for trial in selected_trials for arm in ("dom","screenshot")}:
        raise ValueError("ledger omits a scheduled task/arm/trial")
    validate_settings_contracts(((row["task_id"], row.get("effective_settings")) for row in ledger), label="scheduled")
    return ledger, n, task_ids


def _validate_scheduled_recording(row, mode, task, manifest):
    if (task["source_task_id"] != row["task_id"] or task["observation_mode"] != mode
            or task["instruction"] != row["task"]["instruction"] or task["start_url"] != row["task"]["start_url"]
            or task["run_name"] != row["run_name"] or manifest["run_name"] != row["run_name"]
            or any(task.get(key) != row["task"].get(key) for key in ("category", "difficulty"))):
        raise ValueError("recording differs from its scheduled task, arm or run name")
    if (task.get("catalog_sha256") != manifest.get("catalog_sha256")
            or task.get("catalog_sha256") != row.get("catalog_sha256")
            or task.get("catalog_sha256") != row["task"].get("catalog_sha256")):
        raise ValueError("recording selected catalog hash differs from its schedule")
    if manifest["status"] != row["technical_outcome"]:
        raise ValueError("ledger technical outcome disagrees with recording")


def _scheduled_summary(row, recording, manifest):
    configuration = row["configuration"]
    compared = ("model", "max_turns", "max_output_tokens", "viewport", "reasoning_effort", "base_url",
                "browser_lang", "browser_accept_language")
    require_same_settings({key: configuration[key] for key in compared if key in configuration},
        {key: manifest["controls"].get(key) for key in compared if key in configuration}, label="recording controls against schedule")
    expected = row.get("effective_settings")
    if expected is not None:
        require_same_settings(expected.get("actor"), manifest.get("effective_settings"), label="scheduled actor")
    recording["scheduled_effective_settings"] = expected
    summary = summarize(recording)
    if expected is not None and summary.get("evaluation") is not None:
        require_same_settings(expected, summary.get("evaluation_effective_settings"), label="scheduled evaluation")
    if row.get("evaluation_path") and summary.get("evaluation_path") and Path(row["evaluation_path"]).resolve() != Path(summary["evaluation_path"]).resolve():
        raise ValueError("evaluation receipt path differs from its scheduled attempt")
    if row.get("evaluation_outcome") in {"complete", "incomplete", "awaiting_adjudication"} and (
            summary.get("evaluation") is None or row["evaluation_outcome"] != summary["evaluation"].get("status")):
        raise ValueError("evaluation outcome differs from its scheduled receipt")
    return summary


def _scheduled_grade(row, summary):
    grade = summary["completion"]
    grade_available = summary.get("completion_grade_available") is True or grade.get("method") != "ungraded"
    if (grade_available or summary.get("evaluation")) and row.get("rubric"):
        frozen = json.loads(Path(row["rubric"]).read_text())
        rubric_hash = hashlib.sha256(json.dumps(frozen.get("precomputed_rubric", frozen),sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        rubric_hashes = {rubric_hash}
        if "criteria" in frozen and "precomputed_rubric" not in frozen:
            canonical = {"items": [{"criterion": item["id"], "description": item["description"],
                "max_points": 1, "earned_points": None, "justification": None} for item in frozen["criteria"]]}
            rubric_hashes.add(hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest())
        if (hashlib.sha256(Path(row["rubric"]).read_bytes()).hexdigest() != row["rubric_sha256"]
                or summary.get("evaluation") is not None and summary["evaluation"].get("rubric_sha256") not in rubric_hashes
                or grade_available and (grade.get("rubric_sha256") not in rubric_hashes
                    or grade.get("judge_model") != row["judge_model"] or grade.get("evidence_policy") != "paired")):
            raise ValueError("grade differs from scheduled rubric, judge or primary evidence policy")
    return grade


def _browser_identity(manifest, *, allow_nonfresh=False):
    profile = manifest.get("browser_profile_provenance") or {}
    fresh = (profile.get("profile_fresh_at_run_start") is True
        and profile.get("freshly_recreated_by_launcher") is True
        and profile.get("launch_mode") == "fresh"
        and type(profile.get("tasks_previously_run_in_container")) is int
            and profile["tasks_previously_run_in_container"] == 0
        and (profile.get("browser_environment") or {}).get("CHROMIUM_RESET_PROFILE") == "1")
    build = (profile.get("browser_build") or {}).get("image_id")
    environment = profile.get("browser_environment")
    if not build or not isinstance(environment,dict) or not environment:
        raise ValueError("browser build or runtime environment is unverified")
    if not fresh and not allow_nonfresh:
        raise ValueError("browser profile freshness is unverified; explicitly allow nonfresh runs to compare them")
    return build, environment


def _recorded_attempts(ledger, *, allow_nonfresh=False):
    indexed = [{}, {}]
    records = {}
    protocols, builds, models, grading_policies, configurations = {}, set(), set(), set(), set()
    environments, capture_policies = set(), set()
    summaries = []
    for row in ledger:
        configurations.add(json.dumps(normalized_settings({key: value for key, value in row["configuration"].items()
            if key not in {"prompt_sha256", "action_schema_sha256"}}), sort_keys=True))
        source = Path(row["recording"])
        key = (row["run_name"], row["task_id"])
        if row["technical_outcome"] in {"not_started", "running"}:
            continue
        if not (source / "final.json").is_file():
            continue
        if row["technical_outcome"] == "technical_failure" and not (source / "manifest.json").is_file():
            continue
        recording = inspect_recording(source)
        mode, task, manifest = row["arm"], recording["task"], recording["manifest"]
        _validate_scheduled_recording(row, mode, task, manifest)
        indexed[0 if mode == "dom" else 1][key] = recording
        records[(row["task_id"],row["trial"],mode)] = recording
        summary = _scheduled_summary(row, recording, manifest)
        summaries.append((row["task_id"], summary))
        models.update(summary["returned_actor_models"])
        grade = _scheduled_grade(row, summary)
        if grade.get("evidence_policy") is not None:
            grading_policies.add(grade["evidence_policy"])
        build, environment = _browser_identity(manifest, allow_nonfresh=allow_nonfresh)
        builds.add(build)
        environments.add(json.dumps(normalized_settings(environment),sort_keys=True))
        capture_policies.add(json.dumps(normalized_settings({key: manifest.get(key) for key in
            ("dom_capture_parameters","renderer_versions")}),sort_keys=True))
        protocol = json.dumps(normalized_settings({"controls": manifest["controls"],
            "dom_capture": manifest.get("dom_capture_parameters"), "renderers": manifest.get("renderer_versions"),
            "action_driver": manifest.get("action_driver"), "action_driver_version": manifest.get("action_driver_version")}), sort_keys=True)
        if mode in protocols and protocols[mode] != protocol:
            raise ValueError(f"{mode} observation/action policy differs across trials")
        protocols[mode] = protocol
    if (len(configurations)>1 or len(builds)>1 or len(models)>1 or len(grading_policies)>1
            or len(environments)>1 or len(capture_policies)>1):
        raise ValueError("scheduled controls, browser builds/environments, capture policies, actor models or judge policies differ")
    validate_recorded_settings(summaries)
    return indexed, records


def _partial_summary(row, arm, task_id):
    source = Path(row["recording"])
    decisions = []
    undecodable_decisions = False
    partial = source / "decisions.jsonl"
    if partial.is_file():
        for line in partial.read_text().splitlines():
            try:
                decision = json.loads(line)
            except json.JSONDecodeError:
                undecodable_decisions = undecodable_decisions or bool(line.strip())
                continue
            if isinstance(decision, dict):
                decisions.append(decision)
            else:
                undecodable_decisions = True
    task = {**row["task"], "source_task_id": task_id, "observation_mode": arm,
        "run_name": row["run_name"]}
    partial_manifest = {"steps": [], "states": [], "controls": row["configuration"]}
    if (source / "manifest.json").is_file():
        partial_manifest = json.loads((source / "manifest.json").read_text())
    turn_evidence = any(any((source / "turns").glob(f"turn_*/{name}.json"))
                        for name in ("request", "response", "metadata"))
    reported_turns = partial_manifest.get("model_turns")
    counter_clear = ("model_turns" not in partial_manifest or
                     valid_token_component(reported_turns) and reported_turns == 0)
    no_calls = ((row["technical_outcome"] in {"not_started", "startup_failure"} or row.get("actor_calls_attempted") is False)
        and not decisions and not undecodable_decisions and not turn_evidence
        and counter_clear and not partial_manifest.get("steps"))
    summary = summarize({"source": str(source), "task": task,
        "manifest": partial_manifest, "decisions": decisions, "recording_sha256": None,
        "actor_calls_known_zero": no_calls,
        "scheduled_effective_settings": row.get("effective_settings"),
        "partial_recording": True, "final": {"run_status": row["technical_outcome"]}})
    summary.update(recording_available=False, partial_recording=source.exists(),
        turns_complete=no_calls, cost_coverage="complete" if no_calls else "partial")
    response_turn_policy = partial_manifest.get("turn_policy") == "actor-response-turn/v2"
    if response_turn_policy:
        response_turns = {path.parent.name for path in (source / "turns").glob("*/response.json")}
        pending_transport = False
        for path in (source / "turns").glob("*/metadata.json"):
            try:
                metadata = json.loads(path.read_text())
            except json.JSONDecodeError:
                undecodable_decisions = True
                continue
            if any(receipt.get("response_received") is True for receipt in metadata.get("transport_attempts", [])):
                response_turns.add(path.parent.name)
            pending_transport |= metadata.get("pending_transport", {}).get("status") == "started"
        summary["turns_complete"] = (not decisions and not undecodable_decisions and valid_token_component(reported_turns)
            and reported_turns == 0 and not response_turns and not pending_transport)
    if not no_calls and not decisions and not response_turn_policy:
        summary["turns_missing_usage"] = 1
    if no_calls:
        summary["token_usage"].update(input_tokens=0, output_tokens=0, total_tokens=0)
    return summary


def _pair_attempt(rows, available, task_id, trial, *, allow_nonfresh=False):
    reports, unmatched = [], []
    if all(available.values()):
        receipt, markdown = compare(available["dom"], available["screenshot"], allow_nonfresh=allow_nonfresh)
        reports.append(f"Trial: {trial}\n\n{markdown}")
    else:
        receipt = {"task_id": task_id, "shared_controls": {}, "both_successful": False,
            "successful_pair_turn_delta": None}
        for arm in ("dom", "screenshot"):
            if available[arm]:
                receipt[arm] = summarize(available[arm])
            else:
                unmatched.append({"task_id": task_id, "trial": trial, "arm": arm,
                    "technical_outcome": rows[arm]["technical_outcome"]})
                receipt[arm] = _partial_summary(rows[arm], arm, task_id)
    if "browser_profile_policy" not in receipt:
        nonfresh = []
        for arm, recording in available.items():
            if recording is None:
                continue
            profile = recording["manifest"].get("browser_profile_provenance") or {}
            if not (profile.get("profile_fresh_at_run_start") is True
                    and profile.get("freshly_recreated_by_launcher") is True
                    and profile.get("launch_mode") == "fresh"
                    and type(profile.get("tasks_previously_run_in_container")) is int
            and profile["tasks_previously_run_in_container"] == 0
                    and (profile.get("browser_environment") or {}).get("CHROMIUM_RESET_PROFILE") == "1"):
                nonfresh.append(arm)
        receipt["browser_profile_policy"] = {"allow_nonfresh": allow_nonfresh,
            "nonfresh_arms": nonfresh, "override_used": bool(nonfresh)}
    for arm in ("dom", "screenshot"):
        scheduled, summary = rows[arm], receipt[arm]
        summary["attempt_number"] = scheduled.get("attempt_number", 1)
        summary["attempts"] = scheduled.get("attempts", [])
        summary["technical_failure"] = scheduled["technical_outcome"] == "technical_failure"
        summary["technical_failure_class"] = scheduled.get("technical_failure_class")
        if summary["technical_failure"]:
            summary["technical_completion_diagnostic"] = summary["completion"]
            summary["completion"] = {"method": "ungraded", "verdict": "ungraded", "reason": "technical_failure"}
            summary["completion_grade_available"] = False
        prior = []
        for attempt in scheduled.get("attempts", []):
            if attempt.get("technical_outcome") != "technical_failure" or Path(attempt["recording"]).resolve() == Path(scheduled["recording"]).resolve():
                continue
            attempt_path = Path(attempt["recording"])
            previous = {**scheduled, **attempt}
            if all((attempt_path / name).is_file() for name in ("final.json", "manifest.json", "task.json")):
                recording = inspect_recording(attempt_path)
                _validate_scheduled_recording(previous, arm, recording["task"], recording["manifest"])
                item = summarize(recording)
            else:
                item = _partial_summary(previous, arm, task_id)
            prior.append({"attempt_number": attempt["attempt_number"], "recording": str(attempt_path),
                "technical_failure_class": attempt.get("technical_failure_class"),
                "recording_sha256": item.get("recording_sha256"), "actor_model_turns": item["model_turns"],
                "actor_cost": item["cost_streams"]["actor"]})
        summary["technical_attempts"] = prior
        members = [item["actor_cost"] for item in prior]
        keys = ("input_tokens", "output_tokens", "total_tokens", "cached_input_tokens", "reasoning_tokens", "cache_write_input_tokens")
        stream = {"model": scheduled["configuration"].get("model"),
            "calls": sum(item["calls"] for item in members) if all(type(item.get("calls")) is int for item in members) else None,
            "call_records": [call for item in members for call in item.get("call_records", [])],
            "unknown_attempts": sum(item.get("unknown_attempts", 0) for item in members),
            "usage": {key: sum(values) if (values := [(item.get("usage") or {})[key] for item in members
                if valid_token_component((item.get("usage") or {}).get(key))]) else 0 if not members else None for key in keys},
            "usage_coverage": "complete" if all(item.get("usage_coverage") == "complete" for item in members) else "partial",
            "attempt_count": len(prior), "scope": "Prior technical attempts; excluded from final actor turns and tokens."}
        _price_stream(stream)
        summary["cost_streams"]["technical_attempts:actor"] = stream
    if any(receipt[arm]["technical_failure"] for arm in ("dom", "screenshot")):
        receipt.update(both_successful=False, successful_pair_turn_delta=None)
    receipt["category"] = rows["dom"]["task"].get("category")
    receipt["difficulty"] = rows["dom"]["task"].get("difficulty")
    receipt["catalog_sha256"] = rows["dom"].get("catalog_sha256")
    if rows["dom"].get("catalog_sha256") != rows["screenshot"].get("catalog_sha256"):
        raise ValueError("scheduled arms use different selected catalog hashes")
    receipt["trial_id"] = str(trial)
    receipt["recordings_paired"] = all(available.values())
    return receipt, reports, unmatched


def _paired_attempts(ledger, task_ids, records, *, allow_nonfresh=False):
    pairs, reports, unmatched = [], [], []
    for task_id in sorted(task_ids):
        for trial in sorted({row["trial"] for row in ledger}):
            rows = {row["arm"]: row for row in ledger if row["task_id"]==task_id and row["trial"]==trial}
            available = {arm: records.get((task_id,trial,arm)) for arm in ("dom","screenshot")}
            receipt, report, missing = _pair_attempt(rows, available, task_id, trial, allow_nonfresh=allow_nonfresh)
            reports.extend(report)
            unmatched.extend(missing)
            pairs.append(receipt)
    # Shared controls are checked across every recorded attempt, including unmatched ones.
    shared = {json.dumps(normalized_settings({k:v for k,v in r["manifest"]["controls"].items() if k not in {"prompt_sha256", "action_schema_sha256"}}),sort_keys=True)
        for r in records.values()}
    if len(shared)>1:
        raise ValueError("shared actor controls differ across recorded attempts")
    for pair in pairs:
        pair["shared_controls"] = json.loads(next(iter(shared))) if shared else next(iter(ledger))["configuration"]
    return pairs, reports, unmatched


def _report_markdown(summary, pairs, reports):
    primary = summary["comparison_cohorts"][summary["metric_policy"]["primary_cohort"]]
    lines = ["# DOM and screenshot results", "",
        f"Scheduled tasks: {summary['scheduled_tasks']}; recorded pairs: {summary['paired_attempts']}; scheduled pairs: {len(pairs)}.", "",
        "The primary comparison retains tasks with nontechnical final recordings in both arms in every selected trial. Completion grades are diagnostic and do not select this cohort.", "",
        "| Cohort | Tasks | DOM recordings | Screenshot recordings |", "|---|---:|---:|---:|"]
    for name, cohort in summary["comparison_cohorts"].items():
        lines.append(f"| {name} | {len(cohort['task_ids'])} | {len(cohort['dom_recordings'])} | {len(cohort['screenshot_recordings'])} |")
    lines += ["", "| Arm | Actor turns | Actor + matching verifier tokens | Actor + both verifiers tokens | Actor-only tokens |",
        "|---|---:|---:|---:|---:|"]
    for mode, row in primary["modes"].items():
        totals = row["comparison_token_totals"]
        values = []
        for scope in ("actor_plus_matching_verifier", "actor_plus_both_verifiers", "actor_only"):
            value = totals[scope]["total_tokens"]
            values.append(str(value["reported_tokens"]) if value["coverage"] == "complete" else f"≥ {value['reported_tokens']}" if value["reported_tokens"] is not None else "unknown")
        lines.append(f"| {mode} | {row['actor_turns']} | {' | '.join(values)} |")
    diagnostics = primary.get("efficiency_diagnostics")
    if diagnostics:
        lines += ["", "## Paired efficiency diagnostics", "",
            "The full matched panel is primary. Completion-conditioned and turn-threshold comparisons are descriptive sensitivities; expensive trajectories remain in the primary totals.", "",
            "| Scope | DOM reduction | 95% paired interval | Median DOM/screenshot ratio | DOM fewer / tied / screenshot fewer |",
            "|---|---:|---|---:|---:|"]
        for scope in diagnostics["scope_order"]:
            value = diagnostics["primary"]["scopes"][scope]
            reduction = value["dom_reduction_fraction"]
            interval = value["confidence_interval"]["dom_reduction_fraction"]
            ratio = value["median_paired_dom_to_screenshot_ratio"]
            lines.append(f"| {scope} | " + (f"{reduction:.2%}" if reduction is not None else "unavailable")
                + " | " + (f"{interval[0]:.2%} to {interval[1]:.2%}" if interval is not None else "unavailable")
                + " | " + (f"{ratio:.4f}" if ratio is not None else "unavailable")
                + f" | {value['dom_fewer_pairs']} / {value['tied_pairs']} / {value['screenshot_fewer_pairs']} |")
        lines += ["", "Positive reductions favour DOM; negative reductions favour screenshots. Intervals resample tasks and paired trials with both actor arms kept together. Missing paired usage remains unavailable.", "",
            "| DOM completion / screenshot completion | Success | Failure | Uncertain | Ungraded |",
            "|---|---:|---:|---:|---:|"]
        for verdict, values in diagnostics["completion_matrix"].items():
            lines.append(f"| {verdict} | " + " | ".join(str(values[key]) for key in ("success", "failure", "uncertain", "ungraded")) + " |")
        common = diagnostics["common_success"]
        lines += ["", f"Both independently graded arms succeed in {common['pairs']} matched pairs.", "",
            "| Common-success scope | DOM | Screenshot | DOM reduction |", "|---|---:|---:|---:|"]
        for scope in diagnostics["scope_order"]:
            value = common["scopes"][scope]
            reduction = value["dom_reduction_fraction"]
            lines.append(f"| {scope} | {value['dom'] if value['dom'] is not None else 'unavailable'} | "
                f"{value['screenshot'] if value['screenshot'] is not None else 'unavailable'} | "
                + (f"{reduction:.2%}" if reduction is not None else "unavailable") + " |")
        lines += ["", "| Exclude a pair when either arm reaches this many turns | Retained pairs | Matching-token DOM reduction |",
            "|---|---:|---:|"]
        for threshold, value in diagnostics["turn_threshold_sensitivity"].items():
            reduction = value["scopes"]["actor_plus_matching_verifier"]["dom_reduction_fraction"]
            lines.append(f"| ≥ {threshold} | {value['pairs']} | "
                + (f"{reduction:.2%}" if reduction is not None else "unavailable") + " |")
    lines += ["", "Tokens are provider-reported totals; cached input and reasoning are subsets. Component and cost coverage are separate. A ≥ value is a known-usage lower bound.", "",
        "| Trial | Driving arm | Screenshot losses | DOM losses |", "|---|---|---:|---:|"]
    for trial, modes in primary["runs"].items():
        for mode, row in modes.items():
            losses = row["evidence_audit"]
            cells = []
            for key in ("screenshot_evidence_loss", "dom_model_evidence_loss"):
                value = losses[key]
                cells.append(f"{value['count']} / {value['denominator']} ({100 * value['rate']:.2f}%)" if value['rate'] is not None else "unavailable")
            lines.append(f"| {trial} | {mode} | {' | '.join(cells)} |")
    lines += ["", "| Driving arm | Format | Source-positive findings | Counted findings | Source audited criteria |",
        "|---|---|---:|---:|---:|"]
    for mode, value in primary["modes"].items():
        for side in ("screenshot", "dom_model"):
            source = value.get("source_evidence_audit", {}).get(side + "_evidence_loss", {})
            counted = value["evidence_audit"][side + "_evidence_loss"]
            lines.append(f"| {mode} | {side} | {source.get('count') if source.get('count') is not None else 'unavailable'} | "
                f"{counted['count'] if counted['count'] is not None else 'unavailable'} | "
                f"{source.get('denominator') if source.get('denominator') is not None else 'unavailable'} |")
    lines += ["", "Each directional loss compares formats from the same recording. Driving arms remain separate; missing audits are not zero loss.", "",
        "Reported evidence flags use a recorded human validation decision where available; original automated counts and validation provenance remain separate.", "",
        "Evidence-loss counts cover exact text and values, URLs, control states, table entries, label–value links, capture omissions, and rules and conditions. All frozen criteria remain in the denominator. Source judgments remain intact; unclassified findings retain their flags and annotation coverage is reported.", "",
        "| Driving arm | Evidence category | Screenshot losses | DOM losses |", "|---|---|---:|---:|"]
    for mode, row in primary["modes"].items():
        for category, counts in row.get("evidence_loss_categories", {}).get("counts", {}).items():
            lines.append(f"| {mode} | {category} | {counts['screenshot']} | {counts['dom_model']} |")
    lines += ["", "Categories describe missing evidence and do not change accepted loss flags. Unclassified findings retain their loss flags.", "",
        "Technical outcomes and completion grades remain in the full-schedule diagnostics in summary.json. Prior technical-attempt costs and excluded final-attempt costs remain in full-experiment accounting; they do not enter comparison tokens or evidence loss.", "",
        "The available_nontechnical cohort excludes each technical final recording. paired_nontechnical also requires both arms of each task/trial. matched_tasks retains the same tasks across all selected trials.", "",
        "Actor tokens per turn use received actor responses only; judge usage never enters that denominator. Completion success rates and pass@k are diagnostic fields, not ranking metrics.", "",
        "All calculations read saved receipts without model calls. Per-task records are in per_task.json; source bindings and full diagnostics are in pairs.json and summary.json."]
    return "\n".join(lines) + "\n"


def _write_reports(output, indexed, summary, pairs, reports):
    # Prevent reports from being mixed into immutable source recordings.
    output = output.resolve()
    from w8bench.run_paths import TEMPORAL_NAME_PATTERN
    if any(not re.fullmatch(r"[0-9a-fA-F]{64}(?:_\d+)?(?:\.[A-Za-z0-9]+)?", part) and TEMPORAL_NAME_PATTERN.search(part) for part in output.parts):
        raise ValueError("Report names must use labels and sequence numbers without dates or times")
    if any(output.is_relative_to(Path(r["source"])) for catalog in indexed for r in catalog.values()):
        raise ValueError("reports must be outside recording folders")
    base, number = output, 1
    while True:
        try:
            output.mkdir(parents=True, exist_ok=False)
            break
        except FileExistsError:
            number += 1
            output = base.with_name(f"{base.name}_{number}")
    from .aggregate_runs import _loss_categories
    findings = []
    for pair in pairs:
        for arm in ("dom", "screenshot"):
            row = pair[arm]
            if row.get("technical_failure") or row.get("evidence_audit_status") != "complete":
                continue
            evaluation = row.get("evaluation") or {}
            stage = evaluation.get("stages", {}).get("audit", {})
            audit_path = Path(row["evaluation_path"]).parent / "evidence_audit.json"
            if not audit_path.is_file() or hashlib.sha256(audit_path.read_bytes()).hexdigest() != stage.get("result_sha256"):
                raise ValueError("Category report audit differs from its evaluation receipt")
            audit = json.loads(audit_path.read_text())
            context = (audit.get("shared_trajectory") or {}).get("evaluation_context") or {}
            if any(context.get(key) != evaluation.get(key) for key in
                    ("actor_arm", "task_id", "trial_id", "recording_sha256")):
                raise ValueError("Category report belongs to a different recording")
            findings.extend(_loss_categories({pair["task_id"]: {"audit": audit, "path": audit_path}},
                {pair["task_id"]}, evaluation["trial_id"], {"inventory": set(), "adjudication": set()}))
            workspace = next(parent.parent for parent in audit_path.parents if parent.name == "evaluations")
            for finding in findings:
                path = Path(finding["source"])
                if path.is_absolute():
                    finding["source"] = path.relative_to(workspace).as_posix()
    for arm in ("dom", "screenshot"):
        selected = [finding for finding in findings if finding["actor_arm"] == arm]
        summary["modes"][arm]["evidence_loss_categories"] = {
            "counts": {category: {side: sum(finding["category"] == category and finding["representation"] == side
                for finding in selected) for side in ("screenshot", "dom_model")}
                for category in sorted({finding["category"] for finding in selected})},
            "labelled_losses": sum(finding["category"] != "Unclassified" for finding in selected),
            "unclassified_losses": sum(finding["category"] == "Unclassified" for finding in selected),
            "policy": "Reviewed source-gap annotations; categories do not change audit decisions."}
    for cohort in summary["comparison_cohorts"].values():
        for arm in ("dom", "screenshot"):
            if arm not in cohort["modes"]:
                continue
            identities = {item["recording_sha256"] for item in cohort[arm + "_recordings"]}
            selected = [finding for finding in findings if finding["actor_arm"] == arm and finding["recording_sha256"] in identities]
            cohort["modes"][arm]["evidence_loss_categories"] = {
                "counts": {category: {side: sum(finding["category"] == category and finding["representation"] == side
                    for finding in selected) for side in ("screenshot", "dom_model")}
                    for category in sorted({finding["category"] for finding in selected})},
                "labelled_losses": sum(finding["category"] != "Unclassified" for finding in selected),
                "unclassified_losses": sum(finding["category"] == "Unclassified" for finding in selected)}
    primary = summary["comparison_cohorts"][summary["metric_policy"]["primary_cohort"]]
    identities = {item["recording_sha256"] for arm in ("dom", "screenshot") for item in primary[arm + "_recordings"]}
    for name, selected in (("evidence_categories.tsv", [finding for finding in findings if finding["recording_sha256"] in identities]),
                           ("available_evidence_categories.tsv", findings)):
        with (output / name).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["run_name", "actor_arm", "judge_profile", "recording_sha256",
                "task", "criterion_index", "representation", "category", "rationale", "finding_sha256", "source"],
                delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(selected)
    write_json(output / "summary.json", summary)
    write_json(output / "pairs.json", pairs)
    write_json(output / "per_task.json", summary["per_task"])
    (output / "report.md").write_text(_report_markdown(summary, pairs, reports), encoding="utf-8")
    print(json.dumps({"report": str(output / "report.md"), "paired_tasks": summary["paired_tasks"],
        "paired_attempts": summary["paired_attempts"], "scheduled_pairs": summary["scheduled_pairs"],
        "scheduled_tasks": summary["scheduled_tasks"], "evaluated_k": summary["evaluated_k"]}, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, nargs="+", required=True, help="one or more run schedules and attempt outcomes")
    parser.add_argument("--pass-k", type=int, nargs="+", help="k values; default is all scheduled trial counts")
    parser.add_argument("--output", type=Path, required=True, help="new report directory")
    parser.add_argument("--allow-nonfresh", action="store_true",
        help="explicitly include reused or unverified browser profiles and record the override")
    args = parser.parse_args(argv)
    ledger, _, task_ids = _read_ledger(args.ledger)
    indexed, records = _recorded_attempts(ledger, allow_nonfresh=args.allow_nonfresh)
    pairs, reports, unmatched = _paired_attempts(ledger, task_ids, records, allow_nonfresh=args.allow_nonfresh)
    summary = aggregate(pairs, pass_k=args.pass_k)
    summary.update(browser_profile_policy={"allow_nonfresh": args.allow_nonfresh,
        "override_used": any(pair.get("browser_profile_policy", {}).get("override_used") for pair in pairs)},
        scheduled_attempts=len(ledger), scheduled_pairs=len(pairs),
        paired_tasks=len({pair["task_id"] for pair in pairs if pair["recordings_paired"]}),
        paired_attempts=sum(pair["recordings_paired"] for pair in pairs),
        scheduled_tasks=len(task_ids), unmatched_arms=unmatched,
        ledger=[str(path.resolve()) for path in args.ledger],
        technical_outcomes=dict(Counter(row["technical_outcome"] for row in ledger)),
        actor_attempts=sum(sum(bool(item.get("started_at")) or item.get("completed") is True
            for item in row["attempts"]) if row.get("attempts") else int(row["technical_outcome"] not in {"not_started", "running"}) for row in ledger),
        technical_reruns=sum(len(row.get("attempts", [])) == 2 and
            (bool(row["attempts"][1].get("started_at")) or row["attempts"][1].get("completed") is True) for row in ledger),
        technical_failures=sum(row["technical_outcome"] == "technical_failure" for row in ledger),
        evaluation_outcomes=dict(Counter(row.get("evaluation_outcome", "not_available") for row in ledger)),
        full_evaluation_completed_attempts=sum(row.get("evaluation_outcome") == "complete" for row in ledger),
        full_evaluation_completion_rate=sum(row.get("evaluation_outcome") == "complete" for row in ledger) / len(ledger),
        judge_processes_without_usage=sum(bool(row.get("judge_started_at")) and not run_directory(Path(row["recording"]), area="evaluations").joinpath("completion.json").is_file() for row in ledger))
    _write_reports(args.output, indexed, summary, pairs, reports)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
