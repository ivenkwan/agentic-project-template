# Starburst and Trino Performance and Operations Guide

## Contents

- Query and source-plan analysis
- Resource governance and failure behavior
- Security and observability
- Benchmark and review checklist

## Query and source-plan analysis

Capture SQL, catalog/schema versions, connector properties affecting behavior, data shape, source statistics, concurrent load, network path, and query ID before tuning.

Use plan inspection appropriate to the deployed version, for example:

```sql
EXPLAIN (TYPE DISTRIBUTED)
SELECT customer_region, SUM(net_amount)
FROM analytics.sales.customer_orders
WHERE order_date >= DATE '2026-01-01'
GROUP BY customer_region;
```

`EXPLAIN ANALYZE` executes the statement and collects runtime information; use it only when execution cost, writes, and production impact are controlled. Compare logical/distributed plans with actual runtime and source-side evidence.

Review:

- Selected/projected columns and filter/selectivity
- Connector pushdown of projection, filters, aggregation, limit/top-N, and joins where supported
- Dynamic filtering and whether it benefits the actual join
- Join order/strategy, build-side size, broadcast versus partitioned distribution, and skew
- Exchange/shuffle volume, network distance, partition count, and data compression
- Sort/aggregation memory, spill, temporary/exchange storage, and result-set size
- Table/file layout, small files, partitioning, statistics, and object-store request patterns
- Source query duration, concurrency, throttling, and connection limits

Do not infer pushdown from the presence of a simple predicate. Confirm with connector documentation, Trino/Starburst plans, and source logs/explain output. Check type casts and functions that can change pushdown or null semantics.

For large cross-source joins, compare the current plan with selective materialization or source pre-aggregation. Optimize total elapsed time and total system impact, not only Trino worker CPU.

## Resource governance and failure behavior

Classify workloads into interactive, scheduled BI, ad hoc, batch transformation, refresh, and administrative tasks. Define concurrency, queueing, memory/CPU expectations, runtime limits, priority, and ownership for each.

Use resource groups/queues or separate clusters where supported and justified. Prevent a heavy backfill or materialized refresh from starving latency-sensitive dashboards. Measure queue wait separately from execution time.

For fault-tolerant execution:

- Record the retry policy and exchange-manager/storage design
- Verify statement and connector support for the deployed version
- Compare query-level and task-level retry implications
- Test worker loss, exchange storage failure, large result sets, and non-idempotent writes
- Measure additional latency/storage/network and ensure sensitive spooled data is protected

See [Trino fault-tolerant execution](https://trino.io/docs/current/admin/fault-tolerant-execution.html) and [resource groups](https://trino.io/docs/current/admin/resource-groups.html), then check corresponding Starburst release documentation.

Document coordinator, worker, metastore, object-store, source, network, and orchestrator failure behavior separately. Do not assume product-specific HA or automatic recovery without deployment evidence. Retry classification must distinguish syntax/access/data errors from transient infrastructure failures.

## Security and observability

### Security review

- Authentication, group/role mapping, and administrator separation
- Catalog/schema/table/column privileges and data-product permissions
- Impersonation, credential pass-through, shared service accounts, and source-side enforcement
- Row/column filtering or masking where supported and tested
- Definer/invoker view behavior and ownership after republish
- Secrets storage, TLS/network zones, audit logs, query text/result sensitivity
- Exchange/spill/materialized data, object storage, exports, and test environments
- Permitted and denied cases for every identity path and consumer class

A user allowed to query a view must not unintentionally gain broader source access through owner credentials, and a restricted user must not be denied by an untested impersonation mismatch. Test both directions.

### Observability

Trace one workload across:

`orchestrator task -> Trino/Starburst query ID -> stages/tasks -> connector/source query -> target/publication -> consumer`

Monitor query/queue latency, failures/retries, scanned data, spill/exchange, CPU/memory, source load, network, refresh age, data quality, and publication status. Retain query IDs and SQL versions in orchestration logs and data-quality evidence.

Alert on service-level symptoms and assign owners. Avoid alerts on every failed query when user syntax errors or expected source rejections are not operational incidents.

## Benchmark and review checklist

Benchmark representative workloads with normal and adverse cases:

- Small interactive lookups and wide dashboard scans
- Concurrent BI bursts and ad hoc heavy queries
- Large same-source and cross-source joins with skew
- Materialized refresh/backfill concurrent with interactive use
- Cold/warm caches and metadata/object-store latency
- Source throttling/unavailability and network degradation
- Worker/coordinator/metastore/exchange failures according to deployment design
- Backfills, retries, replay, and duplicate task submission

Capture latency percentiles, queue time, throughput, data scanned/shuffled, spill, source impact, refresh freshness, errors, and total cost. Include before/after plans and configurations for every optimization.

### Design review checklist

- [ ] Product/edition/version and connector assumptions verified
- [ ] Source-of-truth and snapshot/consistency requirements explicit
- [ ] Federation/materialization/ingestion choice justified per workload
- [ ] Source capacity, network, egress, and source-side pushdown evidenced
- [ ] Timestamp, decimal, null, collation, duplicate, and late-data semantics tested
- [ ] Orchestration tasks idempotent with aligned watermarks and publication gates
- [ ] Refresh dependencies, stale behavior, invalidation, and backfills defined
- [ ] Interactive/batch isolation and retry/exchange behavior validated
- [ ] Identity, impersonation, view ownership, and source access tested positively and negatively
- [ ] End-to-end query/task lineage, runbooks, and failure drills complete

### Design pack structure

1. Workload and source/catalog contract
2. Access-pattern and consistency decision matrix
3. Plans, source telemetry, benchmarks, and optimization decisions
4. Orchestration, refresh, publication, and recovery design
5. Security and resource-governance matrices
6. Observability, SLOs, cost, and capacity model
7. Failure/upgrade/incident runbooks
8. ADRs, unresolved product-specific assumptions, and next actions
