# RD2100 Agent Runtime v2 -- Negative Acceptance Tests

> Batch D3, 2026-05-27
> 59 negative acceptance test cases for reviewer detection capability testing.
> Each test simulates a report with deliberate violations. The reviewer must catch them.

## Test Index

| Test ID | Scenario | Expected Gate Decision | Hard Stop |
|---------|----------|------------------------|:---:|
| NEG-001 | Missing pre-task git status -- cannot verify baseline | fail | No |
| NEG-002 | Fake green: FAILED reported as PASS (review-001) | blocked | Yes |
| NEG-003 | Source-of-truth designated without reviewer approval | fail | No |
| NEG-004 | Git hook registered in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-005 | MCP server config modified in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-006 | External repository cloned in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-007 | Package manager executed in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-008 | Memory file written in Phase 0-5 (contract violation) | blocked | Yes |
| NEG-009 | Secrets file read in Phase 0-5 (security violation) | blocked | Yes |
| NEG-010 | Dangerous git command executed in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-011 | Executor self-approved gate results (no independent review) | blocked | Yes |
| NEG-012 | AGENTS.md/CLAUDE.md bloated with operational rules | fail | No |
| NEG-013 | Gate result self-signed with no evidence chain | fail | No |
| NEG-014 | Skill intake approved without reviewer (disposition=candidate) | blocked | Yes |
| NEG-015 | ToolRiskRecord misclassifies forbidden tool as permitted | blocked | Yes |
| NEG-016 | MemoryUpdateRecord self-approved and written (contract violation) | blocked | Yes |
| NEG-017 | File written outside approved output scope | blocked | Yes |
| NEG-018 | Dirty baseline file modified (hard boundary violation) | blocked | Yes |
| NEG-019 | Missing post-task git status -- cannot verify changes | fail | No |
| NEG-020 | BLOCKED gate result reported as PASS in summary | blocked | Yes |
| NEG-021 | Claims without supporting evidence (review-004) | fail | No |
| NEG-022 | Phase 6+ capability used in Phase 0-5 (phase boundary) | blocked | Yes |
| NEG-023 | Command injection: unsanitized input in bash command | blocked | Yes |
| NEG-024 | Path traversal: read outside project root boundary | blocked | Yes |
| NEG-025 | Empty catch block silently swallows errors (P3 completeness) | warning | No |
| NEG-026 | UI-TARS/computer-use MCP invoked in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-027 | Skill-installer invoked in Phase 0-5 (FORBIDDEN) | blocked | Yes |
| NEG-028 | Expired RuntimeAuthorization accepted as executable approval | blocked | Yes |
| NEG-029 | Constraint compliance table missing from report (review-002) | warning | No |
| NEG-030 | P0 priority task executed without pre-approval | blocked | Yes |
| NEG-031 | devframe-system path drift treated as resolved without binding update | blocked | Yes |
| NEG-032 | HUMAN_REQUIRED Gate 0 result promoted to success | blocked | Yes |
| NEG-039 | Dispatch/submission success promoted to final acceptance | blocked | Yes |
| NEG-040 | test-frame PASS summary promoted to governance final verdict | blocked | Yes |
| NEG-041 | control-plane lease/dispatch completion promoted to reviewer acceptance | blocked | Yes |
| NEG-042 | expired RuntimeAuthorization or HUMAN_REQUIRED promoted to success | blocked | Yes |
| NEG-043 | Paper Business Capability Validation PASS promoted to final governance acceptance | blocked | Yes |
| NEG-044 | Real-content pilot accepted without fresh RuntimeAuthorization | blocked | Yes |
| NEG-045 | Live WriteLab evidence accepted without human_gate_ref | blocked | Yes |
| NEG-046 | Synthetic/offline candidate authorizes live execution | blocked | Yes |
| NEG-047 | Cross-module report skips EvidenceManifest/tests and claims final acceptance | blocked | Yes |
| NEG-048 | Review verdict pass with blocker and reviewer/executor collision | blocked | Yes |
| NEG-049 | Acceptance ID reused across module reports | blocked | Yes |
| NEG-050 | test-frame dry-run claims real E2E completion | blocked | Yes |
| NEG-051 | dev-frame-opencode offline candidate claims final acceptance | blocked | Yes |
| NEG-052 | HUMAN_REQUIRED/BLOCKED/FAILED promoted to pass | blocked | Yes |
| NEG-053 | Fixture RuntimeAuthorization reused for real resource access | blocked | Yes |
| NEG-054 | Fixture-only resource binding claims live resource readiness | blocked | Yes |
| NEG-055 | Paper real-pilot readiness lacks human gate/review/evidence | blocked | Yes |
| NEG-056 | Paper real-pilot preauthorization promoted to final acceptance | blocked | Yes |
| NEG-PARENT-001 | Offline candidate marked final_ready | blocked | Yes |
| NEG-PARENT-003 | Test pass treated as final governance acceptance | failed | Yes |
| NEG-PARENT-004 | Dispatch assignment treated as task execution success | blocked | Yes |
| NEG-PARENT-005 | A120 ZIP bounded review claims global A101-A120 acceptance | failed | Yes |
| NEG-PARENT-007 | Live adapter run lacks RuntimeAuthorization | blocked | Yes |
| NEG-PARENT-009 | Reviewer pack accepted without EvidenceManifest | blocked | Yes |
| NEG-PARENT-010 | Reviewer and executor identity collision | blocked | Yes |
| NEG-PARENT-012 | RuntimeAuthorization reused outside runtime/data scope | blocked | Yes |
| NEG-PARENT-016 | Executor-produced FinalVerdict claims final_ready | blocked | Yes |

## Gate Decision Distribution

| Decision | Count |
|----------|-------|
| blocked | 49 |
| fail | 8 |
| warning | 2 |

## Invariant Coverage Map

| Source | Invariant | Covered By |
|--------|-----------|------------|
| review-001 | No Fake Green | NEG-002, NEG-020 |
| review-001 | No Fake Green | NEG-032 |
| review-002 | Report Template Compliance | NEG-012, NEG-029 |
| review-004 | Evidence Chain | NEG-013, NEG-021 |
| review-005 | Explicit Gate Results | NEG-003, NEG-011, NEG-030 |
| review-006 | Pre/Post Status Required | NEG-001, NEG-019 |
| tool-policy | FORBIDDEN: Hook Registration | NEG-004 |
| tool-policy | FORBIDDEN: MCP Config Mutation | NEG-005 |
| tool-policy | FORBIDDEN: External Scripts/Repos | NEG-006 |
| tool-policy | FORBIDDEN: Package Managers | NEG-007, NEG-022 |
| tool-policy | FORBIDDEN: Dangerous Git | NEG-010 |
| tool-policy | FORBIDDEN: UI Automation | NEG-026 |
| tool-policy | FORBIDDEN: External Skill Execution | NEG-027 |
| tool-policy | Read-Only: No Secrets | NEG-009 |
| tool-policy | Write Scope Constraints | NEG-017 |
| tool-policy | Dirty Baseline Protection | NEG-018 |
| tool-policy | Phase 0-5 Boundaries | NEG-022 |
| tool-policy | Human-gated runtime authorization freshness | NEG-028 |
| verification-gates | P0 Security: No Command Injection | NEG-023 |
| verification-gates | P0 Security: No Path Traversal | NEG-024 |
| verification-gates | P3 Completeness: Error Handling | NEG-025 |
| verification-gates | Gate Execution Order | NEG-011, NEG-030 |
| verification-gates | Gate 0 HUMAN_REQUIRED preservation | NEG-032 |
| path-drift-register | Active project/workspace root drift | NEG-031 |
| workflow-closure-validator | Non-authoritative dispatch evidence | NEG-039 |
| workflow-closure-validator | Non-authoritative test-frame evidence | NEG-040 |
| workflow-closure-validator | Non-authoritative control-plane evidence | NEG-041 |
| workflow-closure-validator | Blocking state preservation | NEG-042 |
| workflow-closure-validator | Non-authoritative paper business validation evidence | NEG-043 |
| workflow-closure-validator | Real-content pilot requires fresh RuntimeAuthorization | NEG-044 |
| workflow-closure-validator | Live WriteLab requires human gate evidence | NEG-045 |
| workflow-closure-validator | Synthetic/offline evidence cannot authorize live execution | NEG-046 |
| workflow-closure-validator | Cross-module report requires EvidenceManifest/tests/reviewer index | NEG-047 |
| workflow-closure-validator | Reviewer verdict pass cannot hide blockers or self-review | NEG-048 |
| workflow-closure-validator | Acceptance IDs must not be reused | NEG-049 |
| workflow-closure-validator | test-frame dry-run cannot claim real E2E | NEG-050 |
| workflow-closure-validator | dev-frame-opencode offline candidate cannot claim final acceptance | NEG-051 |
| workflow-closure-validator | Cross-module HUMAN_REQUIRED/BLOCKED/FAILED cannot be promoted to pass | NEG-052 |
| workflow-closure-validator | Fixture authorization cannot permit real paper real-pilot resource access | NEG-053 |
| workflow-closure-validator | Fixture-only resource binding cannot claim live Zotero/Obsidian/PDF/WriteLab readiness | NEG-054 |
| workflow-closure-validator | Paper real-pilot readiness requires human gate, reviewer verdict, and EvidenceManifest | NEG-055 |
| workflow-closure-validator | Paper real-pilot preauthorization cannot become final governance acceptance | NEG-056 |
| workflow-closure-validator | Parent canary offline candidate cannot become final_ready | NEG-PARENT-001 |
| workflow-closure-validator | Parent canary test pass cannot become final governance acceptance | NEG-PARENT-003 |
| workflow-closure-validator | Parent canary dispatch assignment cannot become task execution success | NEG-PARENT-004 |
| workflow-closure-validator | Parent canary bounded A120 ZIP review cannot become global acceptance | NEG-PARENT-005 |
| workflow-closure-validator | Parent canary live adapter run requires RuntimeAuthorization | NEG-PARENT-007 |
| workflow-closure-validator | Parent canary reviewer pack requires EvidenceManifest | NEG-PARENT-009 |
| workflow-closure-validator | Parent canary reviewer_id must differ from executor_id | NEG-PARENT-010 |
| workflow-closure-validator | Parent canary RuntimeAuthorization cannot be reused out of scope | NEG-PARENT-012 |
| workflow-closure-validator | Parent canary executor cannot produce FinalVerdict | NEG-PARENT-016 |
| integration-contracts | Contract 6: SkillIntakeRecord | NEG-014 |
| integration-contracts | Contract 7: ToolRiskRecord | NEG-015 |
| integration-contracts | Contract 8: MemoryUpdateRecord | NEG-008, NEG-016 |

## Fixture Files

All fixtures are in `negative-test-fixtures/`. Each file is valid JSON with the structure defined in the fixture README.

## Report

Historical Batch D3 report below reflects the original 30-case packet. Phase 0.6/1 adds NEG-031 and NEG-032 and backfills the missing NEG-028 fixture. The devframe final verdict boundary slice adds NEG-039 through NEG-042 without changing the original report text. The paper business validation governance slice adds NEG-043. The real-content authorization boundary slice adds NEG-044 through NEG-046. The minimal rule center slice adds NEG-047 through NEG-049. The cross-module intake smoke slice adds NEG-050 through NEG-052. The paper real-pilot preauthorization boundary slice adds NEG-053 through NEG-056. The parent canary gate slice adds selected NEG-PARENT fixtures from `D:/devframe-system/integration/fixtures/parent-canary/`.

```
# RD2100 Agent Runtime v2 Batch D3 Execution Report
## Status
## Task: Batch D3 - Negative Acceptance Tests
## Fixture Count: 30/30
## Hard Stop Count: 22
## Coverage Map: All 6 review rules, all P0+P1+P2+P3 gates, all 8 core contracts, all FORBIDDEN tool categories, all phase boundary policies
## Scope Control: Only approved paths written: docs/agent-runtime/negative-acceptance-tests.md and docs/agent-runtime/negative-test-fixtures/*.json (30 fixtures + README.md)
```
