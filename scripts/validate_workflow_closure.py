"""Enhanced Workflow Closure Validator — SD-01/02/03 R2 hardening.

- SD-01: SHA256 verification, actual_deliverable_patterns, manifest consistency
- SD-02: closed requires GPT_REVIEW_RESULT + workflow ledger entry
- SD-03: governance task self-close detection
"""
import sys
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

SUMMARY_ONLY_FILES = {
    "GPT_REVIEW_PROMPT.md", "CLOSURE_REPORT.md", "CLOSURE_REPORT.yaml",
    "SAFETY_ATTESTATION.md", "PACK_MANIFEST.md",
    "WORKFLOW_CLOSURE_VALIDATION.yaml",
}
VERIFICATION_FILES = {
    "TEST_OUTPUT.txt", "BYPASS_CHECK_OUTPUT.txt", "BYPASS_CHECK_OUTPUT.yaml",
    "GATE_OUTPUT.txt", "DOCTOR_OUTPUT.txt",
}

ACTUAL_DELIVERABLE_PATTERNS = [
    "contracts/", "schemas/", "docs/", "templates/", "scripts/",
    "tests/", "pipelines/", "examples/", "review/", "input/",
    "control_plane/",
    "closure/FLOW_OUTCOME.json", "submission/SUBMISSION_RESULT.json",
    "diff.patch",
]

GOVERNANCE_PATTERNS = [
    "contracts/", "policies/", "schemas/",
    "templates/GPT_REVIEW_PROMPT_TEMPLATE.md",
    "scripts/validate_", "scripts/check_",
    "docs/workflow-state", "docs/framework-usage",
    "docs/workflow-memory", "docs/memory-",
]

PAPER_REVIEWER_PACK_AUTHORITY_FALSE_FLAGS = (
    "reviewer_pack_is_final_verdict",
    "workflow_report_is_final_verdict",
    "test_summary_is_final_acceptance",
    "zip_validation_is_final_acceptance",
)

PAPER_REVIEWER_PACK_REQUIRED_FLAGS = PAPER_REVIEWER_PACK_AUTHORITY_FALSE_FLAGS + (
    "summary_is_non_authoritative",
    "cannot_claim_final_success",
)

FINAL_PROMOTION_KEYS = {
    "task_success",
    "task_final_success",
    "final_acceptance",
    "final_verdict",
    "governance_final_verdict",
    "reviewer_acceptance",
    "workflow_final_acceptance",
    "claim_final_success",
    "allow_proceed",
}

SUCCESS_VALUES = {
    "pass",
    "passed",
    "ready",
    "success",
    "succeeded",
    "accepted",
    "closed",
    "complete",
    "completed",
}

BOUNDARY_INDICATORS = {
    "dispatch": {
        "dispatch_success",
        "submission_success",
        "opencode_exit_0",
        "opencode_success",
        "submission_status",
    },
    "test-frame": {
        "test_frame_pass",
        "test_summary_pass",
        "test_report_pass",
        "test_frame_summary",
        "verification_summary",
    },
    "control-plane": {
        "control_plane_dispatched",
        "lease_completed",
        "dispatch_completed",
        "control_plane_completed",
        "lease_status",
    },
    "business-validation": {
        "business_validation_pass",
        "paper_business_validation_pass",
        "journey_validation_pass",
        "paper_function_validation_pass",
        "paper_business_capability_validation_pass",
        "business_capability_validation_status",
    },
}

BLOCKING_SIGNAL_KEYS = {
    "human_gate_required",
    "human_required",
}

BLOCKING_STATUS_KEYS = {
    "overall",
    "status",
    "gate_status",
    "authorization_status",
    "runtime_authorization_status",
}

BLOCKING_VALUES = {
    "human_required",
    "blocked",
    "failed",
    "fail",
    "expired",
    "stale",
    "revoked",
    "scope_mismatch",
}

REAL_CONTENT_VALIDATION_MODES = {
    "real_content",
    "real_content_pilot",
    "live_writelab",
}

SYNTHETIC_VALIDATION_MODES = {
    "synthetic",
    "synthetic_offline",
    "offline_synthetic",
}

VALIDATION_MODE_KEYS = {
    "validation_mode",
    "paper_validation_mode",
    "business_validation_mode",
    "mode",
}

LIVE_WRITELAB_KEYS = {
    "live_writelab_attempted",
    "live_writelab_executed",
    "writelab_http_dispatch",
}

REAL_PAPER_CONTENT_KEYS = {
    "real_paper_content_used",
    "paper_sensitive_input_used",
    "raw_paragraph_text_present",
    "paragraph_text_used",
    "matched_text_present",
    "text_span_present",
}

LIVE_AUTHORIZATION_KEYS = {
    "authorize_live_execution",
    "authorizes_live_execution",
    "live_execution_authorized",
    "live_writelab_authorized",
}


def is_governance_file(path: str) -> bool:
    return any(p in path for p in GOVERNANCE_PATTERNS)


def is_actual_deliverable(path: str) -> bool:
    """Check if file matches actual deliverable patterns."""
    if path in SUMMARY_ONLY_FILES or path in VERIFICATION_FILES:
        return False
    for p in ACTUAL_DELIVERABLE_PATTERNS:
        if path.startswith(p.rstrip("/")) or p.rstrip("/") in path:
            return True
    return False


def sha256_content(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _paper_acceptance_status(parent: dict, pack: dict) -> str:
    acceptance = parent.get("acceptance")
    if isinstance(acceptance, dict):
        status = acceptance.get("status")
        if isinstance(status, str):
            return status.lower()
    for key in ("acceptance_status", "workflow_acceptance_status"):
        status = pack.get(key) or parent.get(key)
        if isinstance(status, str):
            return status.lower()
    return ""


def _validate_paper_reviewer_pack(file_name: str, parent: dict, pack: dict) -> list[str]:
    errors = []
    missing = [flag for flag in PAPER_REVIEWER_PACK_REQUIRED_FLAGS if flag not in pack]
    if missing:
        errors.append(
            f"SD-04: paper reviewer_pack in {file_name} missing authority boundary flags: {missing}"
        )

    for flag in PAPER_REVIEWER_PACK_AUTHORITY_FALSE_FLAGS:
        if pack.get(flag) is True:
            errors.append(
                f"SD-04: paper reviewer_pack in {file_name} sets {flag}=true; "
                "reviewer-pack/report/test/zip outputs are non-authoritative"
            )

    final_source = pack.get("final_verdict_source")
    if final_source and final_source != "agent_acceptance_final_verdict":
        errors.append(
            f"SD-04: paper reviewer_pack in {file_name} has invalid final_verdict_source={final_source!r}"
        )

    workflow_source = pack.get("workflow_final_acceptance_source")
    if workflow_source and workflow_source != "acceptance.status":
        errors.append(
            f"SD-04: paper reviewer_pack in {file_name} has invalid "
            f"workflow_final_acceptance_source={workflow_source!r}"
        )

    if pack.get("workflow_final_acceptance") is True:
        status = _paper_acceptance_status(parent, pack)
        if status != "accepted":
            errors.append(
                f"SD-04: paper reviewer_pack in {file_name} claims workflow_final_acceptance=true "
                f"while acceptance.status={status or 'unknown'}"
            )

    return errors


def _looks_like_paper_reviewer_pack(value: dict) -> bool:
    return (
        value.get("profile") == "paper_redacted_reviewer_pack"
        or any(flag in value for flag in PAPER_REVIEWER_PACK_REQUIRED_FLAGS)
    )


def _collect_paper_reviewer_pack_errors(file_name: str, value, parent=None) -> list[str]:
    errors = []
    if isinstance(value, dict):
        if isinstance(value.get("reviewer_pack"), dict):
            errors.extend(_validate_paper_reviewer_pack(file_name, value, value["reviewer_pack"]))
        elif _looks_like_paper_reviewer_pack(value):
            errors.extend(_validate_paper_reviewer_pack(file_name, parent or value, value))
        for child in value.values():
            errors.extend(_collect_paper_reviewer_pack_errors(file_name, child, value))
    elif isinstance(value, list):
        for child in value:
            errors.extend(_collect_paper_reviewer_pack_errors(file_name, child, parent))
    return errors


def _is_success_claim(value) -> bool:
    if value is True:
        return True
    if isinstance(value, str):
        return value.strip().lower() in SUCCESS_VALUES
    return False


def _contains_key(value, keys: set[str]) -> bool:
    if isinstance(value, dict):
        return any(k in keys or _contains_key(v, keys) for k, v in value.items())
    if isinstance(value, list):
        return any(_contains_key(v, keys) for v in value)
    return False


def _contains_success_claim(value) -> bool:
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FINAL_PROMOTION_KEYS and _is_success_claim(child):
                return True
            if _contains_success_claim(child):
                return True
    elif isinstance(value, list):
        return any(_contains_success_claim(child) for child in value)
    return False


def _contains_blocking_signal(value) -> bool:
    if isinstance(value, dict):
        for key, child in value.items():
            if key in BLOCKING_SIGNAL_KEYS and child is True:
                return True
            if key in BLOCKING_STATUS_KEYS and isinstance(child, str):
                if child.strip().lower() in BLOCKING_VALUES:
                    return True
            if key == "runtime_authorization" and isinstance(child, dict):
                status = child.get("status") or child.get("authorization_status")
                if isinstance(status, str) and status.strip().lower() in BLOCKING_VALUES:
                    return True
            if _contains_blocking_signal(child):
                return True
    elif isinstance(value, list):
        return any(_contains_blocking_signal(child) for child in value)
    return False


def _key_name(key) -> str:
    return str(key).strip().lower()


def _normalize_token(value) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip().lower().replace("-", "_")


def _is_truthy(value) -> bool:
    if value is True:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "pass", "passed", "success"}
    return False


def _is_false(value) -> bool:
    if value is False:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"false", "no", "0"}
    return False


def _iter_key_values(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield _key_name(key), child
            yield from _iter_key_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from _iter_key_values(child)


def _has_truthy_key(value, keys: set[str]) -> bool:
    return any(key in keys and _is_truthy(child) for key, child in _iter_key_values(value))


def _has_false_key(value, keys: set[str]) -> bool:
    return any(key in keys and _is_false(child) for key, child in _iter_key_values(value))


def _has_non_empty_key(value, keys: set[str]) -> bool:
    for key, child in _iter_key_values(value):
        if key not in keys:
            continue
        if isinstance(child, str) and child.strip():
            return True
        if isinstance(child, (list, tuple, set, dict)) and child:
            return True
    return False


def _contains_validation_mode(value, modes: set[str]) -> bool:
    return any(
        key in VALIDATION_MODE_KEYS and _normalize_token(child) in modes
        for key, child in _iter_key_values(value)
    )


def _find_runtime_authorizations(value) -> list[dict]:
    authorizations = []
    for key, child in _iter_key_values(value):
        if key == "runtime_authorization" and isinstance(child, dict):
            authorizations.append(child)
    return authorizations


def _parse_expires_at(value):
    if not isinstance(value, str) or not value.strip():
        return None
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _runtime_authorization_problems(authorization: dict) -> list[str]:
    problems = []
    if not _is_truthy(authorization.get("authorized")):
        problems.append("authorized is not true")

    expires_at = _parse_expires_at(authorization.get("expires_at"))
    if expires_at is None:
        problems.append("expires_at missing or malformed")
    elif expires_at <= datetime.now(timezone.utc):
        problems.append("expires_at is expired")

    for key in ("approved_at", "project_root", "workspace_root", "decision_maker", "decision_reason"):
        if not isinstance(authorization.get(key), str) or not authorization[key].strip():
            problems.append(f"{key} missing")

    allowed_repos = authorization.get("allowed_repos")
    if not isinstance(allowed_repos, list) or not allowed_repos:
        problems.append("allowed_repos missing")

    if authorization.get("risk_acknowledged") is not True:
        problems.append("risk_acknowledged is not true")

    return problems


def _has_fresh_scoped_runtime_authorization(value) -> tuple[bool, list[str]]:
    authorizations = _find_runtime_authorizations(value)
    if not authorizations:
        return False, ["runtime_authorization missing"]

    all_problems = []
    for authorization in authorizations:
        problems = _runtime_authorization_problems(authorization)
        if not problems:
            return True, []
        all_problems.extend(problems)
    return False, sorted(set(all_problems))


def _collect_real_content_authorization_errors(file_name: str, value) -> list[str]:
    if not isinstance(value, (dict, list)):
        return []

    errors = []
    has_real_content_mode = _contains_validation_mode(value, REAL_CONTENT_VALIDATION_MODES)
    has_synthetic_mode = _contains_validation_mode(value, SYNTHETIC_VALIDATION_MODES)
    has_live_writelab = _has_truthy_key(value, LIVE_WRITELAB_KEYS)
    has_real_paper_content = _has_truthy_key(value, REAL_PAPER_CONTENT_KEYS)
    has_live_authorization_claim = _has_truthy_key(value, LIVE_AUTHORIZATION_KEYS)

    if _has_false_key(value, {"runtime_authorization_required_for_real_content"}):
        errors.append(
            f"SD-07: {file_name} disables runtime_authorization_required_for_real_content; "
            "real paper content and live WriteLab require fresh RuntimeAuthorization"
        )

    if has_synthetic_mode and (has_live_writelab or has_real_paper_content or has_live_authorization_claim):
        errors.append(
            f"SD-07: synthetic/offline evidence in {file_name} cannot authorize or claim "
            "live WriteLab execution or real paper content use"
        )

    requires_authorization = has_real_content_mode or has_live_writelab or has_real_paper_content
    if requires_authorization:
        has_authorization, authorization_problems = _has_fresh_scoped_runtime_authorization(value)
        if not has_authorization:
            errors.append(
                f"SD-07: real-content/live evidence in {file_name} lacks fresh scoped "
                f"RuntimeAuthorization ({'; '.join(authorization_problems)})"
            )
        if not _has_non_empty_key(value, {"human_gate_ref"}):
            errors.append(
                f"SD-07: real-content/live evidence in {file_name} lacks non-empty human_gate_ref"
            )

    if has_live_writelab and not _has_non_empty_key(value, {"human_gate_ref"}):
        errors.append(
            f"SD-07: live WriteLab evidence in {file_name} lacks human_gate_ref"
        )

    if has_real_paper_content:
        if not _has_non_empty_key(value, {"authorized_sensitive_fields", "allowed_sensitive_fields"}):
            errors.append(
                f"SD-07: real paper content evidence in {file_name} lacks authorized_sensitive_fields"
            )
        if not _has_truthy_key(value, {"redaction_required"}):
            errors.append(
                f"SD-07: real paper content evidence in {file_name} must set redaction_required=true"
            )

    return errors


def _collect_non_authoritative_evidence_errors(file_name: str, value) -> list[str]:
    errors = []
    if not isinstance(value, (dict, list)):
        return errors

    has_success_claim = _contains_success_claim(value)
    for source, indicators in BOUNDARY_INDICATORS.items():
        if _contains_key(value, indicators) and has_success_claim:
            if source == "business-validation":
                errors.append(
                    f"SD-06: {source} evidence in {file_name} is non-authoritative; "
                    "Paper Business Capability Validation PASS cannot claim final governance acceptance"
                )
                continue
            errors.append(
                f"SD-05: {source} evidence in {file_name} is non-authoritative; "
                "execution/test/control-plane success cannot claim final acceptance"
            )

    if _contains_blocking_signal(value) and has_success_claim:
        errors.append(
            f"SD-05: blocking state in {file_name} was promoted to success; "
            "HUMAN_REQUIRED, BLOCKED, FAILED, or expired authorization must remain blocking"
        )

    return errors


def validate_evidence_pack(zip_path: str) -> dict:
    result = {
        "result": "pending",
        "manifest_valid": False,
        "hashes_verified": False,
        "summary_only_pack": True,
        "actual_deliverables_count": 0,
        "sd01_checks": {},
        "sd02_checks": {},
        "sd03_checks": {},
        "sd04_checks": {},
        "sd05_checks": {},
        "sd07_checks": {},
        "blocking_issues": [],
    }
    errors = []

    zp = Path(zip_path)
    if not zp.exists():
        result["result"] = "fail"
        result["blocking_issues"].append("ZIP 文件不存在")
        return result

    try:
        with zipfile.ZipFile(str(zp), "r") as zf:
            namelist = set(zf.namelist())
            # Read all file contents for hash verification
            file_contents = {n: zf.read(n) for n in namelist}

            # === SD-01: Manifest + SHA256 + actual deliverables ===

            if "PACK_MANIFEST.md" not in namelist:
                errors.append("SD-01: PACK_MANIFEST.md 不在 ZIP 中")
                result["sd01_checks"]["manifest_present"] = False
            else:
                result["sd01_checks"]["manifest_present"] = True
                manifest_text = file_contents["PACK_MANIFEST.md"].decode("utf-8")

                manifest_entries = {}  # path -> sha256 from manifest
                for line in manifest_text.split("\n"):
                    if line.startswith("|") and not line.startswith("|---") and "|" in line[1:]:
                        parts = [p.strip() for p in line.split("|")[1:-1]]
                        if parts and parts[0] and parts[0] != "path":
                            manifest_entries[parts[0]] = parts[2] if len(parts) > 2 else ""

                manifest_files = set(manifest_entries.keys())
                zip_set = {n.replace("\\", "/") for n in namelist}
                extra_zip = zip_set - manifest_files
                extra_man = manifest_files - zip_set
                result["sd01_checks"]["manifest_bidirectional"] = not extra_zip and not extra_man
                result["manifest_valid"] = result["sd01_checks"]["manifest_bidirectional"]
                if extra_zip:
                    errors.append(f"SD-01: ZIP 有文件不在 manifest: {extra_zip}")
                if extra_man:
                    errors.append(f"SD-01: manifest 有文件不在 ZIP: {extra_man}")

                # SHA256 verification
                hash_errors = []
                for fname, content in file_contents.items():
                    fname_norm = fname.replace("\\", "/")
                    if fname_norm == "PACK_MANIFEST.md":
                        continue  # self-excluded
                    if fname_norm in manifest_entries:
                        expected = manifest_entries[fname_norm]
                        if expected == "self_excluded":
                            continue
                        actual = sha256_content(content)
                        if expected and expected != actual:
                            hash_errors.append(f"{fname_norm}: manifest={expected[:16]}... actual={actual[:16]}...")
                result["sd01_checks"]["hash_errors"] = hash_errors
                result["hashes_verified"] = len(hash_errors) == 0
                if hash_errors:
                    errors.append(f"SD-01: SHA256 不匹配 ({len(hash_errors)} files)")

            # SD-01: actual deliverables check
            actual_deliverables = {f for f in namelist if is_actual_deliverable(f)}
            result["actual_deliverables_count"] = len(actual_deliverables)
            result["summary_only_pack"] = len(actual_deliverables) == 0
            result["sd01_checks"]["actual_deliverables_found"] = sorted(actual_deliverables)
            result["sd01_checks"]["summary_only"] = result["summary_only_pack"]
            if result["summary_only_pack"]:
                errors.append("SD-01: summary-only evidence pack — 无 actual deliverables")

            # SD-01: claimed output check
            if "CLOSURE_REPORT.md" in namelist:
                closure_text = file_contents["CLOSURE_REPORT.md"].decode("utf-8")
                if "test" in closure_text.lower() and "TEST_OUTPUT.txt" not in namelist:
                    errors.append("SD-01: closure 提及测试但缺 TEST_OUTPUT.txt")
                if "bypass" in closure_text.lower() and "BYPASS_CHECK_OUTPUT.txt" not in namelist:
                    errors.append("SD-01: closure 提及 bypass 但缺 BYPASS_CHECK_OUTPUT.txt")

            # === SD-02: closure state + GPT review + ledger (R4: content-validated) ===
            result["sd02_checks"]["can_detect"] = True
            has_closed = False
            gpt_review_valid = False
            ledger_valid = False

            # Find GPT review files
            gpt_review_files = [f for f in namelist if f in (
                "GPT_REVIEW_RESULT.yaml", "GPT_REVIEW_RESULT.json",
                "GPT_REPLY.txt", "GPT_REPLY.yaml",
            ) or (f.startswith("evidence/") and ("GPT_REVIEW_RESULT" in f or "GPT_REPLY" in f))]
            result["sd02_checks"]["gpt_review_files_found"] = gpt_review_files

            # Find ledger files
            ledger_files = [f for f in namelist if "WORKFLOW_AUDIT_LEDGER" in f or "workflow_ledger" in f.lower()]
            result["sd02_checks"]["ledger_files_found"] = ledger_files

            # R5: Extract expected REVIEW_RUN_ID from CLOSURE_REPORT
            expected_rid = ""
            expected_task_id = ""
            if "CLOSURE_REPORT.md" in namelist:
                cr_text = file_contents["CLOSURE_REPORT.md"].decode("utf-8")
                for line in cr_text.split("\n"):
                    l = line.strip()
                    if l.startswith("REVIEW_RUN_ID:") or l.startswith("review_run_id:"):
                        v = l.split(":", 1)[1].strip().strip('"')
                        if v and "{{" not in v:
                            expected_rid = v.lower()
                    if l.startswith("task_id:") or l.startswith("TASK_ID:"):
                        v = l.split(":", 1)[1].strip().strip('"')
                        if v and "{{" not in v:
                            expected_task_id = v.lower()

            # R5: deep validate GPT review content (bound to expected_rid)
            if gpt_review_files and expected_rid:
                for grf in gpt_review_files:
                    try:
                        grf_text = file_contents[grf].decode("utf-8").lower()
                        has_accepted_v = "overall_judgment: accepted" in grf_text or "overall_judgment:accepted" in grf_text
                        has_gpt_reviewer = "reviewer_type: gpt" in grf_text or "reviewer_type:gpt" in grf_text
                        grf_rid = ""
                        for line in grf_text.split("\n"):
                            if "review_run_id:" in line:
                                grf_rid = line.split(":", 1)[1].strip().strip('"')
                                break
                        rid_match = not expected_rid or grf_rid == expected_rid
                        if has_accepted_v and has_gpt_reviewer and rid_match:
                            gpt_review_valid = True
                    except:
                        pass
            elif not expected_rid:
                gpt_review_valid = any(  # fallback: check without binding
                    "overall_judgment: accepted" in file_contents[f].decode("utf-8").lower()
                    and "reviewer_type: gpt" in file_contents[f].decode("utf-8").lower()
                    for f in gpt_review_files) if gpt_review_files else False
            result["sd02_checks"]["gpt_review_valid"] = gpt_review_valid
            result["sd02_checks"]["expected_rid"] = expected_rid

            # R5: deep validate ledger content (bound to expected_rid/expected_task_id)
            if ledger_files:
                for lf in ledger_files:
                    try:
                        lf_text = file_contents[lf].decode("utf-8").lower()
                        has_closed_entry = "final_status: closed" in lf_text or "status: closed" in lf_text
                        has_task_rid = (expected_rid and expected_rid in lf_text) or (expected_task_id and expected_task_id in lf_text)
                        if has_closed_entry and has_task_rid:
                            ledger_valid = True
                    except:
                        pass
            result["sd02_checks"]["ledger_valid"] = ledger_valid

            if "CLOSURE_REPORT.md" in namelist:
                closure_text = file_contents["CLOSURE_REPORT.md"].decode("utf-8").lower()
                has_closed = "final_status: closed" in closure_text or "final_status:closed" in closure_text
                has_ready = "task_status: ready_for_review" in closure_text

                if has_closed:
                    if not gpt_review_valid:
                        if not gpt_review_files:
                            errors.append("SD-02: final_status=closed 但证据包中无 GPT_REVIEW_RESULT 文件")
                        else:
                            errors.append("SD-02: final_status=closed 但 GPT_REVIEW_RESULT 内容无效（需 overall_judgment=accepted + reviewer_type=gpt + REVIEW_RUN_ID）")
                        result["sd02_checks"]["closed_without_gpt_accepted"] = True

                    if not ledger_valid:
                        if not ledger_files:
                            errors.append("SD-02: final_status=closed 但证据包中无 WORKFLOW_AUDIT_LEDGER 文件")
                        else:
                            errors.append("SD-02: final_status=closed 但 WORKFLOW_AUDIT_LEDGER 内容无效（需 final_status=closed + REVIEW_RUN_ID）")
                        result["sd02_checks"]["closed_without_ledger"] = True

                if has_ready and has_closed:
                    errors.append("SD-02: task_status=ready_for_review 与 final_status=closed 矛盾")
                    result["sd02_checks"]["ready_for_review_as_closed"] = True

                has_accepted = "final_status: accepted" in closure_text or "final_status:accepted" in closure_text
                if has_accepted and not gpt_review_valid:
                    errors.append("SD-02: accepted_without_valid_gpt_review — closure 声称 accepted 但无有效 GPT_REVIEW_RESULT")
                    result["sd02_checks"]["accepted_without_review_result"] = True

            # === SD-03: governance self-close (R4: uses SD-02 gpt_review_valid check) ===
            has_governance_files = any(is_governance_file(f) for f in namelist)
            result["sd03_checks"]["governance_files_present"] = has_governance_files

            if has_governance_files and has_closed and not gpt_review_valid:
                errors.append("SD-03: governance task self-closed — 治理文件存在且 final_status=closed 但无有效 GPT_REVIEW_RESULT（需 reviewer_type=gpt + accepted）")
                result["sd03_checks"]["governance_self_close"] = True

            if "CLOSURE_REPORT.md" in namelist:
                closure_text_r4 = file_contents["CLOSURE_REPORT.md"].decode("utf-8").lower()
                has_retroactive = "retroactive_review" in closure_text_r4
                has_prior = "prior_status" in closure_text_r4
                has_corrected = "corrected_status" in closure_text_r4
                has_reason = "reason_for_retroactive" in closure_text_r4

                if has_retroactive:
                    if not has_prior:
                        errors.append("SD-03: retroactive_review 但缺 prior_status")
                    if not has_corrected:
                        errors.append("SD-03: retroactive_review 但缺 corrected_status")
                    if not has_reason:
                        errors.append("SD-03: retroactive_review 但缺 reason_for_retroactive_review")

            # === SD-04: paper report/reviewer-pack non-authoritative boundary ===
            paper_boundary_errors = []
            paper_json_files = [f for f in namelist if f.lower().endswith(".json")]
            for jf in paper_json_files:
                try:
                    parsed = json.loads(file_contents[jf].decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                paper_boundary_errors.extend(_collect_paper_reviewer_pack_errors(jf, parsed))
            result["sd04_checks"]["paper_json_files_scanned"] = sorted(paper_json_files)
            result["sd04_checks"]["paper_reviewer_pack_errors"] = paper_boundary_errors
            errors.extend(paper_boundary_errors)

            # === SD-05/06: non-authoritative evidence is not final acceptance ===
            final_boundary_errors = []
            for jf in paper_json_files:
                try:
                    parsed = json.loads(file_contents[jf].decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                final_boundary_errors.extend(_collect_non_authoritative_evidence_errors(jf, parsed))
            result["sd05_checks"]["json_files_scanned"] = sorted(paper_json_files)
            result["sd05_checks"]["final_verdict_boundary_errors"] = final_boundary_errors
            errors.extend(final_boundary_errors)

            # === SD-07: real-content/live WriteLab RuntimeAuthorization boundary ===
            real_content_authorization_errors = []
            for jf in paper_json_files:
                try:
                    parsed = json.loads(file_contents[jf].decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                real_content_authorization_errors.extend(
                    _collect_real_content_authorization_errors(jf, parsed)
                )
            result["sd07_checks"]["json_files_scanned"] = sorted(paper_json_files)
            result["sd07_checks"]["real_content_authorization_errors"] = real_content_authorization_errors
            errors.extend(real_content_authorization_errors)

    except zipfile.BadZipFile:
        result["result"] = "fail"
        result["blocking_issues"].append("不是有效的 ZIP 文件")
        return result

    result["blocking_issues"].extend(errors)
    result["result"] = "fail" if errors else "pass"
    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_workflow_closure.py <evidence_pack.zip>")
        return 2

    zip_path = sys.argv[1]
    result = validate_evidence_pack(zip_path)

    print(f"WORKFLOW_CLOSURE_VALIDATION:")
    print(f"  result: {result['result']}")
    print(f"  manifest_valid: {result['manifest_valid']}")
    print(f"  hashes_verified: {result['hashes_verified']}")
    print(f"  summary_only_pack: {result['summary_only_pack']}")
    print(f"  actual_deliverables_count: {result['actual_deliverables_count']}")
    print(f"  blocking_issues:")
    for issue in result["blocking_issues"]:
        print(f"    - {issue}")
    if not result["blocking_issues"]:
        print(f"    []")

    return {"pass": 0, "fail": 1}.get(result["result"], 2)


if __name__ == "__main__":
    sys.exit(main())
