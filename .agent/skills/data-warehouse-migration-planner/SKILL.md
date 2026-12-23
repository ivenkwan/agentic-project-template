---
name: data-warehouse-migration-planner
description: Plan and govern legacy data warehouse and analytical platform migrations. Use for migration strategy and disposition, migration-unit definition, dependency-aware wave planning, SQL/ETL/stored-procedure conversion, full and incremental data movement, CDC and backfills, BI and downstream-consumer transition, dual running, cutover and rollback, delivery estimation, team/RACI planning, hypercare, and legacy decommissioning across warehouse, lakehouse, cloud, on-premises, and hybrid estates.
---

# Data Warehouse Migration Planner

Turn an assessed estate and approved target direction into an executable, dependency-aware migration plan. Preserve business continuity and make consumer transition, validation, rollback, and decommissioning explicit.

## Workflow

1. **Confirm inputs and constraints.** Establish inventory coverage, dependencies, target decisions, critical consumers, service levels, control requirements, available windows, team capacity, and unresolved assumptions.
2. **Assign dispositions.** Choose retain, retire, archive, replace, rehost, replatform, refactor, or rebuild per coherent workload or migration unit. Record rationale, owner, confidence, and expected benefit.
3. **Define migration units.** Include source extracts, data, transformations, orchestration, tests, security, semantic objects, reports, interfaces, runbooks, and acceptance owners. Avoid table-only units when consumers or dependencies span them.
4. **Build the roadmap.** Include Wave 0 foundations, a representative pilot, scale waves, consumer cutovers, legacy exit, and decommissioning. Sequence shared foundations and dependencies before dependents.
5. **Design data movement.** Select snapshot, full-plus-incremental, CDC, file transfer, or hybrid movement. Define consistency points, watermarks, deletes, late data, backfills, replay, idempotency, bandwidth, encryption, reconciliation, and failure recovery.
6. **Plan code conversion.** Inventory SQL, procedures, ETL mappings, scripts, UDFs, schedulers, and BI logic. Use automation where helpful, then review semantic differences and anti-patterns manually.
7. **Plan consumer transition.** Cover semantic models, reports, extracts, APIs, data shares, downstream applications, access, training, communication, and support.
8. **Define dual-run, cutover, and rollback.** Specify entry/exit gates, freeze or change-management rules, owners, timings, decision authority, validation evidence, rollback triggers, and recovery steps.
9. **Estimate and mobilize.** Use ranges tied to migration-unit drivers and assumptions. Define team topology, RACI, environments, tooling, critical path, dependency owners, and reporting cadence.
10. **Plan legacy exit.** Set stability and retention periods, archive and legal-hold treatment, consumer verification, schedule disablement, access revocation, resource release, and benefits measurement.

Read [references/migration-guide.md](references/migration-guide.md) for disposition and conversion patterns, wave and cutover checklists, estimation guidance, and the roadmap deliverable structure.

## Draft wave generation

For structured component and dependency data, use:

```bash
python3 scripts/build_migration_waves.py components.csv --max-wave-effort 120 --output-dir wave_output
```

The script validates IDs and dependencies, detects cycles, holds not-ready components, respects per-wave effort capacity, and emits a draft wave plan plus JSON summary. Read the script header for the CSV schema. Treat output as a scheduling seed: review business grouping, shared environments, consumer availability, risk, and team topology before approval.

## Planning rules

- Do not default to big-bang cutover or universal lift-and-shift.
- Pilot a thin end-to-end slice that exercises real semantic, integration, security, performance, and consumer risk.
- Keep dependencies in an earlier wave than their dependents in draft schedules unless a controlled coexistence design says otherwise.
- Treat translated code as untrusted until static review and differential tests establish behavior.
- Check data types, null semantics, collations, time zones, rounding, implicit casts, window functions, procedural logic, optimizer behavior, and error handling.
- Include backfill and replay design before production loading; do not add them after failures occur.
- Prevent both legacy and target write paths from creating divergent authoritative states; define the system of record at every transition point.
- Time-box dual running and attach measurable exit criteria.
- Do not release decommissioning savings before consumers, jobs, access, archives, and infrastructure are verifiably retired.
- Separate one-time migration cost, recurring run cost, dual-run cost, and cost of delayed exit.

## Required outputs

Adapt depth to the request, but include:

1. Disposition matrix and migration-unit catalog
2. Dependency-aware roadmap and wave plan
3. Data movement, code conversion, consumer transition, and coexistence designs
4. Test and acceptance linkage for every migration unit
5. Cutover, rollback, hypercare, and decommissioning runbooks
6. Estimate ranges, assumptions, capacity, RACI, critical path, and reporting controls
7. Risk register with owners, triggers, mitigations, and fallback actions
8. Explicit decisions and inputs required before the next gate

## Quality gate

Do not approve a wave with unidentified consumers, unresolved upstream dependencies, no acceptance owner, no reconciliation baseline, unclear system-of-record behavior, infeasible cutover timing, or an unaddressed rollback/decommissioning requirement.
