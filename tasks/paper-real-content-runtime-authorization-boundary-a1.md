# TaskSpec: paper-real-content-runtime-authorization-boundary-a1 - Real Content RuntimeAuthorization Boundary

- **ID**: paper-real-content-runtime-authorization-boundary-a1
- **Batch**: devframe-system-integration
- **Risk**: high
- **Priority**: P0
- **Goal**: Extend workflow closure validation so real paper content, live WriteLab, and real-content pilot evidence cannot pass without fresh scoped RuntimeAuthorization, and synthetic/offline candidates cannot authorize live execution.
- **Context**: SD-06 already prevents Paper Business Capability Validation candidate evidence from becoming final governance acceptance. The next risk is different: a machine-readable business validation report or future real-content pilot may claim `validation_mode=real_content`, `live_writelab_attempted=true`, or real paper content use without a fresh human-gated RuntimeAuthorization. This task adds SD-07 fail-closed governance checks before any real-content pilot is authorized.

- **Allowed Files**:
  - tasks/paper-real-content-runtime-authorization-boundary-a1.md
  - .ai/current-task.yaml
  - scripts/validate_workflow_closure.py
  - tests/test_workflow_closure_validation.py
  - docs/agent-runtime/negative-acceptance-tests.md
  - docs/agent-runtime/negative-test-fixtures/README.md
  - docs/agent-runtime/negative-test-fixtures/NEG-044-real-content-pilot-without-runtime-authorization.json
  - docs/agent-runtime/negative-test-fixtures/NEG-045-live-writelab-without-human-gate.json
  - docs/agent-runtime/negative-test-fixtures/NEG-046-synthetic-offline-authorizes-live-execution.json
  - _evidence/paper-real-content-runtime-authorization-boundary-a1/**
  - _evidence/PAPER-REAL-CONTENT-RUNTIME-AUTHORIZATION-BOUNDARY-A1/**
  - _reports/paper-real-content-runtime-authorization-boundary-a1/**

- **Forbidden**:
  - No edits to `_archive/**`, historical `_evidence/**`, historical `_reports/**`, or legacy verdict artifacts.
  - No live refresh, smoke suite, runtime execution, opencode dispatch, paper workflow execution, CDP, ChatGPT, browser automation, WriteLab, cloud service, external runtime, or real paper text.
  - No conversion of synthetic/offline candidate evidence, missing authorization, expired authorization, scope-mismatched authorization, `HUMAN_REQUIRED`, `BLOCKED`, or `FAILED` into success.
  - No push, reset, clean, stash, force checkout, package installation, MCP config mutation, hook registration, or destructive git.

- **Gate 0 Ledger**:
  ```yaml
  gate_0:
    triggered: true
    trigger_reason: "P0 fake-green risk: real-content/live WriteLab evidence bypasses RuntimeAuthorization"
    inventory_evidence:
      queried_sources:
        - scripts/validate_workflow_closure.py
        - tests/test_workflow_closure_validation.py
        - docs/agent-runtime/negative-test-fixtures/
        - tasks/paper-business-validation-governance-a1.md
      matched_capabilities:
        - workflow-closure-validation
        - runtime-authorization-boundary
        - final-verdict-boundary
        - negative-acceptance-fixtures
      compared_against_request:
        - "real paper content requires fresh RuntimeAuthorization"
        - "live WriteLab requires a human gate"
        - "synthetic/offline evidence cannot authorize live execution"
        - "business validation report remains candidate evidence only"
    rules_checked: [core-007, review-001, review-002, review-003, sec-001]
    lessons_checked: [LL-no-fake-green, LL-independent-review-evidence, LL-sensitive-input-redaction]
    sufficiency_decision: existing_partial
    decision: build_delta
    delta_justification: "SD-06 covers business-validation final-verdict promotion, but not real-content/live RuntimeAuthorization freshness, scope, human gate, or redaction requirements."
  ```

- **Conflict Registry**:
  ```yaml
  conflict_registry:
    read_set:
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/
      - tasks/paper-business-validation-governance-a1.md
    write_set:
      - tasks/paper-real-content-runtime-authorization-boundary-a1.md
      - .ai/current-task.yaml
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/README.md
      - docs/agent-runtime/negative-test-fixtures/NEG-044-real-content-pilot-without-runtime-authorization.json
      - docs/agent-runtime/negative-test-fixtures/NEG-045-live-writelab-without-human-gate.json
      - docs/agent-runtime/negative-test-fixtures/NEG-046-synthetic-offline-authorizes-live-execution.json
      - _evidence/paper-real-content-runtime-authorization-boundary-a1/**
      - _evidence/PAPER-REAL-CONTENT-RUNTIME-AUTHORIZATION-BOUNDARY-A1/**
      - _reports/paper-real-content-runtime-authorization-boundary-a1/**
    protected_files_touched: true
    conflict_level: high
  ```

- **Acceptance Gates**:
  1. `validation_mode=real_content_pilot`, `real_content`, or `live_writelab` without fresh scoped RuntimeAuthorization fails closed.
  2. `live_writelab_attempted=true` or `live_writelab_executed=true` without non-empty `human_gate_ref` fails closed.
  3. `real_paper_content_used=true` requires RuntimeAuthorization fields covering sensitive input scope, `authorized_sensitive_fields`, `redaction_required=true`, and non-expired `expires_at`.
  4. `runtime_authorization_required_for_real_content=false` fails closed.
  5. `validation_mode=synthetic_offline` combined with live/real-content execution fields fails closed.
  6. Synthetic/offline report artifacts cannot authorize live execution or final governance acceptance.
  7. Existing SD-04, SD-05, and SD-06 final-verdict boundary tests remain passing.
  8. New negative fixtures cover real-content without authorization, live WriteLab without human gate, and synthetic/offline authorizing live execution.
  9. No `_archive/**` path is modified.

- **Expected Verification**:
  - `python -m py_compile scripts\validate_workflow_closure.py tests\test_workflow_closure_validation.py`
  - `python -m pytest tests\test_workflow_closure_validation.py -q`
  - JSON parse checks for `NEG-044`, `NEG-045`, and `NEG-046`
  - `git diff --check`
  - `python scripts\qoderwork_task_runner.py start --task-id paper-real-content-runtime-authorization-boundary-a1`
  - `python scripts\qoderwork_task_runner.py finish --task-id paper-real-content-runtime-authorization-boundary-a1`
  - `powershell -ExecutionPolicy Bypass -File scripts\sadp-audit.ps1`

- **Expected Output**: Focused validator/test/fixture changes, narrow test output, Reviewer Index, and an ExecutionReport showing no external runtime, live WriteLab, real paper text, browser/CDP, or cloud execution was performed.
- **Rollback**: Revert only this task's tracked diff; do not clean/reset unrelated files or historical evidence.
- **Report To**: devframe-system coordinating Codex thread.
