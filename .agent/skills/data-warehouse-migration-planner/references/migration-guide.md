# Data Warehouse Migration Planning Guide

## Contents

- Disposition and migration units
- Roadmap and wave design
- Data movement and coexistence
- Code conversion
- Consumer transition
- Cutover, rollback, and decommissioning
- Estimation and governance

## Disposition and migration units

Choose disposition using business value, current fitness, urgency, technical debt, control requirements, target fit, and transition cost.

| Disposition | Appropriate when | Main trap |
|---|---|---|
| Rehost | Infrastructure exit dominates and platform behavior can remain | Recreating legacy constraints at a new operating cost |
| Replatform | Target offers meaningful managed/platform benefit with compatible semantics | Underestimating SQL, scheduler, security, and operational differences |
| Refactor | Business logic remains valuable but structure or processing needs change | Translating syntax without redesigning reliability and performance |
| Rebuild | Business capability or information model needs fundamental redesign | Losing embedded rules and historical behavior |
| Replace | A product better supports the business capability | Ignoring process change, integration, portability, and data history |
| Retire/archive | No active need or retention-only need | Missing peak, legal, audit, or indirect consumer usage |
| Retain | Current solution remains fit and transition cost is unjustified | Allowing retain to become an unreviewed permanent exception |

Define a migration unit as a coherent acceptance and cutover boundary. Include:

- Business capability, owner, consumers, and service levels
- Sources, datasets, transformation code, orchestration, and shared dependencies
- Target model and source-to-target mappings
- Security, quality, lineage, and observability requirements
- Full/incremental loads, backfills, and reconciliation
- BI/semantic/API/extract changes
- Operational runbooks, training, cutover, rollback, and sign-off

## Roadmap and wave design

### Wave 0 — foundations

Establish environments, connectivity, identity, deployment, observability, metadata, quality, test harnesses, migration tracking, and operational support. Build only foundations required by near-term waves; avoid a multi-quarter platform program with no consumer outcome.

### Pilot — representative thin slice

Select a slice with real business value and representative risk: nontrivial transformations, an actual consumer, incremental behavior, security, reconciliation, and operational handover. Avoid choosing only the simplest table.

### Scale waves

Sequence using upstream dependencies, business readiness, consumer windows, team capacity, shared components, and risk. Keep each wave small enough to govern but coherent enough to deliver an outcome. Define coexistence for dependencies that cannot move in strict order.

Every wave needs entry and exit gates:

- **Entry:** scope stable enough, owners assigned, dependencies known, target patterns ready, mappings baselined, acceptance criteria agreed.
- **Exit:** data/semantic/security/performance/operations evidence accepted, consumers cut over, defects dispositioned, runbooks active, rollback or fallback current.

## Data movement and coexistence

For each migration unit, document:

1. Initial snapshot consistency point and historical depth
2. Incremental mechanism, watermark, event ordering, and delete behavior
3. Expected transfer duration, bandwidth, encryption, and retry behavior
4. Reconciliation points and load-publish transaction boundary
5. Late-arriving data, corrections, restatements, and backfills
6. Replay/idempotency behavior and checkpoint recovery
7. System of record and permitted write paths during coexistence
8. Reverse flow or fallback requirements, if any
9. Data retention and lawful handling of migration copies

A dual run is not simply running two stacks indefinitely. Define compared outputs, business periods, cost owner, maximum duration, exit criteria, and prevention of duplicate downstream actions.

## Code conversion

Maintain a conversion inventory by object and rule category. For each item record automated conversion status, manual redesign, reviewer, test linkage, and accepted differences.

Check at least:

- Numeric precision, integer division, rounding, overflow, and implicit casts
- Null propagation, empty strings, boolean behavior, and three-valued logic
- Collation, case sensitivity, sorting, comparison, and duplicate handling
- Date/time types, time zones, daylight-saving transitions, calendars, and intervals
- Join semantics, outer joins, anti-joins, window ordering, and nondeterministic ties
- Aggregate behavior, distinct handling, grouping sets, and floating-point order sensitivity
- Stored procedures, control flow, temporary state, transactions, and exceptions
- UDFs, external libraries, file paths, secrets, and environment dependencies
- Merge/upsert, delete, SCD, sequencing, and late-arriving dimension behavior
- Optimizer hints, indexes, partitioning, distribution, materialization, and workload management
- Scheduling, dependencies, retries, alerts, and backfill parameters

Do not preserve legacy anti-patterns merely because conversion tooling supports them. Do not redesign behavior silently either; link deliberate changes to approved requirements.

## Consumer transition

Inventory and assign every consumer path:

- Enterprise and personal reports
- Semantic models, measures, calculations, and scheduled refreshes
- Extracts, files, APIs, data shares, notebooks, and analytical sandboxes
- Downstream operational or regulatory applications
- User/service identities, entitlements, and network paths
- Training, support, communication, and cutover communications

Require consumer-specific acceptance and fallback. Update documentation and connection configuration through controlled deployment rather than informal user instructions alone.

## Cutover, rollback, and decommissioning

A cutover runbook should include:

- Scope, decision authority, command structure, timeline, and communication channels
- Preconditions and evidence checkpoints
- Final source watermark and change/freeze rules
- Load, reconciliation, security, smoke-test, and consumer-switch steps
- Go/no-go decisions and named approvers
- Rollback triggers, point of no return, fallback data flow, and recovery verification
- Hypercare ownership, monitoring, and escalation

Rollback must be technically possible within the stated window and tested at a representative level. If reversal is not possible after a defined point, state that explicitly and design forward recovery.

Decommission only after:

1. Required stability and business cycles complete.
2. All consumers and schedules are verified off legacy.
3. Data and audit archives satisfy retention, legal hold, and retrieval needs.
4. Write paths, interfaces, service accounts, and privileged access are disabled as approved.
5. Cost-bearing resources and licenses are released or reassigned with evidence.
6. Ownership, documentation, and incident routing are active on the target.

## Estimation and governance

Estimate by migration-unit drivers, not object counts alone. Include:

- Discovery/mapping, conversion/redesign, historical load, incremental/CDC, testing, consumer transition, security, operations, cutover, and hypercare
- Rework for code complexity, undocumented rules, data defects, environment constraints, and dependency coupling
- Dual-run infrastructure and support
- Business availability and approval lead time
- Contingency linked to named uncertainties

Provide optimistic/most-likely/pessimistic ranges or another explicit range method. Record exclusions and update estimates after the pilot using measured conversion and validation rates.

Use a RACI or equivalent ownership model for architecture, data engineering, source teams, business data owners, BI, security, infrastructure, QA, operations, release, and decommissioning. Track decision latency and external dependencies as plan risks, not administrative details.
