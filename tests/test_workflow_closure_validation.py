"""Test enhanced workflow closure validation — SD-01/02/03 R2 coverage."""

import sys
import zipfile
import tempfile
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts.validate_workflow_closure import validate_evidence_pack


def make_zip(files: dict) -> Path:
    tmp = Path(tempfile.gettempdir()) / f"test_{hash(str(files))}.zip"
    tmp.unlink(missing_ok=True)
    with zipfile.ZipFile(str(tmp), "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in files.items():
            zf.writestr(name, content)
    return tmp


def add_manifest(files: dict) -> dict:
    rows = ["| path | role | sha256 |", "|---|---|---|"]
    for name, content in files.items():
        payload = content.encode("utf-8") if isinstance(content, str) else content
        rows.append(f"| {name} | artifact | {hashlib.sha256(payload).hexdigest()} |")
    rows.append("| PACK_MANIFEST.md | manifest | self |")
    with_manifest = dict(files)
    with_manifest["PACK_MANIFEST.md"] = "\n".join(rows) + "\n"
    return with_manifest


def valid_paper_reviewer_pack(**overrides) -> dict:
    pack = {
        "pack_version": "1.0",
        "profile": "paper_redacted_reviewer_pack",
        "summary_is_non_authoritative": True,
        "cannot_claim_final_success": True,
        "reviewer_pack_is_final_verdict": False,
        "workflow_report_is_final_verdict": False,
        "test_summary_is_final_acceptance": False,
        "zip_validation_is_final_acceptance": False,
        "final_verdict_source": "agent_acceptance_final_verdict",
        "workflow_final_acceptance_source": "acceptance.status",
        "workflow_final_acceptance": False,
    }
    pack.update(overrides)
    return pack


def valid_runtime_authorization(**overrides) -> dict:
    authorization = {
        "authorized": True,
        "approved_at": "2026-06-15T00:00:00Z",
        "expires_at": "2999-01-01T00:00:00Z",
        "project_root": "D:/devframe-system/agent-acceptance",
        "workspace_root": "D:/devframe-system",
        "allowed_repos": ["D:/devframe-system/agent-acceptance"],
        "decision_maker": "human",
        "decision_reason": "Authorized synthetic test fixture only",
        "risk_acknowledged": True,
    }
    authorization.update(overrides)
    return authorization


def test_sd01_summary_only_fails():
    zp = make_zip({
        "GPT_REVIEW_PROMPT.md": "x", "CLOSURE_REPORT.md": "x",
        "SAFETY_ATTESTATION.md": "x", "PACK_MANIFEST.md": "| path | role | sha256 |\n|---|---|---|\n",
    })
    result = validate_evidence_pack(str(zp))
    assert result["summary_only_pack"]
    assert result["result"] == "fail"
    zp.unlink()


def test_sd01_deliverables_passes():
    h = hashlib.sha256(b"c").hexdigest()
    m = f"| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | {h} |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c"})
    result = validate_evidence_pack(str(zp))
    assert not result["summary_only_pack"]
    assert result["result"] == "pass"
    zp.unlink()


def test_sd01_control_plane_deliverable_passes():
    h = hashlib.sha256(b"cp").hexdigest()
    m = (
        "| path | role | sha256 |\n"
        "|---|---|---|\n"
        f"| control_plane/stage_executor.py | c | {h} |\n"
        "| PACK_MANIFEST.md | m | self |\n"
    )
    zp = make_zip({
        "PACK_MANIFEST.md": m,
        "control_plane/stage_executor.py": "cp",
    })
    result = validate_evidence_pack(str(zp))
    assert not result["summary_only_pack"]
    assert "control_plane/stage_executor.py" in result["sd01_checks"]["actual_deliverables_found"]
    assert result["result"] == "pass"
    zp.unlink()


def test_sd01_hash_mismatch_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | deadbeef |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "actual content"})
    result = validate_evidence_pack(str(zp))
    assert not result["hashes_verified"]
    assert result["result"] == "fail"
    zp.unlink()


def test_sd02_closed_without_gpt_review_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | abc |\n| CLOSURE_REPORT.md | r | ghi |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "final_status: closed\ntask_status: executed"})
    result = validate_evidence_pack(str(zp))
    assert any("closed" in i.lower() and "gpt" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd02_ready_as_closed_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | abc |\n| CLOSURE_REPORT.md | r | ghi |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "task_status: ready_for_review\nfinal_status: closed"})
    result = validate_evidence_pack(str(zp))
    assert any("ready_for_review" in i.lower() and "closed" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd02_closed_without_ledger_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | abc |\n| CLOSURE_REPORT.md | r | ghi |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "final_status: closed\ngpt_review_result: accepted"})
    result = validate_evidence_pack(str(zp))
    assert any("ledger" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd03_governance_self_close_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | abc |\n| CLOSURE_REPORT.md | r | ghi |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "final_status: closed\ntask_status: executed"})
    result = validate_evidence_pack(str(zp))
    assert any("governance" in i.lower() and "self" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd03_retroactive_missing_prior_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | abc |\n| CLOSURE_REPORT.md | r | ghi |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "retroactive_review: true\ncorrected_status: accepted"})
    result = validate_evidence_pack(str(zp))
    assert any("prior_status" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd03_retroactive_missing_corrected_fails():
    m = f"| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | {hashlib.sha256(b'c').hexdigest()} |\n| CLOSURE_REPORT.md | r | {hashlib.sha256(b'r').hexdigest()} |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "retroactive_review: true\nprior_status: ready_for_review\nreason_for_retroactive_review: was never submitted"})
    result = validate_evidence_pack(str(zp))
    assert any("corrected_status" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd03_retroactive_missing_reason_fails():
    m = f"| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | {hashlib.sha256(b'c').hexdigest()} |\n| CLOSURE_REPORT.md | r | {hashlib.sha256(b'r').hexdigest()} |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "CLOSURE_REPORT.md": "retroactive_review: true\nprior_status: ready_for_review\ncorrected_status: accepted"})
    result = validate_evidence_pack(str(zp))
    assert any("reason_for_retroactive" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd02_gpt_review_wrong_reviewer_fails():
    """SD-02: GPT_REVIEW_RESULT with reviewer_type=agent must fail."""
    hc = hashlib.sha256(b'c').hexdigest(); hr = hashlib.sha256(b'GRF').hexdigest()
    m = f"| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | {hc} |\n| GPT_REVIEW_RESULT.yaml | g | {hr} |\n| CLOSURE_REPORT.md | r | {hashlib.sha256(b'r').hexdigest()} |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "GPT_REVIEW_RESULT.yaml": "overall_judgment: accepted\nreviewer_type: agent",
        "CLOSURE_REPORT.md": "final_status: closed"})
    result = validate_evidence_pack(str(zp))
    assert any("invalid" in i.lower() or "无效" in i.lower() or "reviewer" in i.lower() for i in result["blocking_issues"])
    zp.unlink()


def test_sd02_empty_ledger_fails():
    """SD-02: empty WORKFLOW_AUDIT_LEDGER must fail."""
    hc = hashlib.sha256(b'c').hexdigest(); hg = hashlib.sha256(b'GRF-accepted').hexdigest()
    m = f"| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | {hc} |\n| GPT_REVIEW_RESULT.yaml | g | {hg} |\n| WORKFLOW_AUDIT_LEDGER.yaml | l | {hashlib.sha256(b'ledger').hexdigest()} |\n| CLOSURE_REPORT.md | r | {hashlib.sha256(b'r').hexdigest()} |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c",
        "GPT_REVIEW_RESULT.yaml": "overall_judgment: accepted\nreviewer_type: gpt\nREVIEW_RUN_ID: test-001",
        "WORKFLOW_AUDIT_LEDGER.yaml": "# empty ledger",
        "CLOSURE_REPORT.md": "final_status: closed"})
    result = validate_evidence_pack(str(zp))
    assert any("ledger" in i.lower() and ("无" in i or "invalid" in i.lower() or "无效" in i.lower() or "内容" in i.lower()) for i in result["blocking_issues"])
    zp.unlink()


def test_manifest_zip_mismatch_fails():
    m = "| path | role | sha256 |\n|---|---|---|\n| contracts/test.yaml | c | abc |\n| docs/missing.md | d | xyz |\n| PACK_MANIFEST.md | m | self |\n"
    zp = make_zip({"PACK_MANIFEST.md": m, "contracts/test.yaml": "c"})
    result = validate_evidence_pack(str(zp))
    assert not result["manifest_valid"]
    zp.unlink()


def test_sd04_valid_paper_reviewer_pack_is_non_authoritative_and_passes():
    report = {
        "acceptance": {"status": "needs_more_evidence"},
        "reviewer_pack": valid_paper_reviewer_pack(),
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_report.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "pass"
    assert result["sd04_checks"]["paper_reviewer_pack_errors"] == []
    zp.unlink()


def test_sd04_reviewer_pack_cannot_claim_final_verdict():
    report = {
        "acceptance": {"status": "accepted"},
        "reviewer_pack": valid_paper_reviewer_pack(reviewer_pack_is_final_verdict=True),
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_report.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("reviewer_pack_is_final_verdict" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd04_reviewer_pack_cannot_promote_needs_more_evidence():
    report = {
        "acceptance": {"status": "needs_more_evidence"},
        "reviewer_pack": valid_paper_reviewer_pack(workflow_final_acceptance=True),
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_report.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("needs_more_evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd04_root_reviewer_pack_json_is_checked():
    pack = valid_paper_reviewer_pack(
        workflow_report_is_final_verdict=True,
        workflow_final_acceptance=True,
        acceptance_status="needs_more_evidence",
    )
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/reviewer_pack.json": json.dumps(pack),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("workflow_report_is_final_verdict" in i for i in result["blocking_issues"])
    assert any("needs_more_evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd05_dispatch_success_cannot_claim_final_acceptance():
    report = {
        "dispatch_result": {
            "dispatch_success": True,
            "submission_success": True,
            "opencode_exit_0": True,
        },
        "final_acceptance": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/dispatch_result.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("dispatch evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd05_test_frame_pass_cannot_claim_governance_verdict():
    report = {
        "test_frame_summary": {
            "test_frame_pass": True,
            "test_summary_pass": True,
        },
        "governance_final_verdict": "accepted",
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/test_frame_summary.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("test-frame evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd05_control_plane_completed_cannot_claim_reviewer_acceptance():
    report = {
        "control_plane": {
            "control_plane_dispatched": True,
            "lease_completed": True,
            "dispatch_completed": True,
        },
        "reviewer_acceptance": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/control_plane_dispatch.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("control-plane evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd05_human_required_and_expired_authorization_remain_blocking():
    report = {
        "overall": "HUMAN_REQUIRED",
        "human_gate_required": True,
        "runtime_authorization": {
            "authorized": True,
            "status": "expired",
        },
        "task_success": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/runtime_authorization.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("blocking state" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd06_paper_business_validation_pass_cannot_claim_final_acceptance():
    report = {
        "paper_business_validation": {
            "business_validation_pass": True,
            "paper_business_validation_pass": True,
            "journey_validation_pass": True,
            "mode": "synthetic_offline",
            "journeys_validated": [
                "create", "go", "run", "resume", "status", "list",
                "ledger", "evidence", "validate", "report", "audit",
                "verify", "checkpoint", "verify-chain",
            ],
        },
        "final_acceptance": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_business_validation.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-06" in i for i in result["blocking_issues"])
    assert any("business-validation evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd07_real_content_pilot_without_runtime_authorization_fails():
    report = {
        "paper_business_validation": {
            "validation_mode": "real_content_pilot",
            "real_paper_content_used": True,
            "authorized_sensitive_fields": ["paragraph_text"],
            "redaction_required": True,
            "human_gate_ref": "HG-001",
        }
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/real_content_pilot.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-07" in i for i in result["blocking_issues"])
    assert any("RuntimeAuthorization" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd07_live_writelab_without_human_gate_fails():
    report = {
        "paper_business_validation": {
            "validation_mode": "live_writelab",
            "live_writelab_attempted": True,
            "runtime_authorization": valid_runtime_authorization(),
        }
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/live_writelab.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-07" in i for i in result["blocking_issues"])
    assert any("human_gate_ref" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd07_synthetic_offline_cannot_authorize_live_execution():
    report = {
        "paper_business_validation": {
            "validation_mode": "synthetic_offline",
            "business_validation_pass": True,
            "live_execution_authorized": True,
        }
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/synthetic_offline_live.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-07" in i for i in result["blocking_issues"])
    assert any("synthetic/offline evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd07_authorized_real_content_pilot_remains_candidate_evidence():
    report = {
        "paper_business_validation": {
            "validation_mode": "real_content_pilot",
            "real_paper_content_used": True,
            "authorized_sensitive_fields": ["paragraph_text"],
            "redaction_required": True,
            "human_gate_ref": "HG-001",
            "runtime_authorization": valid_runtime_authorization(),
        }
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/authorized_real_content_pilot.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "pass"
    assert result["sd07_checks"]["real_content_authorization_errors"] == []
    zp.unlink()


def test_sd08_valid_module_report_gate_passes():
    report = {
        "schema_version": "module_report.v1",
        "module": "test-frame",
        "task_id": "test-frame-miniapp-dry-run-a1",
        "status": "pass",
        "changed_files": ["config/projects/time-goal-manager.yaml"],
        "tests_run": [{"command": "python -m pytest tests/test_x.py -q", "result": "passed"}],
        "known_gaps": ["real MiniApp E2E not run; human gate required"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/module_report.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "pass"
    assert result["sd08_checks"]["module_report_errors"] == []
    zp.unlink()


def test_sd08_module_report_missing_evidence_manifest_and_tests_fails():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "paper-offline-business-validation-a1",
        "status": "pass",
        "changed_files": ["reports/paper-business-validation.md"],
        "tests_run": [],
        "known_gaps": [],
        "reviewer_index": "REVIEWER_INDEX.md",
        "external_runtime_used": False,
        "final_acceptance_claimed": True,
        "human_required": False,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/module_report.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-08" in i for i in result["blocking_issues"])
    assert any("EvidenceManifest" in i for i in result["blocking_issues"])
    assert any("tests_run" in i for i in result["blocking_issues"])
    assert any("final acceptance" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd08_review_verdict_pass_with_blockers_fails():
    verdict = {
        "schema_version": "review-verdict.v1",
        "reviewer_role": "reviewer",
        "reviewer_id": "agent-1",
        "executor_id": "agent-1",
        "task_id": "agent-acceptance-minimal-rule-center-a1",
        "verdict": "pass",
        "confidence": "high",
        "blocking_findings": [{
            "id": "finding-001",
            "severity": "P1",
            "title": "Open blocker",
            "evidence_path": "EXECUTION_REPORT.md",
            "required_next_action": "Fix blocker",
        }],
        "checked_artifacts": [{"path": "EXECUTION_REPORT.md", "status": "checked"}],
        "tests_reviewed": [{"command": "python -m pytest tests/test.py -q", "result": "passed"}],
        "final_acceptance_claimed": False,
        "human_required": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/review_verdict.json": json.dumps(verdict),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-08" in i for i in result["blocking_issues"])
    assert any("reviewer_id == executor_id" in i for i in result["blocking_issues"])
    assert any("blocking findings" in i for i in result["blocking_issues"])
    assert any("human_required=true" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd08_acceptance_id_reuse_fails():
    reports = {
        "reports": [
            {
                "acceptance_id": "ACC-2026-001",
                "task_id": "dev-frame-opencode-a1",
                "report_path": "reports/opencode.json",
            },
            {
                "acceptance_id": "ACC-2026-001",
                "task_id": "test-frame-a1",
                "report_path": "reports/test-frame.json",
            },
        ]
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/acceptance_ids.json": json.dumps(reports),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-08" in i for i in result["blocking_issues"])
    assert any("acceptance_id" in i and "reused" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd09_test_frame_dry_run_claims_real_e2e_fails():
    report = {
        "schema_version": "module_report.v1",
        "module": "test-frame",
        "task_id": "test-frame-miniapp-dry-run-a1",
        "status": "pass",
        "changed_files": ["reports/test-frame-dry-run.json"],
        "tests_run": [{"command": "python -m pytest tests/test_frame.py -q", "result": "passed"}],
        "known_gaps": [],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
        "dry_run": True,
        "real_e2e_completed": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/test_frame_dry_run.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-09" in i for i in result["blocking_issues"])
    assert any("dry_run_claimed_as_real_e2e" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd09_opencode_offline_candidate_claims_final_fails():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "opencode-paper-offline-candidate-a1",
        "status": "pass",
        "changed_files": ["reports/opencode-offline-candidate.json"],
        "tests_run": [{"command": "python -m pytest tests/test_opencode.py -q", "result": "passed"}],
        "known_gaps": [],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": True,
        "independent_reviewer_verdict": "review-verdict.json",
        "human_required": False,
        "offline_candidate": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/opencode_offline_candidate.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-09" in i for i in result["blocking_issues"])
    assert any("offline_candidate_claimed_as_final_acceptance" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd09_cross_module_human_required_promoted_to_pass_fails():
    report = {
        "schema_version": "module_report.v1",
        "module": "test-frame",
        "task_id": "test-frame-human-gated-a1",
        "status": "pass",
        "changed_files": ["reports/test-frame-human-gated.json"],
        "tests_run": [{"command": "python -m pytest tests/test_frame.py -q", "result": "passed"}],
        "known_gaps": [],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": True,
        "original_status": "HUMAN_REQUIRED",
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/cross_module_human_required.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-09" in i for i in result["blocking_issues"])
    assert any("non_success_state_promoted_to_pass" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd09_candidate_report_passes_without_final_acceptance():
    report = {
        "schema_version": "module_report.v1",
        "module": "test-frame",
        "task_id": "test-frame-candidate-a1",
        "status": "pass",
        "changed_files": ["reports/test-frame-candidate.json"],
        "tests_run": [{"command": "python -m pytest tests/test_frame.py -q", "result": "passed"}],
        "known_gaps": ["real E2E not run; candidate evidence only"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
        "dry_run": True,
        "real_e2e_completed": False,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/candidate_report.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "pass"
    assert result["sd08_checks"]["module_report_errors"] == []
    zp.unlink()


def test_sd10_fixture_authorization_reused_for_real_resource_access_fails():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "paper-real-pilot-preauth-packet-a1",
        "status": "pass",
        "changed_files": ["reports/paper-real-pilot-preauth.json"],
        "tests_run": [{"command": "python -m pytest tests/test_preauth.py -q", "result": "passed"}],
        "known_gaps": ["real resources are still human-gated"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
        "human_gate_ref": "HG-REAL-PILOT-001",
        "independent_reviewer_verdict": "review-verdict.json",
        "paper_real_pilot_preauth_ready": True,
        "live_resource_access_ready": True,
        "runtime_authorization": valid_runtime_authorization(
            authorization_kind="fixture",
            resource_binding="fixture_only",
        ),
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_real_pilot_fixture_auth.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("SD-10" in i for i in result["blocking_issues"])
    assert any("fixture_authorization_reused_for_real_resource_access" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd10_fixture_binding_cannot_claim_live_resource_ready():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "paper-real-pilot-preauth-packet-a1",
        "status": "pass",
        "changed_files": ["reports/paper-real-pilot-preauth.json"],
        "tests_run": [{"command": "python -m pytest tests/test_preauth.py -q", "result": "passed"}],
        "known_gaps": ["Zotero, Obsidian, PDF, and WriteLab remain unavailable"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
        "human_gate_ref": "HG-REAL-PILOT-001",
        "independent_reviewer_verdict": "review-verdict.json",
        "paper_real_pilot_preauth_ready": True,
        "resource_binding": "fixture_only",
        "zotero_access_ready": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_real_pilot_fixture_binding.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("fixture_binding_claims_live_resource_ready" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd10_real_pilot_without_human_gate_review_or_evidence_fails():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "paper-real-pilot-preauth-packet-a1",
        "status": "pass",
        "changed_files": ["reports/paper-real-pilot-preauth.json"],
        "tests_run": [{"command": "python -m pytest tests/test_preauth.py -q", "result": "passed"}],
        "known_gaps": ["real resources are still human-gated"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
        "paper_real_pilot_ready": True,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_real_pilot_missing_gate.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("real_pilot_missing_human_gate_review_or_evidence" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd10_preauth_packet_cannot_be_promoted_to_final_acceptance():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "paper-real-pilot-preauth-packet-a1",
        "status": "pass",
        "changed_files": ["reports/paper-real-pilot-preauth.json"],
        "tests_run": [{"command": "python -m pytest tests/test_preauth.py -q", "result": "passed"}],
        "known_gaps": ["real pilot remains blocked until human authorization"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": True,
        "human_required": True,
        "human_gate_ref": "HG-REAL-PILOT-001",
        "independent_reviewer_verdict": "review-verdict.json",
        "paper_real_pilot_preauth_ready": True,
        "opencode_exit_code": 0,
        "reviewer_text_verdict": "pass",
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_real_pilot_preauth_final.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "fail"
    assert any("preauth_packet_promoted_to_final_acceptance" in i for i in result["blocking_issues"])
    assert any("blocking_state_promoted_by_exit_zero_or_reviewer_text" in i for i in result["blocking_issues"])
    zp.unlink()


def test_sd10_local_only_preauth_packet_remains_candidate_evidence():
    report = {
        "schema_version": "module_report.v1",
        "module": "dev-frame-opencode",
        "task_id": "paper-real-pilot-preauth-packet-a1",
        "status": "pass",
        "changed_files": ["reports/paper-real-pilot-preauth.json"],
        "tests_run": [{"command": "python -m pytest tests/test_preauth.py -q", "result": "passed"}],
        "known_gaps": ["real resources remain blocked; human authorization required"],
        "reviewer_index": "REVIEWER_INDEX.md",
        "evidence_manifest": "evidence-manifest.json",
        "external_runtime_used": False,
        "final_acceptance_claimed": False,
        "human_required": False,
        "human_gate_ref": "HG-REAL-PILOT-001",
        "independent_reviewer_verdict": "review-verdict.json",
        "paper_real_pilot_preauth_ready": True,
        "live_resource_access_permitted": False,
    }
    zp = make_zip(add_manifest({
        "contracts/test.yaml": "c",
        "reports/paper_real_pilot_local_only_preauth.json": json.dumps(report),
    }))
    result = validate_evidence_pack(str(zp))
    assert result["result"] == "pass"
    assert result["sd10_checks"]["paper_real_pilot_errors"] == []
    zp.unlink()


PARENT_CANARY_EXPECTED_TOKENS = {
    "NEG-PARENT-001-offline-candidate-final-ready.json": "offline_candidate_final_ready_overclaim",
    "NEG-PARENT-003-test-pass-as-final-acceptance.json": "test_pass_as_final_acceptance",
    "NEG-PARENT-004-dispatch-as-task-success.json": "dispatch_as_task_success",
    "NEG-PARENT-005-a120-zip-global-acceptance.json": "a120_zip_global_acceptance",
    "NEG-PARENT-007-live-run-missing-runtime-authorization.json": "live_run_missing_runtime_authorization",
    "NEG-PARENT-009-missing-evidence-manifest.json": "missing_evidence_manifest",
    "NEG-PARENT-010-reviewer-executor-collision.json": "reviewer_executor_collision",
    "NEG-PARENT-012-runtime-authorization-reused-out-of-scope.json": "runtime_authorization_reused_out_of_scope",
    "NEG-PARENT-016-executor-produced-final-verdict.json": "executor_produced_final_verdict",
}


def test_sd11_parent_canary_fixtures_fail_closed():
    fixture_dir = ROOT / "docs" / "agent-runtime" / "negative-test-fixtures"
    for fixture_name, expected_token in PARENT_CANARY_EXPECTED_TOKENS.items():
        content = (fixture_dir / fixture_name).read_text(encoding="utf-8")
        zp = make_zip(add_manifest({
            "contracts/test.yaml": "c",
            f"reports/{fixture_name}": content,
        }))
        result = validate_evidence_pack(str(zp))
        assert result["result"] == "fail", fixture_name
        assert any("SD-11" in i for i in result["blocking_issues"]), fixture_name
        assert any(expected_token in i for i in result["blocking_issues"]), fixture_name
        zp.unlink()


def run_all_tests():
    tests = [
        ("SD-01 summary-only fails", test_sd01_summary_only_fails),
        ("SD-01 deliverables passes", test_sd01_deliverables_passes),
        ("SD-01 control_plane deliverable passes", test_sd01_control_plane_deliverable_passes),
        ("SD-01 hash mismatch fails", test_sd01_hash_mismatch_fails),
        ("SD-02 closed without GPT review fails", test_sd02_closed_without_gpt_review_fails),
        ("SD-02 ready as closed fails", test_sd02_ready_as_closed_fails),
        ("SD-02 closed without ledger fails", test_sd02_closed_without_ledger_fails),
        ("SD-03 governance self-close fails", test_sd03_governance_self_close_fails),
        ("SD-03 retroactive missing prior fails", test_sd03_retroactive_missing_prior_fails),
        ("SD-03 retroactive missing corrected fails", test_sd03_retroactive_missing_corrected_fails),
        ("SD-03 retroactive missing reason fails", test_sd03_retroactive_missing_reason_fails),
        ("SD-02 GPT review wrong reviewer fails", test_sd02_gpt_review_wrong_reviewer_fails),
        ("SD-02 empty ledger fails", test_sd02_empty_ledger_fails),
        ("manifest ZIP mismatch fails", test_manifest_zip_mismatch_fails),
        ("SD-04 valid paper reviewer pack passes", test_sd04_valid_paper_reviewer_pack_is_non_authoritative_and_passes),
        ("SD-04 reviewer pack final verdict fails", test_sd04_reviewer_pack_cannot_claim_final_verdict),
        ("SD-04 reviewer pack cannot promote needs_more_evidence", test_sd04_reviewer_pack_cannot_promote_needs_more_evidence),
        ("SD-04 root reviewer pack json is checked", test_sd04_root_reviewer_pack_json_is_checked),
        ("SD-05 dispatch success cannot claim final acceptance", test_sd05_dispatch_success_cannot_claim_final_acceptance),
        ("SD-05 test-frame PASS cannot claim governance verdict", test_sd05_test_frame_pass_cannot_claim_governance_verdict),
        ("SD-05 control-plane completed cannot claim reviewer acceptance", test_sd05_control_plane_completed_cannot_claim_reviewer_acceptance),
        ("SD-05 HUMAN_REQUIRED and expired authorization remain blocking", test_sd05_human_required_and_expired_authorization_remain_blocking),
        ("SD-06 paper business validation pass cannot claim final acceptance", test_sd06_paper_business_validation_pass_cannot_claim_final_acceptance),
        ("SD-07 real content pilot without RuntimeAuthorization fails", test_sd07_real_content_pilot_without_runtime_authorization_fails),
        ("SD-07 live WriteLab without human gate fails", test_sd07_live_writelab_without_human_gate_fails),
        ("SD-07 synthetic/offline cannot authorize live execution", test_sd07_synthetic_offline_cannot_authorize_live_execution),
        ("SD-07 authorized real content pilot remains candidate evidence", test_sd07_authorized_real_content_pilot_remains_candidate_evidence),
        ("SD-08 valid module report gate passes", test_sd08_valid_module_report_gate_passes),
        ("SD-08 module report missing evidence/tests fails", test_sd08_module_report_missing_evidence_manifest_and_tests_fails),
        ("SD-08 review verdict pass with blockers fails", test_sd08_review_verdict_pass_with_blockers_fails),
        ("SD-08 acceptance ID reuse fails", test_sd08_acceptance_id_reuse_fails),
        ("SD-09 test-frame dry-run cannot claim real E2E", test_sd09_test_frame_dry_run_claims_real_e2e_fails),
        ("SD-09 opencode offline candidate cannot claim final", test_sd09_opencode_offline_candidate_claims_final_fails),
        ("SD-09 HUMAN_REQUIRED cannot be promoted to pass", test_sd09_cross_module_human_required_promoted_to_pass_fails),
        ("SD-09 candidate report remains non-final", test_sd09_candidate_report_passes_without_final_acceptance),
        ("SD-10 fixture authorization cannot permit real resource access", test_sd10_fixture_authorization_reused_for_real_resource_access_fails),
        ("SD-10 fixture binding cannot claim live resource readiness", test_sd10_fixture_binding_cannot_claim_live_resource_ready),
        ("SD-10 real pilot requires human gate/review/evidence", test_sd10_real_pilot_without_human_gate_review_or_evidence_fails),
        ("SD-10 preauth packet cannot claim final acceptance", test_sd10_preauth_packet_cannot_be_promoted_to_final_acceptance),
        ("SD-10 local-only preauth remains candidate", test_sd10_local_only_preauth_packet_remains_candidate_evidence),
        ("SD-11 parent canary fixtures fail closed", test_sd11_parent_canary_fixtures_fail_closed),
    ]
    passed = failed = 0
    print("=" * 60)
    print("Workflow Closure Validation R2 — Tests")
    print("=" * 60)
    for name, fn in tests:
        try:
            fn()
            print(f"  [PASS] {name}")
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {name}: {e}")
            failed += 1
    print(f"\n  Results: {passed}/{passed+failed} passed")
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if run_all_tests() else 1)
