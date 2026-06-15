# TaskSpec: agent-acceptance-paper-real-pilot-rules-a1

**ID**: agent-acceptance-paper-real-pilot-rules-a1
**Priority**: P1
**Status**: ready
**Type**: validation_rule_delta

## Intent

Add local, reviewable, fail-closed `agent-acceptance` rules for paper real-pilot
preauthorization packets. The upstream `dev-frame-opencode`
`PAPER_REAL_PILOT_PREAUTH_PACKET_A1` result is a preauthorization packet only:
it is not real pilot readiness, final acceptance, or permission to connect real
Zotero, Obsidian, PDF, full text, private RAG, live WriteLab, browser/CDP, cloud,
or other external resources.

## Goal

Implement the smallest useful rule delta to reject reports that promote paper
real-pilot preauthorization, dry-run, fixture authorization, reviewer-pack,
audit/report/test output, or offline/synthetic candidate evidence into real
resource access or final governance acceptance.

gate_0:
  triggered: true
  trigger_reason: "dev-frame-opencode produced a paper real-pilot preauthorization packet that must remain local-only and human-gated before real resources."
  inventory_evidence:
    queried_sources:
      - tasks/paper-real-content-runtime-authorization-boundary-a1.md
      - tasks/agent-acceptance-cross-module-intake-smoke-a1.md
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/README.md
    matched_capabilities:
      - workflow-closure-validation
      - runtime-authorization-boundary
      - cross-module-report-gate
      - final-verdict-boundary
      - negative-acceptance-fixtures
    compared_against_request:
      - fixture authorization cannot permit real resource access
      - preauthorization packet cannot become real pilot readiness
      - live Zotero/Obsidian/PDF/WriteLab/private RAG/cloud access remains blocked without fresh RuntimeAuthorization and human gate
      - reviewer pack, report, audit, and test outputs are not final verdicts
      - human_required, blocked, and failed states cannot be promoted by exit 0 or reviewer text
  rules_checked: [core-001, core-005, core-007, core-008, review-001, review-003, sec-001]
  lessons_checked:
    - No fake green: preauth/dry-run/fixture/offline evidence cannot become real pilot success.
    - Real resources require fresh human-gated RuntimeAuthorization.
    - Reviewer/report/audit/test evidence is supporting evidence, not final acceptance.
  sufficiency_decision: existing_partial
  decision: build_delta
  delta_justification: "Existing SD-07 and SD-09 checks cover generic runtime/offline boundaries; this task adds paper real-pilot preauthorization-specific fixtures and blocking tokens."

conflict_registry:
  read_set:
    - tasks/paper-real-content-runtime-authorization-boundary-a1.md
    - tasks/agent-acceptance-cross-module-intake-smoke-a1.md
    - scripts/validate_workflow_closure.py
    - tests/test_workflow_closure_validation.py
    - docs/agent-runtime/negative-acceptance-tests.md
    - docs/agent-runtime/negative-test-fixtures/
  write_set:
    - .ai/current-task.yaml
    - tasks/agent-acceptance-paper-real-pilot-rules-a1.md
    - scripts/validate_workflow_closure.py
    - tests/test_workflow_closure_validation.py
    - docs/agent-runtime/negative-acceptance-tests.md
    - docs/agent-runtime/negative-test-fixtures/README.md
    - docs/agent-runtime/negative-test-fixtures/NEG-053-*
    - docs/agent-runtime/negative-test-fixtures/NEG-054-*
    - docs/agent-runtime/negative-test-fixtures/NEG-055-*
    - docs/agent-runtime/negative-test-fixtures/NEG-056-*
    - _evidence/agent-acceptance-paper-real-pilot-rules-a1/**
    - _reports/agent-acceptance-paper-real-pilot-rules-a1/**
  protected_files_touched: true
  protected_file_justification: "This task updates agent-acceptance governance validator/test/fixture/report files only."
  conflict_level: high

## Forbidden

- No edits to `_archive/**`.
- No parent repository pin changes.
- No edits to `dev-frame-opencode`, `test-frame`, or other module repositories.
- No OpenCode dispatch, daemon dispatch, live runtime, Zotero, Obsidian, PDF,
  full text, private RAG, browser/CDP, cloud, WriteLab, or real paper text.
- No conversion of preauthorization packet readiness, fixture authorization,
  dry-run, reviewer pack, report/audit/test output, offline/synthetic candidate,
  `HUMAN_REQUIRED`, `BLOCKED`, or `FAILED` into final acceptance, real pilot
  readiness, or real resource access permission.
- No package installation, dependency upgrade, hook registration, MCP config
  mutation, push, reset, clean, stash, force checkout, or destructive git.

**Acceptance Gates**:

1. Existing SD-04 through SD-09 workflow closure checks remain passing.
2. New negative fixtures reject fixture RuntimeAuthorization reused for real
   resource access.
3. New negative fixtures reject `authorization_kind=fixture` or
   `resource_binding=fixture_only` while claiming live Zotero/Obsidian/PDF/
   WriteLab/private RAG readiness.
4. New negative fixtures reject `live_resource_access_permitted=false` while
   claiming real pilot readiness or execution.
5. New negative fixtures reject missing human gate, reviewer verdict, or
   EvidenceManifest when final acceptance or real pilot readiness is claimed.
6. New negative fixtures reject reviewer-pack/report/audit/test/offline candidate
   evidence promoted to final governance acceptance.
7. No `_archive/**`, parent pin, external module path, or live resource path is
   modified or executed.

## Expected Verification

- `python scripts\qoderwork_task_runner.py start --task-id agent-acceptance-paper-real-pilot-rules-a1`
- `python -m py_compile scripts\validate_workflow_closure.py tests\test_workflow_closure_validation.py`
- `python -m pytest tests\test_workflow_closure_validation.py -q`
- JSON parse checks for schemas and `NEG-05*.json` fixtures.
- Production validator raw outputs for the new NEG fixtures.
- `git diff --check`
- `powershell -ExecutionPolicy Bypass -File scripts\sadp-audit.ps1`
- `python scripts\qoderwork_task_runner.py finish --task-id agent-acceptance-paper-real-pilot-rules-a1`

## Expected Output

Focused paper real-pilot rule/fixture/test changes plus:

- `_evidence/agent-acceptance-paper-real-pilot-rules-a1/EXECUTION_REPORT.md`
- `_evidence/agent-acceptance-paper-real-pilot-rules-a1/REVIEWER_INDEX.md`
- `_evidence/agent-acceptance-paper-real-pilot-rules-a1/verification.md`
- `_reports/agent-acceptance-paper-real-pilot-rules-a1/execution-report.md`
- ZIP evidence containing diff, git show, diff stat, changed-file snapshots,
  runner/edit-check/test/production-validator/audit outputs, and fixture copies.

## Rollback

If runner start, edit-check, production validator, or verification fails, stop and
report `GPT_REQUESTED_REWORK`, `RUNTIME_AUTHORIZATION_REQUIRED`, or the more
specific local-loop status. Revert only this task's tracked diff if explicitly
authorized; do not clean/reset unrelated files or delete local evidence.

## Report To

Upload the ZIP evidence to the bound `agent-acceptance` GPT reviewer through
`/bindChrome`. Ask whether `AGENT_ACCEPTANCE_PAPER_REAL_PILOT_RULES_READY` is
accepted and whether control should return to `dev-frame-opencode` for a
local-only next step, or whether main control/runtime authorization is required.
