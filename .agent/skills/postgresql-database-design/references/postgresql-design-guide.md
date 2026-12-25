# PostgreSQL Database Design Guide

## Contents

- Workload and invariants
- Relational and physical modeling
- Indexing and query plans
- Partitioning and lifecycle
- Transactions, MVCC, and concurrency
- Security and operability

## Workload and invariants

Build a query/write portfolio before DDL:

| Workload | Required evidence |
|---|---|
| High-frequency lookup | Key, filter, projection, concurrency, latency percentile |
| List/search | Predicates, sort, pagination, selectivity, result size |
| Insert/update | Rate, batch size, conflict handling, transaction scope |
| Aggregation/reporting | Data range, grouping, freshness, concurrency with writes |
| Retention/archival | Delete window, legal hold, reclaim/archival behavior |
| Background jobs | Lock scope, batching, retries, interaction with online traffic |

Record invariants as testable statements, for example: “An order must reference exactly one active customer,” “A ledger must balance per transaction,” or “A tenant can never read another tenant’s rows.” Map each invariant to a constraint, transaction, privileged operation, or compensating control.

## Relational and physical modeling

- Normalize until business entities and invariants are clear; denormalize for a measured access need with an owned synchronization strategy.
- Document key choice, optionality, cardinality, delete behavior, temporal semantics, and ownership for every relationship.
- Use `numeric(p,s)` for exact decimal quantities, appropriate integer types for bounded whole numbers, and explicit precision/unit conventions.
- Prefer `timestamptz` for absolute instants across time zones; use `timestamp` only when deliberately storing a local civil time without zone conversion. Use `date` for calendar dates.
- Prefer identity/generated mechanisms supported by the deployed version for surrogate keys; evaluate UUIDs for distributed creation, index locality, and storage rather than treating them as universally better.
- Use domains, enums, lookup tables, or check constraints based on whether allowed values are stable, shared, extensible, or require referential integrity.
- Use JSONB with a documented schema/version and validation strategy for variable attributes. Promote stable, constrained, highly queried attributes to relational columns when evidence supports it.

Illustrative constraint-first DDL—adapt types and rules to the domain:

```sql
CREATE SCHEMA sales;

CREATE TABLE sales.customer_order (
    order_id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id    bigint NOT NULL,
    order_status   text NOT NULL,
    ordered_at     timestamptz NOT NULL DEFAULT now(),
    total_amount   numeric(19,4) NOT NULL CHECK (total_amount >= 0),
    currency_code  char(3) NOT NULL,
    CONSTRAINT order_status_valid
        CHECK (order_status IN ('draft', 'placed', 'cancelled'))
);

-- Add the foreign key after confirming the referenced customer table,
-- delete/update behavior, indexing, and migration sequence.
```

Avoid broad `ON DELETE CASCADE` rules without lifecycle analysis. Index foreign-key columns when parent updates/deletes or child joins require it; PostgreSQL does not create every needed child-key index automatically.

## Indexing and query plans

Create an index decision record per important query:

| Decision | Evidence to capture |
|---|---|
| Predicates and joins | Actual SQL, constants/parameters, selectivity |
| Ordering/pagination | Sort keys, direction, keyset versus offset behavior |
| Composite column order | Equality, range, sort, and grouping usage; validate with plans |
| Partial/expression index | Stable predicate/expression and query equivalence |
| Included columns | Index-only visibility benefit versus width/write cost |
| Specialized index | JSONB/full-text/spatial/range need and operator support |
| Cost | Write amplification, storage, cache pressure, maintenance |

Review `EXPLAIN` for intended access paths and `EXPLAIN (ANALYZE, BUFFERS)` where safe for measured behavior. Compare estimated versus actual rows, join strategy, loops, sort/spill, buffers, parallel behavior, and timing. Use production-like scale and parameter selectivity; generic plans can differ when values are unknown.

Do not “tune to the plan” by adding indexes indefinitely. Check statistics, data skew, stale estimates, query shape, row width, vacuum/visibility, cache conditions, and workload concurrency. Keep before/after SQL, plans, data shape, and configuration as evidence.

## Partitioning and lifecycle

Partition only for defined benefits: pruning, retention drops, localized maintenance, data placement, or manageable batch operations.

Document:

- Key and granularity, expected partition count, and rows/size per partition
- Query predicates and expected pruning at planning/execution time
- Primary/unique constraint implications; unique constraints on partitioned tables must include partition-key columns
- Foreign-key and trigger behavior for the deployed version
- Default partition policy and monitoring for unexpected rows
- Future partition creation, failed/missing partition alerts, attachment/detachment locking
- Retention, archive, restore, and rebalancing procedures

Test many-partition planning overhead and operational tooling. Keep inheritance-based table inheritance separate from declarative partitioning decisions; do not mix patterns casually.

## Transactions, MVCC, and concurrency

For each critical transaction, list statements, locks, external calls, isolation, expected anomalies prevented, retries, and maximum duration.

- Use the weakest isolation that still prevents unacceptable anomalies, and justify when stronger isolation is needed.
- Handle deadlocks and serialization failures with bounded, jittered retries and idempotent effects.
- Keep external API calls, message publication, and long computations outside database transactions where possible.
- For read-modify-write flows, compare atomic updates, row locks, optimistic version checks, and serializable execution based on contention.
- Treat `SELECT ... FOR UPDATE SKIP LOCKED` job queues as a specific pattern requiring retry, visibility, vacuum, poison-message, and operational design—not a universal broker replacement.
- Use an outbox or equivalent atomic handoff when a database commit and external message must not diverge.

Account for MVCC: updates/deletes create dead row versions, long transactions can delay cleanup, and hot update/delete workloads need vacuum and bloat monitoring. Avoid long-lived idle transactions and cross-shard assumptions within a single PostgreSQL database.

## Security and operability

### Security

- Separate owner, migration, application read/write, reporting, and support roles; avoid daily use of owner or superuser roles.
- Manage schema usage, object privileges, default privileges, function execution, and search paths together.
- Test RLS with application roles, table owners, superusers/`BYPASSRLS`, security-definer functions, views, and maintenance paths. Use `FORCE ROW LEVEL SECURITY` only with an explicit owner-access design.
- Keep tenant predicates in every relevant policy and test both permitted and denied cases. Do not leak through error messages, timing, unprotected extracts, or logs.

### Operability

Include:

- Autovacuum/analyze behavior by hot table, bloat and dead-tuple trends, long transactions, and replication-slot retention
- Connection limits and pooling compatibility with prepared statements, session state, and transaction behavior
- Monitoring for latency, locks, WAL/replication, checkpoints, disk, cache, temporary files, and query regressions
- Primary/replica topology, synchronous boundaries, failover ownership, fencing, and client reconnection
- Base backups plus WAL/PITR where required, encryption, immutable/offsite copies, restore drills, and measured RTO/RPO
- Expand/migrate/contract schema releases, batched backfills, concurrent index strategies where supported, lock timeouts, and forward recovery

Use [PostgreSQL current documentation](https://www.postgresql.org/docs/current/) as the final authority for version-specific syntax, limits, and behavior.
