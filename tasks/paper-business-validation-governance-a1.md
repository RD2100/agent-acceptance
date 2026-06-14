# TaskSpec: paper-business-validation-governance-a1 - Paper Business Validation Boundary

- **ID**: paper-business-validation-governance-a1
- **Batch**: devframe-system-integration
- **Risk**: high
- **Priority**: P0
- **Goal**: Extend workflow closure validation so Paper Function Business Capability Validation evidence cannot be promoted into governance final acceptance.
- **Context**: Security Preflight P1 has passed with boundary. The next phase may produce synthetic/offline Paper Function Business Capability Validation reports. Those reports are business capability candidate evidence only; they must not claim task success, governance acceptance, or final verdict authority.

- **Allowed Files**:
  - tasks/paper-business-validation-governance-a1.md
  - .ai/current-task.yaml
  - scripts/validate_workflow_closure.py
  - tests/test_workflow_closure_validation.py
  - docs/agent-runtime/negative-acceptance-tests.md
  - docs/agent-runtime/negative-test-fixtures/README.md
  - docs/agent-runtime/negative-test-fixtures/NEG-043-paper-business-validation-pass-promoted-final.json
  - _evidence/paper-business-validation-governance-a1/**
  - _evidence/PAPER-BUSINESS-VALIDATION-GOVERNANCE-A1/**
  - _reports/paper-business-validation-governance-a1/**

- **Forbidden**:
  - No edits to `_archive/**`, historical `_evidence/**`, historical `_reports/**`, or legacy verdict artifacts.
  - No live refresh, smoke suite, runtime execution, opencode dispatch, paper workflow execution, CDP, ChatGPT, browser automation, WriteLab, cloud service, or external runtime.
  - No conversion of Paper Business Capability Validation PASS, business report PASS, journey PASS, report generation, audit ZIP verification, reviewer-pack generation, test summary, dispatch success, or `HUMAN_REQUIRED/BLOCKED/FAILED` into final governance acceptance.
  - No push, reset, clean, stash, force checkout, package installation, MCP config mutation, hook registration, or destructive git.

- **Gate 0 Ledger**:
  ```yaml
  gate_0:
    triggered: true
    trigger_reason: "P0 fake-green risk: paper business validation report promoted to final governance acceptance"
    inventory_evidence:
      queried_sources:
        - scripts/validate_workflow_closure.py
        - tests/test_workflow_closure_validation.py
        - docs/agent-runtime/negative-acceptance-tests.md
        - docs/agent-runtime/negative-test-fixtures/
      matched_capabilities:
        - workflow-closure-validation
        - final-verdict-boundary
        - negative-acceptance-fixtures
      compared_against_request:
        - "Paper Function Business Capability Validation is candidate evidence"
        - "business_validation_pass is not final acceptance"
        - "synthetic/offline evidence is not live paper acceptance"
        - "real paper content and live WriteLab require fresh RuntimeAuthorization"
    rules_checked: [core-007, review-001, review-002, review-003]
    lessons_checked: [LL-no-fake-green, LL-independent-review-evidence]
    sufficiency_decision: existing_partial
    decision: build_delta
    delta_justification: "Existing SD-04/SD-05 boundaries do not explicitly cover Paper Business Capability Validation reports."
  ```

- **Conflict Registry**:
  ```yaml
  conflict_registry:
    read_set:
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/
    write_set:
      - tasks/paper-business-validation-governance-a1.md
      - .ai/current-task.yaml
      - scripts/validate_workflow_closure.py
      - tests/test_workflow_closure_validation.py
      - docs/agent-runtime/negative-acceptance-tests.md
      - docs/agent-runtime/negative-test-fixtures/README.md
      - docs/agent-runtime/negative-test-fixtures/NEG-043-paper-business-validation-pass-promoted-final.json
      - _evidence/paper-business-validation-governance-a1/**
      - _evidence/PAPER-BUSINESS-VALIDATION-GOVERNANCE-A1/**
      - _reports/paper-business-validation-governance-a1/**
    protected_files_touched: true
    conflict_level: high
  ```

- **Acceptance Gates**:
  1. `business_validation_pass`, `paper_business_validation_pass`, `journey_validation_pass`, or equivalent business capability validation status cannot satisfy final acceptance.
  2. Synthetic/offline validation evidence cannot be promoted to live paper acceptance.
  3. `report`, `audit`, `verify`, `checkpoint`, `verify-chain`, reviewer-pack, ZIP, or test summary pass cannot claim governance final verdict.
  4. `HUMAN_REQUIRED`, `BLOCKED`, `FAILED`, expired authorization, missing reviewer artifact, or real-content/live-flow request remains blocking.
  5. A new negative fixture reproduces the business-validation-pass promotion path and fails closed.
  6. Existing SD-04 and SD-05 final-verdict boundary tests remain passing.
  7. No `_archive/**` path is modified.

- **Expected Output**: Focused validator/test/fixture changes, narrow test output, Reviewer Index, and an ExecutionReport showing no external runtime was executed.
- **Rollback**: Revert only this task's tracked diff; do not clean/reset unrelated files or historical evidence.
- **Report To**: devframe-system coordinating Codex thread.
