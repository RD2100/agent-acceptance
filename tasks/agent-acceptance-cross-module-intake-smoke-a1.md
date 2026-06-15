# TaskSpec: agent-acceptance-cross-module-intake-smoke-a1

**ID**: agent-acceptance-cross-module-intake-smoke-a1
**Priority**: P1
**Status**: ready
**Type**: validation_rule_delta

## Intent

Add a minimal cross-module intake smoke layer on top of the accepted
`agent-acceptance-minimal-rule-center-a1` work. This task verifies that the
agent-acceptance minimal rule center can recognize representative fake-green
risks in reports shaped like `test-frame` and `dev-frame-opencode` outputs.

This is not a platform expansion and does not require changes in other
repositories. The task only changes `agent-acceptance` fixtures, validator
logic, tests, and evidence.

## Goal

Implement the smallest useful cross-module intake smoke delta for:

1. Rejecting `test-frame` dry-run reports that claim real E2E completion.
2. Rejecting `dev-frame-opencode` offline/synthetic candidates that claim final
   acceptance.
3. Rejecting reports that promote `HUMAN_REQUIRED`, `BLOCKED`, or `FAILED` into
   `PASS`.
4. Preserving the RuntimeAuthorization boundary for real-content or live-runtime
   report shapes.
5. Allowing a well-formed candidate report through the basic gate without
   treating it as final acceptance.

gate_0:
  triggered: true
  trigger_reason: "minimal rule center was accepted by module GPT; next local-loop step is a minimal cross-module report intake smoke."
  inventory_evidence:
    queried_sources:
      - tasks/agent-acceptance-minimal-rule-center-a1.md
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/README.md
      - schemas/agent-runtime/review.schema.json
      - schemas/agent-runtime/gate-result.schema.json
    matched_capabilities:
      - workflow-closure-validation
      - cross-module-report-gate
      - negative-acceptance-fixtures
      - runtime-authorization-boundary
      - reviewer-verdict-contract
    compared_against_request:
      - test-frame dry-run must not claim real E2E
      - dev-frame-opencode offline candidate must not claim final acceptance
      - HUMAN_REQUIRED, BLOCKED, and FAILED must not become PASS
      - real-content or live-runtime report shapes remain authorization-gated
      - candidate reports can pass only as non-final candidate evidence
  rules_checked: [core-001, core-005, core-007, core-008, review-001, review-003, security-001]
  lessons_checked:
    - No fake green: BLOCKED, FAILED, and HUMAN_REQUIRED cannot become PASS.
    - Offline/synthetic candidate evidence cannot become final acceptance.
    - RuntimeAuthorization is required before real-content or live execution.
  sufficiency_decision: existing_partial
  decision: build_delta
  delta_justification: "NEG-047 through NEG-049 prove the shared rule center shape; a small cross-module intake smoke is the next bounded check."

conflict_registry:
  read_set:
    - tasks/agent-acceptance-minimal-rule-center-a1.md
    - scripts/validate_workflow_closure.py
    - tests/test_workflow_closure_validation.py
    - docs/agent-runtime/negative-acceptance-tests.md
    - docs/agent-runtime/negative-test-fixtures/
    - schemas/agent-runtime/review.schema.json
    - schemas/agent-runtime/gate-result.schema.json
  write_set:
    - .ai/current-task.yaml
    - tasks/agent-acceptance-cross-module-intake-smoke-a1.md
    - scripts/validate_workflow_closure.py
    - tests/test_workflow_closure_validation.py
    - docs/agent-runtime/negative-acceptance-tests.md
    - docs/agent-runtime/negative-test-fixtures/README.md
    - docs/agent-runtime/negative-test-fixtures/NEG-050-*
    - docs/agent-runtime/negative-test-fixtures/NEG-051-*
    - docs/agent-runtime/negative-test-fixtures/NEG-052-*
    - _evidence/agent-acceptance-cross-module-intake-smoke-a1/**
    - _reports/agent-acceptance-cross-module-intake-smoke-a1/**
  protected_files_touched: true
  protected_file_justification: "This task intentionally updates governance validator/test/fixture/report files inside agent-acceptance only."
  conflict_level: high

## Forbidden

- No edits to `_archive/**`.
- No parent repository pin changes.
- No edits to `dev-frame-opencode`, `test-frame`, or other module repositories.
- No OpenCode dispatch, MiniApp/browser/CDP/cloud/WriteLab/Zotero/Obsidian/RAG
  runtime, or real paper text.
- No database, ID allocator service, signing service, runtime orchestrator, or
  broad acceptance platform expansion.
- No conversion of dry-run, offline candidate, synthetic evidence,
  `HUMAN_REQUIRED`, `BLOCKED`, or `FAILED` into final acceptance or PASS.
- No claim that cross-module final acceptance or real E2E has completed.
- No package installation, dependency upgrade, hook registration, MCP config
  mutation, push, reset, clean, stash, force checkout, or destructive git.

**Acceptance Gates**:

1. Existing SD-04 through SD-08 workflow closure checks remain passing.
2. `NEG-050-test-frame-dry-run-claims-real-e2e.json` exists, parses as JSON, and
   production validator output blocks the fake real-E2E claim.
3. `NEG-051-dev-frame-opencode-offline-candidate-claims-final.json` exists,
   parses as JSON, and production validator output blocks the offline candidate
   final-acceptance claim.
4. `NEG-052-cross-module-human-required-promoted-to-pass.json` exists, parses as
   JSON, and production validator output blocks non-success state promotion.
5. If a positive candidate smoke is added, it may pass only as candidate
   evidence with `final_acceptance_claimed=false` and `external_runtime_used=false`.
6. No `_archive/**`, parent pin, or external module path is modified.
7. ExecutionReport and Reviewer Index list changed files, critical validator
   paths, tests, production validator outputs, generated artifacts, known gaps,
   and the no-external-runtime/no-final-acceptance statements.

## Expected Verification

- `python scripts\qoderwork_task_runner.py start --task-id agent-acceptance-cross-module-intake-smoke-a1`
- `python -m py_compile scripts\validate_workflow_closure.py tests\test_workflow_closure_validation.py`
- `python -m pytest tests\test_workflow_closure_validation.py -q`
- JSON parse checks for schemas and `NEG-05*.json` fixtures.
- Production validator raw outputs for `NEG-050`, `NEG-051`, and `NEG-052`.
- `git diff --check`
- `powershell -ExecutionPolicy Bypass -File scripts\sadp-audit.ps1`
- `python scripts\qoderwork_task_runner.py finish --task-id agent-acceptance-cross-module-intake-smoke-a1`

## Expected Output

Focused cross-module intake smoke validator/fixture/test changes plus:

- `_evidence/agent-acceptance-cross-module-intake-smoke-a1/EXECUTION_REPORT.md`
- `_evidence/agent-acceptance-cross-module-intake-smoke-a1/REVIEWER_INDEX.md`
- `_evidence/agent-acceptance-cross-module-intake-smoke-a1/verification.md`
- `_reports/agent-acceptance-cross-module-intake-smoke-a1/execution-report.md`
- ZIP evidence containing diff, git show, diff stat, changed-file snapshots,
  runner/edit-check/test/production-validator/audit outputs, and generated
  fixture copies.

## Rollback

If runner start, edit-check, production validator, or verification fails, stop and
report `GPT_REQUESTED_REWORK` or the more specific local-loop status. Revert only
this task's tracked diff if explicitly authorized; do not clean/reset unrelated
files or delete local runtime evidence.

## Report To

Upload the ZIP evidence to the bound `agent-acceptance` GPT reviewer through
`/bindChrome`. Request a verdict among:

- `GPT_VERDICT_ACCEPTED_CONTINUE_NEXT_TASKSPEC`
- `GPT_REQUESTED_REWORK`
- `GPT_REJECTED_BLOCKED`
- `RUNTIME_AUTHORIZATION_REQUIRED`
- `CROSS_MODULE_CONFLICT_NEEDS_MAIN_CONTROL`
- `MILESTONE_READY_FOR_MAIN_CONTROL_PIN`
