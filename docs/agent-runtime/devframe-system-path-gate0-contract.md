# devframe-system Path and Gate 0 Boundary Contract

> Status: active guidance for Phase 0.6/1 integration planning.
> Scope: `agent-acceptance` as a submodule of `D:\devframe-system`.

## Purpose

This contract prevents two failures during devframe-system integration:

1. Treating `D:\devframe-system\agent-acceptance` and `D:\agent-acceptance` as interchangeable without recording which workspace was used.
2. Reporting `HUMAN_REQUIRED`, expired authorization, or read-only Gate 0 evidence as executable success.

## Path Boundary

`D:\devframe-system\agent-acceptance` is the superproject integration checkout. It is the correct workspace for devframe-system master-plan work and submodule pin verification.

`D:\agent-acceptance` remains the standalone / legacy canonical checkout referenced by active agent-acceptance config files such as `.agent/CONVERSATION_BINDING.json` and `.agent/PROJECT_REGISTRY.json` until a separate human-approved rebinding changes those files.

Historical evidence is immutable for path purposes. Do not globally rewrite paths inside `_archive/**`, `_evidence/**`, historical `_reports/**`, review packets, GPT replies, or dated evidence manifests. Those paths describe what the original run observed.

## Required RuntimeAuthorization Fields

Any authorization record or validator output that can influence Gate 0, dispatch, or runtime execution should carry these fields:

| Field | Requirement |
|-------|-------------|
| `authorized` | Boolean. `true` is necessary but not sufficient for execution. |
| `approved_at` | Timezone-bearing timestamp. |
| `expires_at` | Timezone-bearing timestamp. Must be in the future at decision time. |
| `project_root` | Active governance root asserted by agent-acceptance config. |
| `workspace_root` | Actual checkout root used by the current integration run. |
| `allowed_repos` | Explicit repo/path scope covered by the authorization. |
| `decision_maker` | Non-empty human or authority identifier. |
| `decision_reason` | Non-empty reason for the authorization. |
| `risk_acknowledged` | Must be `true` for executable runtime authorization. |
| `executed_external_runtime` | Must remain `false` for Gate 0 preflight and planning-only dispatch artifacts. |
| `human_gate_required` | Must be `true` whenever authorization is missing, expired, path scope does not match, or live session evidence is stale. |

## Gate 0 Preservation Rules

- `HUMAN_REQUIRED` is terminal for automated success claims. It may be reported as readiness blocked by human gate, but never as `PASS`, `READY`, or `success`.
- `executed_external_runtime=false` must be preserved in Gate 0, preflight, and dispatch planning artifacts unless the artifact is specifically an execution report produced after authorized runtime execution.
- Expired authorization is equivalent to missing executable authorization.
- A path mismatch between `project_root` and `workspace_root` is allowed for read-only integration planning, but executable runtime work must remain `HUMAN_REQUIRED` unless fresh human approval covers both paths.

## Validator Guidance

Validators should fail closed or emit `HUMAN_REQUIRED` when any of these are true:

- `authorized=true` but `expires_at` is absent, malformed, or not in the future.
- `workspace_root` is not covered by the authorization scope.
- `project_root` and `workspace_root` differ and the authorization does not explicitly acknowledge the split.
- A downstream report claims execution success while the source Gate 0 or dispatch artifact says `executed_external_runtime=false`.
- A downstream report converts `HUMAN_REQUIRED` to `PASS`, `READY`, or `success`.

## Ownership Boundary

`agent-acceptance` owns the governance contracts and evidence interpretation rules. It does not own final success of `devframe-control-plane`, `dev-frame-opencode`, `test-frame`, ZIP verification, or GPT reviewer execution. Those systems may provide evidence, but their evidence must be consumed through explicit contracts and cannot override Gate 0 hard stops.
