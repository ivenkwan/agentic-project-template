# Starburst and Trino Hybrid Orchestration Guide

## Contents

- Deployment and catalog contract
- Federation versus materialization
- Workflow and refresh design
- Data products and writes
- Hybrid architecture deliverable

## Deployment and catalog contract

Record whether the target is open-source Trino, Starburst Enterprise, or Starburst Galaxy, including version/edition, deployment model, coordinator/worker topology, catalogs/connectors, metastores, object storage, external orchestrator, identity/access system, and observability stack.

Build a catalog contract per connection:

| Field | Required decision |
|---|---|
| Purpose/owner | Domain, consumers, environment, technical and data owners |
| Source | System, version, location/network zone, authoritative status |
| Connector | Exact connector and deployed support limitations |
| Identity | User/service credential, impersonation/pass-through, secrets owner |
| Data scope | Schemas/tables exposed, classification, residency, exclusions |
| Workload | Interactive/batch, expected concurrency, scan and result sizes |
| Source impact | Connection/query limits, pushdown capacity, operational windows |
| Semantics | Types, timestamps, decimals, nulls, collation, transaction behavior |
| Service | Freshness, availability, recovery, maintenance, escalation |
| Evidence | Connector documentation, plans, benchmarks, access tests |

Separate development/test/production catalogs and credentials. Avoid broad “all sources to all users” catalog design. Use stable names that communicate environment, domain/source, and purpose without exposing secrets.

## Federation versus materialization

Choose per workload, not per organization:

| Pattern | Best fit | Main constraints and controls |
|---|---|---|
| Live federated query | Fresh data, moderate scan/join, capable source, acceptable network/source load | Source availability/latency, pushdown, network, concurrency, inconsistent snapshots |
| Source-optimized query | Source can filter/aggregate close to data | Connector pushdown verification, source-specific semantics |
| Cache/acceleration | Repeated reads, reusable working set, product support | Warm-up, invalidation, staleness, storage, edition-specific behavior |
| Materialized view | Stable repeated transformation/aggregation with refresh need | Refresh ownership, incremental correctness, storage, stale publication |
| Curated lakehouse table | Repeated heavy transformation, history, open access, multiple engines | Ingestion pipeline, table format/metastore, schema/lineage, cost |
| Full ingestion/replica | Source isolation, local performance, complex history or high availability | Change capture, reconciliation, duplication, retention, operational cost |

For cross-source joins, define the consistency point. Simultaneous live queries do not imply a transactional snapshot across independent systems. If a consistent financial or regulatory snapshot is required, materialize aligned extracts or use another explicit consistency design.

Reject or redesign large federated joins when scans, shuffles, source limits, or retries threaten either platform. Candidate remedies include source pre-aggregation, selective filters, smaller curated dimensions, colocated staging, materialization, and separate batch pipelines.

## Workflow and refresh design

Use an external orchestrator when the solution needs general DAGs, cross-system dependencies, backfills, quality gates, approvals, or coordinated release. Trino executes SQL; it does not supply the complete workflow state machine.

Model every task with this contract:

- Task ID, owner, inputs, outputs, SQL/code version, timeout, and resource class
- Source snapshot/watermark and expected freshness
- Idempotency key, commit/publish behavior, retry classification, and deduplication
- Quality checks, quarantine behavior, reconciliation, and acceptance rule
- Backfill parameters, replay/checkpoint behavior, and downstream invalidation
- Alert, runbook, rollback/forward recovery, and consumer notification

A typical curated-product DAG is:

```text
source readiness
  -> aligned extract or source validation
  -> staged transformation
  -> data-quality and reconciliation gates
  -> atomic publish/refresh
  -> metadata/cache/materialization validation
  -> semantic/data-product publication
  -> consumer notification and freshness observation
```

Do not mark a dataset ready merely because a SQL statement completed. Publication requires expected data, schema, quality, access, and refresh state.

### Refresh and invalidation contract

For every view/materialization/cache/product, document:

- Upstream dependencies and maximum allowed source ages
- Full versus incremental refresh logic and monotonic-watermark assumptions
- Late-arriving corrections, deletes, restatements, and backfill triggers
- Refresh overlap locking and behavior after missed intervals
- Atomicity of new-version publication and handling of failed partial refreshes
- Cache/metastore visibility, invalidation/republish actions, and consumer stale-data policy
- Lineage, freshness metrics, owner, and escalation path

An incremental column is safe only when its monotonicity and late-data behavior match the refresh logic. A date used for grouping is not automatically a safe incremental watermark.

## Data products and writes

When supported by the deployed Starburst edition, data products can package governed views/materialized views, ownership, descriptions, and publication workflows. Verify catalog support, refresh capabilities, SQL validation, definer/invoker behavior, privileges, pending-change/republish behavior, and Data Products as Code compatibility for the deployed release. Do not project these capabilities onto open-source Trino.

Treat published products as contracts:

- Stable names, grain, columns, types, semantics, and sample queries
- Owners, domain, classification, quality, freshness, and version/change policy
- Access tests for publisher, viewer owner, consumer role, and source credentials
- Import/export or code review, validation, publication, and rollback procedures
- Deprecation and consumer migration rather than silent breaking changes

For writes through Trino/Starburst, verify connector statement support, transaction semantics, retry behavior, fault-tolerant execution compatibility, and target atomicity. Prefer a single authoritative target and controlled staging-to-publish flow. Avoid uncoordinated writes to multiple catalogs and automatic retries of non-idempotent statements.

Use [Trino documentation](https://trino.io/docs/current/) and [Starburst documentation](https://docs.starburst.io/latest/) for deployed capabilities.

## Hybrid architecture deliverable

1. Workload/source/consumer and trust-boundary inventory
2. Deployment/version/edition and catalog/connector contracts
3. Access-pattern decision matrix with consistency and source-impact analysis
4. Source-to-consumer lineage and authoritative ownership map
5. Orchestration DAGs, task contracts, watermarks, quality and publication gates
6. Refresh/invalidations, backfill/replay, and stale-data policies
7. Security, workload governance, cost, and observability designs
8. Benchmark/failure evidence and operational runbooks
9. ADRs, product limitations, and remaining validation actions
