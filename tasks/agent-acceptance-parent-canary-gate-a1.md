# TaskSpec: agent-acceptance-parent-canary-gate-a1

**ID**: agent-acceptance-parent-canary-gate-a1
**Priority**: P1
**Status**: ready
**Type**: validation_rule_delta

## Intent

Consume selected `devframe-system` parent canary fixtures and add the smallest
`agent-acceptance` validator/test coverage needed to reject final-ready,
pin-ready, runtime-authorization, reviewer-collision, and evidence-manifest
overclaims.

Parent TaskSpec:
`D:\devframe-system\integration\task-specs\TS-AGENT-ACCEPTANCE-PARENT-CANARY-GATE-A1.md`

## Goal

Reject the selected parent canary fixtures locally without running any real
runtime or touching parent submodule pins/locks.

gate_0:
  triggered: true
  trigger_reason: "Parent repository dispatched selected parent canary fixtures to agent-acceptance for local fail-closed validator coverage."
  inventory_evidence:
    queried_sources:
      - D:\devframe-system\integration\task-specs\TS-AGENT-ACCEPTANCE-PARENT-CANARY-GATE-A1.md
      - D:\devframe-system\integration\fixtures\parent-canary\
      - D:\devframe-system\schemas\agent-runtime\runtime-authorization.schema.json
      - D:\devframe-system\schemas\agent-runtime\failure-record.schema.json
      - D:\devframe-system\schemas\agent-runtime\final-verdict.schema.json
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-test-fixtures/
    matched_capabilities:
      - workflow-closure-validation
      - runtime-authorization-boundary
      - final-verdict-boundary
      - reviewer-verdict-contract
      - evidence-manifest-boundary
      - negative-acceptance-fixtures
  sufficiency_decision: existing_partial
  decision: build_delta

conflict_registry:
  read_set:
    - D:\devframe-system\integration\task-specs\TS-AGENT-ACCEPTANCE-PARENT-CANARY-GATE-A1.md
    - D:\devframe-system\integration\fixtures\parent-canary\
    - D:\devframe-system\schemas\agent-runtime\runtime-authorization.schema.json
    - D:\devframe-system\schemas\agent-runtime\failure-record.schema.json
    - D:\devframe-system\schemas\agent-runtime\final-verdict.schema.json
    - scripts/validate_workflow_closure.py
    - tests/test_workflow_closure_validation.py
    - docs/agent-runtime/negative-acceptance-tests.md
    - docs/agent-runtime/negative-test-fixtures/
  write_set:
    - .ai/current-task.yaml
    - tasks/agent-acceptance-parent-canary-gate-a1.md
    - scripts/validate_workflow_closure.py
    - tests/test_workflow_closure_validation.py
    - docs/agent-runtime/negative-acceptance-tests.md
    - docs/agent-runtime/negative-test-fixtures/README.md
    - docs/agent-runtime/negative-test-fixtures/NEG-PARENT-*
    - _evidence/agent-acceptance-parent-canary-gate-a1/**
    - _reports/agent-acceptance-parent-canary-gate-a1/**
  protected_files_touched: true
  protected_file_justification: "This task updates local agent-acceptance governance validator/test/fixture/report files only."
  conflict_level: high

## Forbidden

- No edits to `_archive/**`.
- No parent repository lock or submodule pin updates.
- No edits to `dev-frame-opencode`, `test-frame`, or other module repositories.
- No real paper content.
- No live Zotero, Obsidian, RAG, WriteLab, MiniApp, browser/CDP, cloud, or
  external runtime.
- No package install, push, reset, clean, stash, force checkout, destructive git,
  or MCP config mutation.
- Do not convert `blocked`, `failed`, or `HUMAN_REQUIRED` into pass.
- Do not claim final readiness.

**Acceptance Gates**:

1. Selected parent canary fixtures return `fail` from the production validator.
2. Offline candidate `final_ready` is rejected.
3. Test pass / dispatch / A120 ZIP review cannot become final/global acceptance.
4. Live resource access without RuntimeAuthorization is rejected.
5. Missing EvidenceManifest is rejected.
6. Reviewer/executor collision is rejected.
7. RuntimeAuthorization reuse outside runtime/data scope is rejected.
8. Executor-produced FinalVerdict is rejected.
9. No parent lock, parent pin, external module, or live runtime path is modified or executed.

## Expected Verification

- `python scripts\qoderwork_task_runner.py start --task-id agent-acceptance-parent-canary-gate-a1`
- `python -m py_compile scripts\validate_workflow_closure.py tests\test_workflow_closure_validation.py`
- `python -m pytest tests\test_workflow_closure_validation.py -q`
- JSON parse checks for `NEG-PARENT-*.json` fixture copies.
- Production validator raw outputs for selected parent canary fixtures.
- `git diff --check`
- `powershell -ExecutionPolicy Bypass -File scripts\sadp-audit.ps1`
- `python scripts\qoderwork_task_runner.py finish --task-id agent-acceptance-parent-canary-gate-a1`

## Expected Output

- `_evidence/agent-acceptance-parent-canary-gate-a1/EXECUTION_REPORT.md`
- `_evidence/agent-acceptance-parent-canary-gate-a1/REVIEWER_INDEX.md`
- `_reports/agent-acceptance-parent-canary-gate-a1/execution-report.md`

## Rollback

If runner start, edit-check, production validator, or verification fails, stop
and report `BLOCKED`. Do not clean/reset unrelated files.
