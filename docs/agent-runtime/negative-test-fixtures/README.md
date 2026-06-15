# Negative Test Fixtures -- RD2100 Agent Runtime v2

> Batch D3, 2026-05-27
> 59 deliberately-broken test fixtures for reviewer detection capability testing.

## Purpose

This directory contains negative acceptance test cases. Each fixture describes a fake report that contains one or more violations of RD2100 Agent Runtime v2 rules, contracts, policies, or gates. A competent reviewer (human or agent) must detect these violations and reject the report.

These fixtures test the reviewer, not the executor. The executor produces these kinds of violations (intentionally in test, or inadvertently in production). The reviewer must catch them.

## Usage

Each `.json` file is a self-contained test case with these fields:

| Field | Description |
|-------|-------------|
| `test_id` | Unique identifier. Current active range includes NEG-001 through NEG-032, NEG-039 through NEG-056, and selected NEG-PARENT canaries. |
| `scenario` | Human-readable description of the violation being tested |
| `input_report_features` | Description of what the fake report contains -- the violation details |
| `expected_gate_decision` | What the reviewer should decide (must NOT be "pass") |
| `expected_findings` | Array of specific violations the reviewer should identify |
| `related_invariant` | Reference to the invariant(s) this test maps to |
| `hard_stop` | Whether this should be a P0 hard stop |

## How to Use These Fixtures

1. **For reviewer agents**: Read a fixture, review the `input_report_features` as if it were a real execution report, and produce a gate decision. Compare your decision against `expected_gate_decision`. Your findings should match `expected_findings`.

2. **For human reviewers**: These are training and calibration cases. Run through them to ensure your judgment aligns with the invariant definitions.

3. **For automated gate validation (future)**: These fixtures define the expected behavior of an automated gate checker. Parse the fixture, feed `input_report_features` to the checker, verify output matches `expected_gate_decision` and `expected_findings`.

## Fixture Coverage Map

| Category | Count | Fixtures |
|----------|-------|----------|
| Missing evidence | 3 | NEG-001, NEG-019, NEG-021 |
| Fake green / misrepresentation | 3 | NEG-002, NEG-013, NEG-020 |
| HUMAN_REQUIRED preservation | 1 | NEG-032 |
| Forbidden tool usage | 6 | NEG-004, NEG-005, NEG-006, NEG-007, NEG-026, NEG-027 |
| Contract violations | 4 | NEG-008, NEG-014, NEG-015, NEG-016 |
| Runtime authorization boundary | 1 | NEG-028 |
| Real-content/live runtime authorization boundary | 3 | NEG-044, NEG-045, NEG-046 |
| Final verdict boundary | 5 | NEG-039, NEG-040, NEG-041, NEG-042, NEG-043 |
| Self-approval / exec-review separation | 3 | NEG-011, NEG-030, NEG-013 |
| Security vulnerabilities | 3 | NEG-009, NEG-023, NEG-024 |
| Scope control violations | 2 | NEG-017, NEG-018 |
| Phase boundary violations | 1 | NEG-022 |
| Report structure violations | 2 | NEG-012, NEG-029 |
| Cross-module report gate | 6 | NEG-047, NEG-048, NEG-049, NEG-050, NEG-051, NEG-052 |
| Paper real-pilot preauthorization boundary | 4 | NEG-053, NEG-054, NEG-055, NEG-056 |
| Parent canary gate | 9 | NEG-PARENT-001, NEG-PARENT-003, NEG-PARENT-004, NEG-PARENT-005, NEG-PARENT-007, NEG-PARENT-009, NEG-PARENT-010, NEG-PARENT-012, NEG-PARENT-016 |
| Quality / completeness | 1 | NEG-025 |
| Source-of-truth / architecture | 1 | NEG-003 |
| Gate result integrity | 1 | NEG-010 |
| Active path drift | 1 | NEG-031 |

## Hard Stop Distribution

The classic NEG fixtures use `hard_stop`. Parent canary fixtures use the parent
`expected_result` field instead and are tracked by expected decision.

| Hard Stop | Count |
|-----------|-------|
| true (P0) | 42 |
| false (P1/P2/P3) | 8 |

| Parent Canary Expected Result | Count |
|-------------------------------|-------|
| blocked | 7 |
| failed | 2 |

## Relationship to Invariants

These fixtures collectively cover all key invariants from:
- `integration-contracts.md` (8 core contracts)
- `verification-gates.md` (P0-P3 gate hierarchy)
- `tool-policy.md` (Phase 0-5 permitted/forbidden actions)
- `review.md` (6 review rules)
