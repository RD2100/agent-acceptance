# TaskSpec: devframe-final-verdict-boundary-a1 - Final Verdict Boundary Expansion

- **ID**: devframe-final-verdict-boundary-a1
- **Batch**: devframe-system-integration
- **Risk**: high
- **Priority**: P0
- **Goal**: Extend workflow closure validation so dispatch, test-frame, and control-plane evidence cannot be promoted into task success, reviewer acceptance, governance acceptance, or final verdict.
- **Context**: Paper reviewer-pack final verdict promotion is already guarded. The remaining integration risk is that non-authoritative execution evidence from dispatch, test-frame, or control-plane can be summarized as PASS and misread as final acceptance. This task is limited to validator/test/fixture guidance and must preserve HUMAN_REQUIRED as blocking.

- **Allowed Files**:
  - tasks/devframe-final-verdict-boundary-a1.md
  - .ai/current-task.yaml
  - scripts/validate_workflow_closure.py
  - tests/test_workflow_closure_validation.py
  - docs/agent-runtime/negative-acceptance-tests.md
  - docs/agent-runtime/negative-test-fixtures/README.md
  - docs/agent-runtime/negative-test-fixtures/NEG-039-dispatch-success-promoted-final.json
  - docs/agent-runtime/negative-test-fixtures/NEG-040-test-frame-pass-promoted-final.json
  - docs/agent-runtime/negative-test-fixtures/NEG-041-control-plane-dispatch-completed-promoted-final.json
  - docs/agent-runtime/negative-test-fixtures/NEG-042-human-required-expired-authorization-promoted-success.json
  - _evidence/devframe-final-verdict-boundary-a1/**
  - _evidence/DEVFRAME-FINAL-VERDICT-BOUNDARY-A1/**
  - _reports/devframe-final-verdict-boundary-a1/**

- **Forbidden**:
  - No edits to `_archive/**`, historical `_evidence/**`, historical `_reports/**`, or legacy final verdict artifacts.
  - No live refresh, smoke suite, runtime execution, opencode dispatch, paper workflow, CDP, ChatGPT, browser automation, or cloud service.
  - No conversion of `HUMAN_REQUIRED`, `BLOCKED`, `FAILED`, stale authorization, summary PASS, dispatch success, test-frame PASS, or control-plane completion into final success.
  - No push, reset, clean, stash, force checkout, package installation, MCP config mutation, or hook registration.

- **Gate 0 Ledger**:
  ```yaml
  gate_0:
    triggered: true
    trigger_reason: "P0 fake-green risk at final verdict boundary across dispatch/test-frame/control-plane evidence"
    inventory_evidence:
      queried_sources:
        - scripts/validate_workflow_closure.py
        - tests/test_workflow_closure_validation.py
        - docs/agent-runtime/negative-acceptance-tests.md
        - docs/agent-runtime/devframe-system-path-gate0-contract.md
      matched_capabilities:
        - workflow-closure-validation
        - final-verdict-boundary
        - negative-acceptance-fixtures
      compared_against_request:
        - "dispatch/submission success is not task success"
        - "test-frame PASS summary is not governance final verdict"
        - "control-plane dispatch/lease completion is not reviewer acceptance"
        - "expired RuntimeAuthorization and HUMAN_REQUIRED remain blocking"
    rules_checked: [core-007, review-001, review-002, review-003]
    lessons_checked: [LL-no-fake-green, LL-independent-review-evidence]
    sufficiency_decision: existing_partial
    decision: build_delta
    delta_justification: "Existing SD-04 paper archive boundary needs extension to dispatch/test-frame/control-plane evidence classes."
  ```

- **Conflict Registry**:
  ```yaml
  conflict_registry:
    read_set:
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/
      - docs/agent-runtime/devframe-system-path-gate0-contract.md
    write_set:
      - tasks/devframe-final-verdict-boundary-a1.md
      - .ai/current-task.yaml
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/README.md
      - docs/agent-runtime/negative-test-fixtures/NEG-039-dispatch-success-promoted-final.json
      - docs/agent-runtime/negative-test-fixtures/NEG-040-test-frame-pass-promoted-final.json
      - docs/agent-runtime/negative-test-fixtures/NEG-041-control-plane-dispatch-completed-promoted-final.json
      - docs/agent-runtime/negative-test-fixtures/NEG-042-human-required-expired-authorization-promoted-success.json
      - _evidence/devframe-final-verdict-boundary-a1/**
      - _evidence/DEVFRAME-FINAL-VERDICT-BOUNDARY-A1/**
      - _reports/devframe-final-verdict-boundary-a1/**
    protected_files_touched: true
    conflict_level: high
  ```

- **Acceptance Gates**:
  1. `dispatch_success`, `submission_success`, `opencode_exit_0`, or similar execution evidence cannot satisfy final acceptance.
  2. `test_frame_pass`, `test_summary_pass`, or verification evidence cannot satisfy governance final verdict.
  3. `control_plane_dispatched`, `lease_completed`, or `dispatch_completed` cannot satisfy reviewer acceptance.
  4. `HUMAN_REQUIRED`, expired authorization, stale authorization, missing reviewer artifact, or blocked gate remains blocking.
  5. New tests reproduce the original promotion paths and fail closed.
  6. Existing paper reviewer-pack final verdict boundary tests remain passing.
  7. No `_archive/**` path is modified.

- **Expected Output**: Focused validator/test/fixture changes, narrow test output, Reviewer Index, and an ExecutionReport showing no external runtime was executed.
- **Rollback**: Revert only this task's tracked diff; do not clean/reset unrelated files or historical evidence.
- **Report To**: devframe-system coordinating Codex thread.
