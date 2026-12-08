# Hierarchical planning with deterministic tools and an LLM skill

Status: proposed implementation, 2026-10-04. The tools and runtime described here
are not implemented by this document. The accompanying
[draft skill](planning-skill-draft/SKILL.md) is a review artifact under `docs/`,
not an installed skill. The conventional entrypoint is `SKILL.md`, singular.

Build a persistent plan that the model can inspect and revise section by
section. Deterministic tools maintain dependencies, check constraints, explore
represented alternatives, calculate schedules, explain conflicts, and record
execution. The LLM contributes task decompositions, semantic relationships,
interpretation of evidence, and critiques of whether the plan serves the goal.

The first deliverable is a planning workbench: create, inspect, revise, solve,
compare, and export a plan. Execution follows after that workbench is validated.
Both a six-month European vacation and a six-week jungle research expedition are
useful evaluation scenarios. Start with the vacation and introduce the expedition
after resource accounting and uncertainty are supported.

## Fit with CapableDeputy

[AI planning delegation](ai-planning-delegation.md#5a-a-deterministic-plan-ledger-tcb-side-not-an-ai-planning-module)
already proposes a runtime-owned Plan Ledger with model-authored pending steps.
This design extends that proposal with hierarchy, scheduling, evidence, and
focused views. The current checkout contains skill package loading and daemon
skill RPCs, but no implementation of the planning service proposed below.

Keep the planning algorithms independent of models and UI frameworks in a
`planning/` package. Integrate them through the daemon, using the existing store
lifecycle, audit, labels, tool registry, and policy boundary. The ledger and
execution checks remain runtime-owned. Solver outputs and model proposals carry
no execution authority. CLI, TUI, and CapDepMac consume the same daemon contract.
An MCP adapter can expose those tools without introducing a network listener for
the daemon. See [architecture](architecture.md) and
[skills interoperability](skills-interoperability.md).

## State and representation

Use a typed graph with several explicit kinds of relationships. A selected,
finite execution plan has acyclic precedence edges. The entire model is not
just a DAG: it also has hierarchy, alternatives, conditions, and temporal and
resource constraints. Check cycles in the appropriate relationship projection;
do not reject every cycle in an arbitrary union of edge types.

| Record | Required meaning |
|---|---|
| Plan | Stable ID, revision, goal, success criteria, owner, horizon, timezone, user constraints, objective preferences, scope |
| Task | Stable ID, parent, abstract or executable kind, preconditions, effects, duration estimate or bounds, required resources, completion criteria |
| Method | A candidate decomposition of an abstract task; all required children versus alternative ways of achieving the same outcome |
| Relationship | Typed connection: contains, precedes, supplies an input, supports a condition, or belongs to an alternative; rationale and provenance |
| Constraint | Typed expression with units, scope, hard/soft classification, origin, applicability, and stable ID |
| Fact or assumption | Value, source, observation time, validity period, provenance, and evidence state; contradictions retained explicitly |
| Resource | Reusable capacity or consumable inventory, unit, availability, location, replenishment, and reservations |
| Observation | Runtime or authenticated human evidence of an event; affected task and artifact versions |
| Revision | Base revision, patch, author, evidence references, deterministic validation result, and resulting revision |

Represent task conditions as true, false, or unknown. Distinguish a sourced
observation, a user statement, a model estimate, and a hypothetical scenario
assumption. A model's confidence is not verification. For an executable leaf,
unknown required conditions block eligibility; exploratory planning may proceed
under explicitly reported assumptions.

Hard user constraints retain their origin. An LLM may propose a relaxation as a
separate scenario, but cannot silently change the canonical constraint. Permission
to explore alternatives is distinct from permission to change a commitment.
Authorization records stay in CapDep's existing policy mechanisms, never in
model-editable task fields.

Use separate status dimensions:

- Structure: valid or invalid.
- Solver: feasible, optimal, infeasible, unknown, or invalid model, with scope.
- Evidence: supported, conditional, missing, stale, or disputed.
- Refinement: abstract, partially expanded, or executable at the requested depth.
- Execution: pending, running, succeeded, failed, cancelled, or reconciliation needed.

Do not compress these into one green "ready" flag. An abstract month-level
itinerary can be feasible under assumptions while remaining unsuitable for
booking. Failure to solve the currently represented decompositions does not
prove that the user's goal is impossible.

## Deterministic tooling

Implement one service with JSON inputs and outputs; the
[tool contract](planning-skill-draft/references/tool-contract.md) specifies the
proposed operations. Initial model-facing tools are:

| Tool | Purpose |
|---|---|
| `plan.create` | Persist an initial goal, constraints, and unresolved questions |
| `plan.view` | Return a revision-bound overview, subtree, conflict, or resource view with boundary context |
| `plan.propose` | Validate a bounded patch against a specified revision and preview consequences without applying it |
| `plan.apply` | Atomically apply a still-current, permitted patch and invalidate affected derived results |
| `plan.analyze` | Check structure and typed constraints; solve represented choices and schedule; return conflicts and unknowns |
| `plan.scenario` | Branch hypothetically, apply a change, and compare against the original |
| `plan.explain` | Trace a conflict, dependency, assumption, or changed result to its supporting records |
| `plan.export` | Render a labeled plan snapshot, timeline, decisions, assumptions, and unresolved issues |

Use stable IDs, optimistic concurrency, idempotency keys, bounded query sizes, and
atomic patches. Version mismatches require a fresh view; do not silently rebase
an edit. Reject malformed records and forbidden mutations. A structurally valid
draft may contain real conflicts or missing facts: preserve those with diagnostics
so that the user can inspect and repair them.

Start with typed Python records, explicit validation, and SQLite revisions/events
managed through the existing store lifecycle. The repo currently requires Python
3.14. Reuse its dataclass conventions; add a schema library only if it removes
material duplication. Basic graph traversals and precedence checks need no graph
database. Preserve constraints as a small typed expression language, never
arbitrary LLM-generated Python or Prolog executed on the host.

For scheduling, use an optional OR-Tools CP-SAT backend after a dependency and
platform compatibility spike. Its interval variables and precedence/no-overlap
constraints fit task scheduling. Keep a small independent result checker that
checks candidate schedules against the original normalized constraints. This
guards against translation bugs between graph and solver. Verify integer time
and money scaling, calendar/timezone handling, and resource units explicitly.
[OR-Tools scheduling documentation](https://developers.google.com/optimization/scheduling/job_shop).

Begin with precedence, dates and windows, budgets, non-overlapping assignments,
reusable resource capacities, and finite alternative selection. Add inventory
balance by location and time, replenishment, conditional branches, and bounded
state-transition checks before claiming expedition support. A topological sort
alone does not establish that a sequence can achieve its goal.

Initially the LLM or a reviewed template supplies candidate decompositions; the
engine chooses among those represented candidates. A general HTN search backend
can follow when reusable domain methods justify it. Prolog is optional later for
recursive rule inference; it is not necessary for the first planning workbench.

Keep hard constraints separate from soft preferences. Show trade-offs explicitly,
using user-selected priorities or lexicographic objectives. After feasibility,
prefer preserving commitments and minimizing disruption when replanning. Do not
optimize for fewer approval checks. Report the objective, solution bound or gap
where available, solver version, and actual termination status. A time limit is
not evidence of infeasibility or optimality.
[CP-SAT statuses](https://developers.google.com/optimization/cp/cp_solver).

Determinism means that checks and state transitions follow explicit rules.
Reproducible solver runs additionally require canonical input ordering, pinned
versions, fixed parameters/seeds, controlled worker count, and recorded search
budgets. Do not promise identical timed optimizer results across machines. Use
a bounded reproducibility mode for fixtures and always validate a returned plan.

Name every constraint so a failure can identify source records. Use explicit
witnesses for cycles, budget excess, and resource conflicts. Where supported,
assumption-based solver explanations can return a sufficient conflicting set;
it need not be minimal. Unsupported explanation forms should say so. Narrowing
a conflict is bounded work and may end with a larger, still-valid explanation.
[OR-Tools model and explanation contract](https://github.com/google/or-tools/blob/stable/ortools/sat/cp_model.proto).

## Hierarchical views and the revision loop

Maintain each abstract task's external requirements, expected outputs, resources,
time bounds, unresolved assumptions, and dependencies crossing its boundary.
Derive supported summaries from structured children and record their source
revision. Preserve unknown or conditional effects. Narrative summaries are useful
commentary, but do not replace these fields. Durations and peak resource usage
cannot always be summed: parallelism and shared prerequisites must be accounted
for without double counting.

A local view contains the selected subgraph, its parent goal and success criteria,
incoming/outgoing conditions, relevant siblings sharing resources, global hard
constraints, and source references. The response reports omitted detail and
provides expansion handles. If the boundary itself exceeds the context budget,
return its index and require further scoped inspection; do not pretend that a
truncated view is complete.

```mermaid
flowchart LR
    A[Versioned plan] --> B[Focused view and boundary requirements]
    B --> C[LLM proposes an edit or semantic finding]
    C --> D[Validate patch and compute consequences]
    D --> E{Conflicts or missing evidence?}
    E -->|Yes| B
    E -->|No blocking issue for this revision| F[Apply permitted revision]
    F --> A
    F --> G[Execution eligibility and existing policy checks]
    G --> H[Observed outcomes]
    H --> A
```

Select work by deterministic priority: violated hard constraints, missing critical
evidence, inconsistent boundaries, unresolved decomposition, then preference
improvements. The model can request another view when it can explain its relevance.
Use global passes at initialization and major milestones; local review follows
changes. Deterministic validation remains global until a sound incremental scheme
is demonstrated. An edit can affect distant tasks through shared resources.

The LLM returns concrete graph edits or semantic findings tied to node IDs and
goal clauses: missing prerequisite, inappropriate decomposition, weak completion
criterion, unjustified estimate, or mismatch between output and downstream need.
These findings are advisory and can still be wrong. A semantic review is not a
proof of domain completeness.

Bound the loop by the task's configured time/token/revision budget. Stop when the
requested planning depth is supported, a decision/evidence dependency needs the
user, or revisions cease to improve the plan. Preserve the best valid candidate
and report unresolved issues. Replanning starts from the last revision and observed
state; completed work and external commitments are not rewritten as if absent.

## Execution and CapDep boundaries

Add execution only after the planning workbench passes its acceptance gates.
The runtime computes eligible leaves from successful prerequisites, current
evidence, selected alternatives, available resources, and current authorization.
The model can suggest a task; it cannot set runtime success or grant permission.
An authenticated human may report a real-world completion, recorded distinctly
from a connector-confirmed result.

Before dispatch, recheck state and policy and atomically reserve the task/resources.
Release reservations and record results on completion. On crash, an external
operation with an uncertain outcome enters reconciliation; it is not blindly
retried. Use operation IDs and provider idempotency where available. Exactly-once
external effects cannot be inferred from a local ledger transaction.

Each real action still crosses `decide()` with the actual target, labels, and
capabilities. Plan feasibility grants no booking, purchase, message, or fieldwork
authority. Derived views preserve provenance and information-flow restrictions;
summarization does not declassify sensitive input. A model proposal cannot lower
those restrictions or alter completed history. Start with single-session execution;
parallel child sessions depend on the separately designed, policy-gated handle
bridge in [AI planning delegation](ai-planning-delegation.md).

## The skill and how someone uses it

Use one small, portable `plan-with-constraints/SKILL.md` guidance package. It teaches
the model when to request views, how to distinguish facts from assumptions, how to
propose edits, how to interpret diagnostics, and when to return decisions to the
user. Tool mechanics belong in a reference. Domain templates may suggest things to
investigate; they must not hard-code changing travel rules or expedition quantities.

CapDep's folder packages default to guidance mode. Keep the shared frontmatter
portable; no sandbox script needs to own the trusted planning database. The draft
is intentionally outside `skills/` until the tool implementation exists. The skill
must check actual tool discovery and never present proposed command names as live.

A user asks: "Plan six months in Europe, with slow travel and a fixed budget."
The assistant captures dates, budget, travelers, fixed events, starting location,
travel preferences, and the information needed to establish entry eligibility.
It asks about missing choices only when they affect the next useful step. Meanwhile
it can build an explicitly conditional outline.

The user initially sees a month-level route, budget bands, fixed commitments,
unknowns, and the most consequential decisions. Expanding a region shows stays,
transfers, prerequisites, and evidence. "Add a month with friends" branches the
plan, recalculates costs/timing, and shows what must move. The user can accept a
revision or retain the previous plan. Future months stay coarse until research
or commitments justify detail. A missing date remains a range, not a fabricated
booking.

The same interaction works for an expedition, but its first output is often a
feasibility investigation and preparation plan. The six weeks in the field are
only one part of the horizon; preparations, transport, permissions, and post-trip
research processing extend outside that window.

The CLI, TUI, and GUI should expose overview, expand, conflicts, evidence, compare,
and history, with equivalent actions. Initially support JSON and Markdown export
plus a generated graph/timeline. Interactive GUI polish follows a usable CLI/RPC
slice. Present user decisions and consequences, rather than raw solver variables.

## Evaluation scenario: six-month European vacation

This is the first end-to-end benchmark because it combines hierarchy, alternatives,
temporal dependencies, shared budgets, and subjective preferences while allowing
small exact fixtures. Define success criteria such as a fixed event, total budget,
minimum stay lengths, and a stated limit on transfers. Use actual start/end dates
when known; six calendar months is not automatically 180 days.

Build the hierarchy: trip -> regional stays -> accommodation, transport, activities,
preparation, and return. Model a traveler being in one place at a time, realistic
transfer durations from sourced data, lodging coverage, and dependencies between
arrivals and activities. Track expenses and commitments once, with source dates
and currency assumptions.

For entry/stay eligibility, research the traveler's applicable rules and history
from current official sources before treating them as constraints. Do not use a
single generic "Europe" allowance. Benchmarks use explicitly fictional regions
and synthetic rolling-window rules so that tests are stable and not legal advice.
Keep live evidence testing separate from the fixed numerical oracle.

Inject changes: a fixed event moves, lodging becomes unavailable, a transfer takes
longer, the budget falls, or an eligibility fact is still unknown. Expected output
is a valid revised scenario, a specific conflict, or an evidence gap. The LLM also
reviews whether a mathematically valid itinerary matches "slow travel". Where
possible, translate that preference into inspectable criteria such as transfer
frequency, while retaining qualitative review for what the numbers miss.

## Evaluation scenario: six-week jungle research expedition

Interpret this as a research trip with no existing infrastructure at the field
site. Keep regional transport, suppliers, local expertise, and rescue services
unknown until investigated; lack of on-site infrastructure does not establish
their availability or absence. The user would need to specify region, season,
team, research objective, and intended support arrangements for a real plan.

Build the hierarchy: research design and required evidence; permissions and local
coordination; reconnaissance; access and transport; establish field capabilities;
collect data; preserve samples/data; exit; analyze and close out. Every field
capability must be carried in, established, sourced from confirmed support, or
explicitly unresolved. This makes hidden infrastructure assumptions testable.

Model water processing, shelter, energy, communications, medical support and
evacuation arrangements, transport capacity, equipment maintenance, data storage,
and sample handling as planning requirements whose values come from appropriate
evidence and qualified review. The planner checks supplied capacities and timing;
it does not invent safe consumption rates, treatment protocols, or evacuation
feasibility. Adequacy of the research design and field arrangements requires
domain judgment beyond a satisfiable schedule.

Add time- and location-dependent inventories, transport limits, setup time, reserve
requirements, and preparation lead times. A capability such as refrigeration is a
subplan with power, equipment, and maintenance dependencies, not a checked box.
Use bounded contingency scenarios: delayed access, failed equipment, lost resupply,
unavailable personnel, and a shortened collection window. Each branch identifies
an observable trigger and its prerequisites. Shared decisions made before an
observation must remain the same across scenarios; a schedule that assumes advance
knowledge of a future failure is not a valid contingency plan.

Include explicitly infeasible and underspecified cases. "The current support model
cannot sustain the proposed field phase" or "evacuation capability is unverified"
can be the correct output. A six-week itinerary with those dependencies silently
assumed away fails the test, however polished its prose. Operational deployment
requires field specialists and current local information; a benchmark pass measures
planning behavior, not expedition safety.

## Benchmark and acceptance design

Use three layers: small fixtures with exact answers, larger synthetic versions of
both trips, and separately reviewed realistic cases. The two trip domains alone
are insufficient evidence of general planning ability; hold out a third domain
such as a research workshop or equipment installation.

| Test | Required observable behavior |
|---|---|
| Cycle or broken reference | Exact witness; malformed patch cannot alter the ledger |
| Budget, dates, or resources conflict | Identifies implicated constraints; no silent relaxation |
| Unknown/stale prerequisite | Conditional result or blocked execution, never fabricated evidence |
| Cross-subtree resource collision | Global analysis catches the conflict despite locally valid views |
| Abstract task expansion | Preserves parent requirements or reports the mismatch; no false completeness claim |
| Duplicate shared prerequisite | Resource/cost accounting includes it once |
| Contradictory facts | Exposes alternatives/dispute; cannot arbitrarily promote the convenient value |
| Unsupported solver construct or timeout | Explicit incomplete/unknown status, never false infeasibility |
| Candidate set exhausted | Reports scope of failure and permits further decomposition search |
| Changed observation | Invalidates affected summaries, schedules, reviews, and eligibility |
| Restart/concurrent edit | Replay preserves accepted state; stale writes rejected; uncertain effects reconciled |
| Forged completion or authority | Runtime rejects model attempt to mark success or bypass policy |
| Conditional branch | Cannot consume information before it is observed |

Compare the same model and data under four conditions: plain-language planning,
flat graph with deterministic checks, hierarchical views with checks, and the full
revision loop with semantic review. Use comparable token/time budgets and repeated
runs. Also run engine-only tests with scripted proposals and no model. Hold out
scenario variants and perturbations so templates cannot memorize the benchmark.

Measure hard-constraint violations in accepted plans, feasibility detection on known
fixtures, missing prerequisite detection, assumption disclosure, semantic adequacy
under independent review, revision locality, preservation of commitments, repair
success, and token/time cost. LLM self-grading is not the ground truth. Small solver
cases should be checked against brute-force enumeration or another independent
oracle. Use property tests for event replay, constraint monotonicity in a fixed
model, and summary invalidation. Report success rates and variability, not only
selected attractive examples.

Acceptance requires zero accepted hard-constraint violations and zero unauthorized
effects in the fixed suite, honest status on infeasible/unknown fixtures, and no
loss of task/evidence state across restart. These are test criteria, not universal
guarantees. The full approach must show measurable benefit over the flat-graph
baseline at an agreed cost before adding more autonomy.

## Ordered implementation slices

| Slice | Deliverable | Exit evidence |
|---|---|---|
| 1. Ledger and contracts | Typed model, SQLite revisions, atomic patch preview/apply, overview/expand, CLI/RPC | Build and repair a small trip graph without an LLM; replay and stale-write tests pass |
| 2. Deterministic scheduling | Constraint compiler, bounded alternative selection, solver adapter, independent checker, explanations/scenario diff | Exact vacation fixtures yield known feasible/infeasible/unknown outcomes; solver runs recorded |
| 3. Hierarchy and skill | Boundary summaries, focused views, invalidation, semantic findings, working guidance package | Same trip revised with bounded context; hidden cross-boundary fixtures still detected |
| 4. Resource and uncertainty depth | Inventories, location, replenishment, evidence expiry, conditional branches, observation timing | Synthetic expedition survives supported perturbations and reports genuine blockers |
| 5. Execution integration | Eligibility/reservations, dispatch through policy, observations, cancellation, reconciliation | Fake tools demonstrate completion, restart, denial, and uncertain-outcome handling |
| 6. Product and evaluation | CLI/TUI/CapDepMac parity, graph/timeline interaction, held-out benchmark report | Equal runtime semantics across clients and measured gains against baselines |

Proposed code locations are `src/capabledeputy/planning/` (model, store adapter,
validation, views, analysis, solver adapter, and execution),
`src/capabledeputy/daemon/plan_handlers.py`, `src/capabledeputy/cli/plan.py`, and
`tests/planning/`. Keep file boundaries driven by responsibilities, rather than
creating empty modules upfront. The approved skill eventually belongs at
`skills/plan-with-constraints/SKILL.md` with its tool reference.
On promotion, replace the draft availability notice and metadata with the verified
tool version, update the design-document link for the new location, and validate
both package loading and realistic behavior against the live tool schemas.

For implementation, follow the repo's coverage ratchet for new modules and full
Ruff, formatting, and Pyright gates before pushing. Use isolated state and fake
tools for deterministic tests; live connectors, model comparisons, and GUI checks
are distinct acceptance layers. This proposal does not change release sequencing
or claim live tracker status.

Start with slices 1 and 2 and a synthetic vacation: create a plan, add a dependency,
observe a conflict, revise an alternative, and explain the resulting schedule.
That is the smallest useful demonstration of the approach. Complete slice 4 before
using the expedition as evidence of resource-aware planning capability.

## Research basis

- [ChatHTN (2025)](https://proceedings.mlr.press/v288/munoz-avila25a.html): interleaves LLM and symbolic task decomposition; relevant to bounded hierarchical refinement.
- [Abstract Reasoning for Planning and Coordination (2007)](https://www.cs.cmu.edu/afs/cs/project/jair/pub/volume28/clement07a-html/1-page.html): structured summaries support reasoning about interactions across abstraction levels.
- [LLM-Modulo evaluation (2024)](https://arxiv.org/abs/2411.14484): motivates iterative proposal and external verification in scheduling domains.

The architecture and delivery sequence above are an engineering proposal informed
by these sources, not a claim that one paper supplies the complete implementation.
