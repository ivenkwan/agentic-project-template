# Legacy Data Estate Assessment Guide

## Contents

- Evidence collection
- Scoring anchors
- Dependency and consumer analysis
- Interviews and workshops
- Disposition screening
- Assessment deliverable

## Evidence collection

Use the shortest evidence set that can change a decision, then deepen coverage for critical or uncertain areas.

| Evidence | Primary use | Caution |
|---|---|---|
| Database/catalog metadata | Schemas, object types, sizes, owners | Metadata does not prove use or business value |
| Query and audit history | Active objects, users, concurrency, workload patterns | Coverage window, sampling, service accounts, and log retention can distort conclusions |
| Scheduler and orchestration metadata | Job dependencies, frequency, windows, failures | Manual and externally triggered paths may be absent |
| ETL/ELT and SQL source | Transformation rules, complexity, lineage | Generated code and dynamic SQL require runtime corroboration |
| BI/semantic metadata | Metrics, reports, extracts, consumer dependencies | Personal reports and direct connections may be invisible |
| Data-quality results and incidents | Material pain, recurring defects, operational risk | Absence of monitoring is not evidence of good quality |
| Access and classification records | Sensitivity, regulatory scope, privileged paths | Actual permissions can differ from documented roles |
| Cost and capacity records | Run baseline, constrained resources, growth | Shared costs and one-off charges need allocation rules |
| Business ownership and process maps | Criticality, outcomes, reporting cycles | Nominal ownership does not prove current usage |

Record source, extraction time, coverage period, completeness, and confidence for each evidence set. Avoid copying sensitive row data into assessment artifacts unless authorized.

## Scoring anchors

Use these anchors with `score_inventory.py`. Scores support relative screening only; calibrate them against several known representative assets before using them for prioritization.

| Dimension | 0 | 2 | 4–5 |
|---|---|---|---|
| Business criticality | No identified business use | Supports an internal operational process | Enterprise, customer, financial, safety, or regulatory impact |
| Usage intensity | No observed use | Periodic team-level use | Frequent, cross-enterprise, or peak-critical use |
| Code complexity | Simple select/load | Multi-step joins and business rules | Deep procedural logic, dynamic behavior, custom functions, or extensive exception paths |
| Technical debt | Documented, modular, supported | Some duplication or outdated patterns | Fragile, undocumented, duplicated, unsupported, or tightly coupled |
| SLA criticality | No defined service expectation | Business-hours recovery acceptable | Strict freshness, availability, recovery, or regulatory deadline |
| Sensitivity | Public/non-sensitive | Internal/confidential | Regulated, highly restricted, residency-bound, or material privacy impact |
| Quality risk | Stable, monitored, trusted | Known manageable issues | Frequent/material defects, poor observability, or disputed definitions |

Derive additional normalized inputs rather than inventing ordinal labels:

- `consumer_score = min(5, log2(1 + consumer_count))`
- `dependency_score = min(5, log2(1 + dependency_count))`
- `volume_score = min(5, log10(1 + data_volume_gb))`

The utility calculates:

- **Criticality:** 45% business criticality, 25% usage, 20% SLA, 10% consumer reach.
- **Complexity:** 40% code complexity, 25% technical debt, 20% dependency breadth, 15% volume.
- **Risk:** 30% sensitivity, 25% quality risk, 25% SLA, 20% dependency breadth.

Use evidence confidence (`high`, `medium`, `low`) to describe input support. Do not hide uncertainty by multiplying scores by confidence.

## Dependency and consumer analysis

Create edges with type and provenance, for example:

`source -> extract -> staging job -> table -> transformation job -> semantic metric -> report -> business consumer`

Include:

- Shared jobs, dimensions, lookup files, functions, service accounts, and schedules
- Cross-database, cross-platform, API, file, message, and manual dependencies
- Read versus write relationships
- Runtime versus design-time lineage
- Peak-cycle and on-demand paths
- Consumer criticality, owner, and cutover constraints

Flag cycles and strongly connected components for manual treatment; do not break them arbitrarily. Treat shared components as potential foundation or coexistence items.

## Interviews and workshops

Ask questions that resolve evidence gaps:

1. Which business outcomes would fail if this data were late, wrong, or unavailable?
2. Which periods create peak workload or heightened scrutiny?
3. Which reports, metrics, extracts, and downstream systems are contractually or regulatorily required?
4. Where do users reconcile or correct outputs outside the platform?
5. Which definitions are disputed or intentionally different by domain?
6. Which assets are retained only for audit, legal hold, or occasional investigation?
7. Which changes are already planned in source systems or business processes?
8. Who can approve semantic differences, cutover, residual risk, and decommissioning?

Avoid asking stakeholders to estimate migration effort object by object before dependencies and dispositions are known.

## Disposition screening

| Candidate | Screening signal | Required verification |
|---|---|---|
| Retire | No observed use and no consumers | Peak-cycle use, legal/audit retention, owner confirmation, hidden interfaces |
| Archive | Rare access with retention obligation | Access pattern, retrieval service, legal hold, format longevity |
| Retain | Current platform remains fit | Cost, risk, supportability, integration implications |
| Rehost | Urgent datacenter/platform exit with low change appetite | Compatibility, cloud operating cost, technical-debt carryover |
| Replatform | Similar target model with managed-service benefit | Semantic and operational compatibility, code conversion, egress |
| Refactor | Valuable workload with material structural debt | Target patterns, regression scope, skill and delivery capacity |
| Rebuild | Obsolete model or business process requires redesign | Business engagement, semantic baseline, coexistence and transition |
| Replace | Commercial/SaaS capability better fits the need | Data portability, process fit, integration, controls, exit terms |

## Assessment deliverable

Use this default structure:

1. **Executive summary:** material findings, decisions, and immediate actions
2. **Scope and evidence:** systems, domains, periods, coverage, confidence
3. **Business and consumer map:** capabilities, owners, critical outputs, service levels
4. **Current-state architecture:** data, processing, orchestration, consumption, controls
5. **Inventory and dependency findings:** shared components, cycles, orphaned assets
6. **Workload and risk findings:** peaks, complexity, quality, security, operations
7. **Disposition portfolio:** candidates, rationale, evidence, confidence, verification
8. **Modernization baseline:** current cost/pain measures with units and assumptions
9. **Options for next stage:** architecture discovery, targeted proof, further evidence collection
10. **Appendices:** scored inventory, evidence register, glossary, interview log, unknowns

Include a one-page decision view for executives and traceable detailed tables for architects and delivery leads.
