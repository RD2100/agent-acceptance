# TaskSpec: agent-acceptance-minimal-rule-center-a1

**ID**: agent-acceptance-minimal-rule-center-a1
**Priority**: P1
**Status**: ready
**Type**: governance_minimal_rule_center

## Intent

Harden `agent-acceptance` as the minimal rule and acceptance center for
`devframe-system`. The task should keep the module focused on machine-verifiable
acceptance boundaries rather than runtime orchestration.

## Goal

Implement the smallest useful rule-center delta for:

1. Standardized acceptance ID management.
2. A unified cross-module report gate shape:
   `ExecutionReport -> EvidenceManifest -> GateResult`.
3. Stable machine-readable reviewer verdict output.
4. RuntimeAuthorization schema/signing boundary documentation or fixture guard,
   without building a live signing service.
5. Acceptance fixture coverage for new module reports from `test-frame`,
   `dev-frame-opencode`, and frozen `devframe-control-plane`.

The output must stay practical: fail closed on fake-green or missing evidence,
but do not add broad orchestration, live runtime dispatch, or product workflow
execution.

gate_0:
  triggered: true
  trigger_reason: "agent-acceptance is being promoted from archive-specific closure checks to the shared minimal rule center for devframe-system submodules."
  inventory_evidence:
    queried_sources:
      - "scripts/validate_workflow_closure.py"
      - "tests/test_workflow_closure_validation.py"
      - "docs/agent-runtime/negative-acceptance-tests.md"
      - "docs/agent-runtime/negative-test-fixtures/"
      - "schemas/agent-runtime/"
      - "tasks/paper-real-content-runtime-authorization-boundary-a1.md"
    matched_capabilities:
      - workflow-closure-validation
      - final-verdict-boundary
      - runtime-authorization-boundary
      - reviewer-verdict-contract
      - negative-acceptance-fixtures
      - cross-module-report-gate
    compared_against_request:
      - "agent-acceptance acts as minimal rule center"
      - "acceptance IDs must avoid manual conflict"
      - "cross-module reports must not self-promote to final acceptance"
      - "review verdicts need stable machine-readable format"
      - "RuntimeAuthorization remains a boundary unless explicitly authorized"
  rules_checked: [core-001, core-005, core-007, review-001, review-002, review-003, sec-001]
  lessons_checked:
    - "No fake green: BLOCKED, FAILED, and HUMAN_REQUIRED cannot become PASS."
    - "Reviewer evidence must remain independent from executor evidence."
    - "RuntimeAuthorization is required before real-content or live execution."
  sufficiency_decision: existing_partial
  decision: build_delta
  delta_justification: "SD-07 boundaries exist for paper workflows, but the shared minimal rule center still needs stable ID/report/verdict fixtures for cross-module use."

conflict_registry:
  read_set:
    - "scripts/validate_workflow_closure.py"
    - "tests/test_workflow_closure_validation.py"
    - "docs/agent-runtime/negative-acceptance-tests.md"
    - "docs/agent-runtime/negative-test-fixtures/"
    - "schemas/agent-runtime/"
    - "tasks/paper-real-content-runtime-authorization-boundary-a1.md"
  write_set:
    - "tasks/agent-acceptance-minimal-rule-center-a1.md"
    - ".ai/current-task.yaml"
    - "scripts/validate_workflow_closure.py"
    - "tests/test_workflow_closure_validation.py"
    - "docs/agent-runtime/negative-acceptance-tests.md"
    - "docs/agent-runtime/negative-test-fixtures/README.md"
    - "docs/agent-runtime/negative-test-fixtures/NEG-047-*"
    - "docs/agent-runtime/negative-test-fixtures/NEG-048-*"
    - "docs/agent-runtime/negative-test-fixtures/NEG-049-*"
    - "schemas/agent-runtime/review.schema.json"
    - "schemas/agent-runtime/gate-result.schema.json"
    - "_evidence/agent-acceptance-minimal-rule-center-a1/**"
    - "_reports/agent-acceptance-minimal-rule-center-a1/**"
  protected_files_touched: true
  protected_file_justification: "Acceptance docs, schemas, fixtures, and closure validator are governance files; this TaskSpec explicitly narrows their allowed use."
  conflict_level: high

## Forbidden

- No edits to `_archive/**`, historical `_evidence/**`, historical `_reports/**`,
  legacy final verdict artifacts, or unrelated project registry files.
- No live runtime execution, control-plane dispatch, OpenCode dispatch, browser
  automation, CDP, ChatGPT, cloud service, WriteLab, Zotero, or real paper text.
- No conversion of dispatch success, test pass, report generation,
  `HUMAN_REQUIRED`, `BLOCKED`, or `FAILED` into final acceptance.
- No package installation, dependency upgrade, hook registration, MCP config
  mutation, push, reset, clean, stash, force checkout, or destructive git.
- No broad refactor of the acceptance framework. Prefer focused fixtures,
  schema/validator deltas, and tests.

**Acceptance Gates**:

  1. Existing SD-04/SD-05/SD-06/SD-07 workflow closure checks remain passing.
  2. New or updated fixtures reject at least one cross-module report that skips `EvidenceManifest` or promotes report/test output to final acceptance.
  3. Reviewer verdict machine output remains parseable and cannot pass with open P0/P1 findings.
  4. RuntimeAuthorization remains fail-closed when missing, expired, unscoped, or synthetic/offline-only.
  5. Acceptance ID handling has a documented or tested deterministic collision guard suitable for near-term use.
  6. No `_archive/**` path is modified.
  7. ExecutionReport includes a Reviewer Index with changed files, critical paths, tests run, generated artifacts, known gaps, and suggested review focus.

## Expected Verification

- `python scripts\qoderwork_task_runner.py start --task-id agent-acceptance-minimal-rule-center-a1`
- `python -m py_compile scripts\validate_workflow_closure.py tests\test_workflow_closure_validation.py`
- `python -m pytest tests\test_workflow_closure_validation.py -q`
- JSON parse checks for any new negative fixtures.
- `git diff --check`
- `python scripts\qoderwork_task_runner.py finish --task-id agent-acceptance-minimal-rule-center-a1`
- `powershell -ExecutionPolicy Bypass -File scripts\sadp-audit.ps1`

## Expected Output

Focused rule-center validator/schema/fixture/test changes, plus an
ExecutionReport proving the work did not run external runtime, live browser,
WriteLab, Zotero, or real paper content.

## Rollback

Revert only this task's tracked diff. Do not clean/reset unrelated files or
delete local runtime evidence.

## Report To

`devframe-system` coordinating Codex thread.
