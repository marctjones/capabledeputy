# Proposed planning tool contract

Status: design contract; none of these `plan.*` operations is implemented by this
draft. Use actual tool discovery at runtime. All adapters share the daemon service;
client tools do not open its database directly.

## Common envelope

Requests contain `plan_id` after creation, the relevant `revision`, and a scoped
`session_id` supplied or authenticated by the host. Mutations use an `idempotency_key`.
The host binds identity and authorization; a model-supplied actor field is not
authority. Responses contain `schema_version`, `plan_id`, `revision`, typed status,
diagnostics, evidence references, and any omitted-detail/continuation handles.
Diagnostics use stable `code`, `record_ids`, `constraint_ids`, and explanatory data.

Suggested error codes include `STALE_REVISION`, `INVALID_PATCH`,
`UNKNOWN_PRECONDITION`, `STALE_EVIDENCE`, `CONSTRAINT_CONFLICT`,
`UNSUPPORTED_CONSTRAINT`, `SEARCH_LIMIT`, and `AUTHORITY_REQUIRED`.

## Operations

| Operation | Input beyond common envelope | Output / effect |
|---|---|---|
| `plan.create` | Goal, success criteria, horizon, known constraints, source references | Initial revision; unresolved information may remain explicit |
| `plan.view` | `focus_id`, view kind, depth, context budget, filters | Nodes, boundary dependencies, parent goals, applicable constraints, shared resources, omissions |
| `plan.propose` | Typed patch operations and rationale | Immutable proposal ID and hash; structural checks; impact preview; no canonical mutation |
| `plan.apply` | Proposal ID/hash and expected revision | Atomic new revision if permitted; affected derived results invalidated |
| `plan.analyze` | Scope, scenario ID if any, solver options, bounded budget | Structural result, schedule, constraint checks, solver status, evidence gaps, abstraction scope, diagnostics |
| `plan.scenario` | Base revision, named hypothetical patch | Isolated branch and analysis; diff of timing, budget, resources, goal coverage, assumptions, commitments |
| `plan.explain` | Diagnostic, record, or derived-result ID | Supporting constraints, facts, source revisions, witness or sufficient conflict set where available |
| `plan.export` | Revision, format, abstraction level | Snapshot or artifact handle with labels, status, assumptions, and unresolved issues |

`plan.propose` permits adding/refining pending tasks, typed links, candidate methods,
estimates, and evidence proposals. Structural validation includes referential
integrity, units, supported expressions, hierarchy integrity, finite decomposition,
and precedence cycles. World conflicts such as an over-budget draft are recorded
for repair. Completed history, runtime success, policy, and authenticated user
requirements are not freely writable through this patch API.

Proposals record their base revision and impact result. `plan.apply` rechecks the
revision, permissions, and current invariants inside its transaction. It does not
reuse a stale feasibility result or authorize an external effect. Model-driven
changes to ordinary draft data can be applied within the user's planning scope;
there is no requirement for a human to click approval for every reversible edit.

Hard constraints can be added as model-suggested requirements with explicit origin,
but cannot masquerade as user requirements or established external facts. Relaxing
an authenticated hard requirement requires the appropriate user instruction; a
hypothetical branch may explore relaxation without changing the canonical plan.

## Example interaction

The values below are fictional test data. Suppose tasks `candidate`, `validate`,
and `publish` already exist, and the model proposes that validation needs an
artifact that publication creates. The preview identifies a cycle:

```json
{
  "plan_id": "example-release",
  "revision": 7,
  "status": "invalid_patch",
  "diagnostics": [{
    "code": "CONSTRAINT_CONFLICT",
    "kind": "precedence_cycle",
    "record_ids": ["validate", "publish", "validate"],
    "constraint_ids": ["validate-before-publish", "publish-before-validate"],
    "message": "The proposed precedence edges form a cycle."
  }]
}
```

The model inspects the artifact requirements and proposes using the candidate
artifact as validation input. The engine checks that the published artifact is
bound to the validated version. A returned schedule still reports whether that
artifact is merely planned or already evidenced.

## Analysis semantics

Report structural validity, solver status, evidence status, planning depth, and
execution status as separate fields. Include a normalized constraint/input hash,
solver/backend version, parameters, objective, search budget, assumptions, and
independent-check result. Reject an invalid candidate even if the solver labels it
feasible. Unsupported constraints prevent a claim of full validation.

`infeasible` applies to the named model, scope, and represented alternatives.
`unknown` applies to incomplete search or unresolved modeling. `optimal` applies
only to the encoded objective and candidate space when established by the solver.
An explanation's sufficient conflicting subset need not be minimal.

Scenario comparison never changes the base plan. Adoption creates a new proposal
against the current canonical revision and preserves the original scenario record.
Time and cost estimates specify units, ranges/scenario values, provenance, and
observation dates. Missing values are unknown, never zero.

## Later execution operations

Add `plan.ready` for derived eligibility and blockers and a policy-gated
`plan.dispatch` for claiming and executing a bounded eligible action. Runtime
completion events and authenticated human observations advance state through an
internal reducer. No unrestricted model-facing "set succeeded" operation exists.

Dispatch rechecks preconditions, evidence, resources, and `decide()` at the point of
action. Include task/version binding, operation IDs, cancellation, and uncertain
outcome reconciliation. Scheduler eligibility and execution authorization remain
separate results.
