# PostgreSQL Design Review Checklist

Use this as a review aid, not a pass/fail score. Mark each item accepted, deficient, not applicable, or unknown, and attach evidence.

## 1. Context and workload

- [ ] Server version, deployment, extensions, topology, and client drivers recorded
- [ ] Normal/peak read and write workloads represented
- [ ] Volume, growth, selectivity, skew, concurrency, and retention quantified or labeled unknown
- [ ] Latency percentiles, freshness, availability, RTO/RPO, and residency requirements stated
- [ ] Business owners and operational approvers identified

## 2. Logical and physical schema

- [ ] Grain and purpose of each table clear
- [ ] Primary, natural, surrogate, and foreign-key decisions justified
- [ ] Nullability, defaults, uniqueness, checks, references, and delete behavior match invariants
- [ ] Exact numeric precision, units, currency, dates, timestamps, and time zones explicit
- [ ] Temporal history, corrections, and soft/hard deletion semantics defined
- [ ] JSONB fields have ownership, schema expectations, validation, and indexing rationale
- [ ] Denormalization has a measured purpose and synchronization owner
- [ ] Naming, schemas, ownership, and search paths consistent

## 3. Queries, indexes, and plans

- [ ] Each important index links to representative SQL and an SLO
- [ ] Composite order, partial/expression predicates, included columns, and specialized types justified
- [ ] Redundant/overlapping and unused-index candidates reviewed without relying on a short telemetry window
- [ ] Foreign-key child indexes reviewed for joins and parent updates/deletes
- [ ] Estimated versus actual rows and buffers analyzed for critical queries
- [ ] Parameter selectivity, skew, statistics, sorts/spills, joins, and concurrency considered
- [ ] Write/storage/maintenance cost included in index decisions

## 4. Partitioning and lifecycle

- [ ] Measurable pruning, maintenance, retention, or locality objective documented
- [ ] Partition key/granularity and expected count are sustainable
- [ ] Unique/primary-key constraints include required partition columns
- [ ] Default partition and unexpected-row handling defined
- [ ] Future creation, attachment/detachment, locking, archive, and restore procedures tested
- [ ] Query pruning and planning overhead measured

## 5. Transactions and concurrency

- [ ] Transaction boundaries and maximum duration defined
- [ ] Isolation level prevents required anomalies; stronger modes have retry handling
- [ ] Lock ordering and deadlock handling designed
- [ ] Hot-row contention and queue-like table behavior assessed
- [ ] Idempotency/deduplication covers client and job retries
- [ ] External side effects cannot diverge silently from the database commit
- [ ] Long transactions and replication-slot retention cannot block cleanup indefinitely

## 6. Security

- [ ] Owner, migration, application, reporting, and support roles separated
- [ ] Least privilege includes sequences, schemas, functions, default privileges, and future objects
- [ ] RLS policies cover every tenant-relevant table and operation
- [ ] Owner, superuser, `BYPASSRLS`, security-definer, view, and maintenance paths tested
- [ ] Permitted and denied access cases evidenced
- [ ] Secrets, connections, logs, exports, backups, and test data protected

## 7. Operations and recovery

- [ ] Vacuum/analyze and bloat behavior reviewed for hot tables
- [ ] Connection pooling and session-state compatibility reviewed
- [ ] Locks, latency, WAL, replication, disk, checkpoints, temporary files, and query regressions monitored
- [ ] Failover includes fencing, client reconnection, and consistency validation
- [ ] Backup/PITR design meets retention and RPO requirements
- [ ] Restore and disaster-recovery drills measure actual RTO/RPO
- [ ] Capacity and maintenance windows include peak growth

## 8. Migration and release

- [ ] Expand/migrate/contract steps preserve compatible readers/writers where required
- [ ] Backfills are batched, resumable, observable, and idempotent
- [ ] Index/constraint operations have lock and duration assessment
- [ ] Data, constraint, query, and security validation defined
- [ ] Rollback is real within the stated window; otherwise forward recovery is explicit
- [ ] Legacy objects have an owned removal gate

## Design pack structure

1. Context, workload portfolio, NFRs, and assumptions
2. Logical ERD and invariants-to-controls matrix
3. Physical ERD, DDL, and schema ownership
4. Query/index/partition decision tables and plans
5. Transaction/concurrency and external side-effect design
6. Role/privilege/RLS matrix and security tests
7. Maintenance, HA, backup/PITR, observability, and recovery runbooks
8. Migration/backfill/release plan and evidence
9. ADRs, open risks, unknowns, and next validation actions
