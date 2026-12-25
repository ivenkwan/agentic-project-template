# Deliverable templates

Adapt detail to engagement size. Keep observed facts separate from assumptions and recommendations.

## Assessment or migration plan

```markdown
# [System] Rust modernization assessment

## Executive decision
[Recommended action, feasibility, largest constraint, and immediate next decision.]

## Scope and compatibility target
[In scope, out of scope, source/runtime versions, platforms, and exact/intended/changed behavior target.]

## Evidence base
[Repositories/builds/tests inspected, runtime evidence, inventory summary, and evidence gaps.]

## System and contract map
[Entry points, components, data ownership, external dependencies, public contracts, and operational path.]

## Semantic risk register
| Risk | Evidence | Impact | Likelihood | Control | Owner/status |
|---|---|---|---|---|---|

## Proposed Rust architecture
[Boundaries, ownership, errors, concurrency, FFI, dependencies, and key decision records.]

## Migration slices
| Slice | Legacy seam | Rust outcome | Verification | Rollback | Exit criteria |
|---|---|---|---|---|---|

## Verification and performance plan
[Characterization, differential/contract tests, safety tooling, baseline, and benchmark method.]

## Cutover and retirement
[Flags, shadow/canary, telemetry, acceptance/rollback triggers, observation window, and retirement gate.]

## Estimate and assumptions
[Range by slice, included/excluded work, assumptions, dependencies, and confidence.]

## Decisions required
[Only decisions that materially affect safety, scope, cost, or schedule.]
```

## Implementation handoff

```markdown
# [Slice] implementation handoff

## Outcome
[What changed and what is deployable now.]

## Compatibility result
[Preserved contracts, intentional changes, unresolved differences, and temporary adapters.]

## Implementation map
[Rust modules, legacy touchpoints, ownership/concurrency/error decisions, and configuration.]

## Verification evidence
| Check | Environment/command | Result | Coverage or limitation |
|---|---|---|---|

## Performance evidence
[Baseline/new measurements and setup, or “not measured”; never omit the setup for numeric claims.]

## Unsafe and dependency changes
[New/changed entries, rationale, and review status.]

## Deployment and rollback
[Flag/cohort, telemetry, acceptance and rollback triggers, data implications, and rollback test.]

## Remaining work
[Known limitations, deferred cleanup, retirement conditions, and next slice.]
```

## Migration ledger

Maintain one row per meaningful contract or risk; split rows rather than hiding multiple issues together.

```markdown
| ID | Slice | Contract/behavior | Legacy evidence | Rust location | Verification | Difference | Unsafe/FFI | Rollback | Status |
|---|---|---|---|---|---|---|---|---|---|
```

Recommended statuses: `unverified`, `in-progress`, `verified`, `approved-difference`, `blocked`, `retired`.

## Code-review findings

Lead with findings, ordered by severity. Omit empty categories.

```markdown
## Findings

### [P0–P3] [Concrete defect]
- **Location:** [file:line or symbol]
- **Trigger:** [input/state/interleaving that exposes it]
- **Impact:** [correctness, security, data, availability, or compatibility consequence]
- **Correction:** [specific design/code change]
- **Missing test:** [test that would prevent recurrence]

## Assumptions and evidence gaps
[Only material items.]

## Residual risks and recommended gate
[What must pass before merge/deploy.]
```

Use severity by consequence and reachability: P0 for active catastrophic exposure, P1 for release-blocking correctness/security/data risk, P2 for material but bounded risk, and P3 for low-impact maintainability issues. Explain uncertainty rather than overstating it.
