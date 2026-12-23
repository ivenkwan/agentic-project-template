---
name: starburst-trino-hybrid-orchestration
description: Design hybrid and federated analytics using open-source Trino, Starburst Enterprise, or Starburst Galaxy. Use for catalogs and connectors, cross-source federation, hybrid cloud/on-premises access, federated query optimization, pushdown and dynamic filtering, materialization versus live query, lakehouse table access, external workflow orchestration, data-product publication, refresh and cache dependencies, workload/resource-group isolation, fault-tolerant execution, security and access propagation, observability, performance benchmarking, and Trino or Starburst architecture reviews.
---

# Starburst and Trino Hybrid Data Orchestration

Design when data should be queried in place, accelerated, materialized, or moved—and how the resulting workflows are orchestrated and governed. Distinguish open-source Trino from the deployed Starburst product, edition, version, and connector support before using commercial features.

## Workflow

1. **Define workloads and trust boundaries.** Capture consumers, data domains, sources, freshness, latency, concurrency, query shapes, data volumes, source capacity, network paths, residency, security, and cost constraints.
2. **Establish source-of-truth and ownership.** Classify each source as authoritative, replica, cache, materialization, or serving output. Assign catalog, dataset, pipeline, refresh, quality, and access owners.
3. **Choose the access pattern per workload.** Compare live federation, source-side optimization, caching/acceleration, materialized views, curated lakehouse tables, or ingestion/ELT. Do not use federation as the default answer to every integration problem.
4. **Design catalogs and namespaces.** Map connectors, environments, network zones, credentials, metastores, object storage, table formats, naming, metadata, lineage, and lifecycle. Prevent uncontrolled catalog proliferation.
5. **Design query semantics.** Verify connector type mappings, pushdown, dynamic filtering, statistics, transactional support, and SQL behavior. Test timestamp, decimal, null, collation, duplicate, and late-data semantics across sources.
6. **Optimize distributed execution.** Inspect Trino/Starburst plans and relevant source-side plans. Reduce unnecessary scans and network movement, address skew and large cross-source joins, and use selective projection/filtering and suitable materialization.
7. **Design orchestration.** Use an external workflow orchestrator for dependencies, scheduling, retries, backfills, quality gates, and release coordination where required. Define idempotent tasks, watermarks, transactional publication, refresh ordering, and failure recovery.
8. **Design freshness and invalidation.** Align source readiness, materialized-view refresh, cache behavior, metadata/metastore visibility, quality checks, semantic publication, and consumer notifications. Define stale-data behavior explicitly.
9. **Design workload governance.** Apply authentication, authorization, credential handling, access-control propagation, resource groups/queues, workload isolation, concurrency, spill/retry behavior, and cost controls supported by the deployed stack.
10. **Validate and operate.** Benchmark representative workloads and source impact, capture query IDs and source telemetry, test connector/node/network failures, and document scaling, upgrade, recovery, and incident runbooks.

Read [references/hybrid-orchestration-guide.md](references/hybrid-orchestration-guide.md) for federation/materialization and workflow patterns. Read [references/performance-operations-guide.md](references/performance-operations-guide.md) for optimization, security, observability, and the design deliverable.

## Design rules

- Treat Trino as a distributed SQL query engine, not a complete enterprise workflow orchestrator. Use Starburst scheduling/data-product capabilities only where the deployed edition and connector explicitly support them.
- Verify connector-specific behavior in current [Trino connector documentation](https://trino.io/docs/current/connector.html) or [Starburst documentation](https://docs.starburst.io/latest/); support and pushdown vary by connector and release.
- Do not join large, high-change datasets across distant sources without evaluating network transfer, source load, skew, retry behavior, and materialization alternatives.
- Treat pushdown as something to verify from plans and source telemetry, not something to infer from SQL text.
- Do not enable fault-tolerant execution as a generic reliability switch. Verify retry policy, exchange requirements, statement and connector support, and latency implications.
- Separate interactive and batch/heavy workloads through resource governance or separate clusters when their objectives conflict.
- Keep authoritative writes explicit. Avoid uncontrolled multi-catalog writes, dual publication, or retry paths that can duplicate downstream effects.
- Define refresh dependencies across source ingestion, materialization, caching, data quality, and semantic publication; a refreshed object is not necessarily a certified data product.
- Propagate identity and policy deliberately across catalogs and sources. A Trino/Starburst permission check does not prove equivalent source-side enforcement in every impersonation or credential mode.
- Measure total cost, including source load, network egress, exchange/spill storage, materialization, refresh, and idle capacity.

## Required outputs

Adapt depth to the request, but include:

1. Workload, freshness, source-capacity, network, residency, and ownership requirements
2. Catalog/connector/source inventory and trust-boundary design
3. Workload-level federation versus acceleration/materialization/ingestion decision matrix
4. Query-semantics, pushdown, distributed-plan, and benchmark evidence or validation plan
5. Orchestration DAG, idempotency, watermarks, refresh/invalidations, quality gates, and recovery
6. Security, resource governance, workload isolation, and cost design
7. Observability, failure testing, scaling, upgrade, and incident runbooks
8. ADRs with Trino/Starburst version/edition assumptions and unresolved validations

## Quality gate

Reject a design that treats federation as free data integration, lacks source-impact and network analysis, assumes unverified connector behavior, has no refresh lineage or idempotent recovery, leaves cross-source security ambiguous, or cannot explain how interactive and batch workloads meet their service objectives concurrently.
