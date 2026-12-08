---
name: plan-with-constraints
description: Build and revise persistent hierarchical plans with dependencies, resources, evidence, and deterministic constraint checks. Use for complex trips, research projects, or other work requiring alternatives and replanning.
metadata:
  short-description: Inspect and refine plans with deterministic checks
  status: design-draft-tools-not-implemented
---

This is a draft for the proposed planning service. Check actual tool discovery
before use. If the service is unavailable, explain that limitation and provide a
clearly unvalidated outline if useful; do not invent tool calls or claim solver
validation. The full implementation plan is [here](../hierarchical-planning-design.md).

Read [the tool contract](references/tool-contract.md) when using the planning
service. The names in that reference are proposed, not evidence of availability.

Capture the goal, observable success criteria, time horizon, hard constraints,
preferences, and external commitments. Ask about missing information that changes
the next useful step. Preserve other unknowns explicitly and continue independent
planning. Distinguish facts, user statements, estimates, and scenario assumptions;
attach source references and dates to material claims.

Start at the level needed for the user's decision. Expand near-term work, critical
dependencies, and uncertain sections; leave distant work abstract where appropriate.
An abstract task is never directly executable. A leaf needs explicit prerequisites,
outputs, and completion evidence. If no infrastructure exists, represent the tasks
and resources needed to establish each required capability.

Use revision-bound views. For each section, inspect the parent goal, boundary
requirements and outputs, shared resources, and global hard constraints. Request
expansion when the view reports missing context. Review whether the decomposition
actually serves the goal, whether prerequisites are missing, and whether outputs
meet downstream needs. Tie semantic findings to record IDs and supporting evidence.

Propose bounded changes through the service. Preserve stable IDs and historical
observations. Preview the consequences, inspect diagnostics, then apply permitted
edits against the same revision. On a stale revision, reload the relevant view.
Do not directly edit runtime state or mark tool actions completed yourself.

After a material edit, run analysis and inspect affected boundaries and the global
constraint result. Explain conflicts using the returned constraint IDs and facts.
Do not silently remove a hard requirement, invent a resource, lower a reserve, or
relax a deadline to obtain a feasible result. Explore such changes in labeled
scenarios and present the decision when user authority is needed.

Treat a computed schedule as conditional on its inputs. Report solver termination,
evidence gaps, planning depth, and execution status separately. A solver timeout
means unknown; exhaustion of current decompositions means failure within that
candidate set. Neither proves that no real-world solution exists. A valid graph
and a positive semantic review do not prove that all requirements were discovered.

For material uncertainty, compare explicit scenarios. Keep decisions made before
an observation consistent across branches. Identify what must be researched or
observed before choosing a branch. Reuse existing work when revising and report
the consequences for commitments, cost, timing, resources, and goal coverage.

Use the configured iteration and cost budget. If repeated edits do not resolve a
conflict, preserve the current candidate and return the specific evidence gap or
decision. Do not keep rewriting the plan without measurable progress.

Respect the host's execution boundary. Plan edits and feasibility do not authorize
bookings, purchases, messages, or physical actions. Every executed tool action
uses the normal policy path. Reference and summary views retain their source
restrictions. Human-reported completion and tool-confirmed completion remain
distinguishable in the ledger.

Return the current plan at a useful abstraction level, its assumptions and
constraints, alternative trade-offs, unresolved blockers, and the next decisions
or eligible tasks. When revising, lead with what changed and why. Include links
or IDs that let the user inspect the supporting section and evidence.
