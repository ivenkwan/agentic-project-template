---
name: postgresql-database-design
description: Design, review, migrate, and optimize PostgreSQL databases for operational and analytical workloads. Use for PostgreSQL logical and physical data modeling, ERDs and DDL, keys and constraints, data types, normalization and controlled denormalization, indexes and query plans, declarative partitioning, JSONB, transactions and MVCC, concurrency and isolation, row-level security and privileges, vacuum and bloat management, high availability, backup/PITR, schema evolution, and PostgreSQL migration or performance reviews.
---

# PostgreSQL Database Design

Design from business invariants and measured workloads. Record the PostgreSQL server version, deployment or managed-service constraints, enabled extensions, client drivers, and current topology before giving version-specific DDL or configuration.

## Workflow

1. **Define the workload contract.** Capture entities, ownership, transactional invariants, query and write patterns, data volume and growth, concurrency, latency percentiles, retention, availability, recovery, and regulatory requirements.
2. **Build the logical model.** Define entities, keys, relationships, cardinality, optionality, lifecycle, temporal behavior, and bounded contexts. Separate stable business rules from physical optimizations.
3. **Design the physical schema.** Select data types, nullability, defaults, generated values, primary/foreign/unique/check/exclusion constraints where appropriate, schemas, naming, and controlled denormalization.
4. **Design access paths.** Start from representative SQL and service-level objectives. Specify composite, partial, expression, covering, or specialized indexes only when their read benefit justifies write, storage, and maintenance cost.
5. **Evaluate partitioning.** Use declarative partitioning for measurable pruning, lifecycle, maintenance, or locality benefits. Define partition key, granularity, default/overflow behavior, constraint implications, creation, retention, and operations.
6. **Design transactions and concurrency.** Specify transaction boundaries, isolation, locking, unique enforcement, idempotency, retry behavior, deadlock handling, and consistency across external side effects. Account for MVCC and long-running transactions.
7. **Validate plans and capacity.** Inspect representative plans and statistics, then benchmark normal and peak workloads with production-like data shape. Protect production when executing plans that run writes or expensive queries.
8. **Design security.** Apply least privilege, schema/object privileges, role ownership, row-level security where justified, connection security, secrets handling, audit, and safe test-data practices.
9. **Design operability and recovery.** Cover vacuum/analyze, bloat, connection management, monitoring, logging, schema deployment, replication/HA, backup, point-in-time recovery, restore testing, and disaster recovery.
10. **Plan evolution and migration.** Use backward-compatible expand/migrate/contract changes where possible. Include data backfills, lock risk, dual reads/writes where necessary, rollback or forward recovery, and verification.

Read [references/postgresql-design-guide.md](references/postgresql-design-guide.md) for modeling, indexing, partitioning, concurrency, security, and operations patterns. Use [references/postgresql-review-checklist.md](references/postgresql-review-checklist.md) when reviewing an existing schema or producing the design pack.

## Design rules

- Enforce cross-client invariants in the database where supported; do not rely only on application validation.
- Choose natural, surrogate, or composite keys deliberately and document identity semantics. Do not add surrogate keys by reflex.
- Use exact numeric types for exact quantities and make timestamp/time-zone semantics explicit. Avoid implicit unit, currency, precision, or calendar assumptions.
- Use JSONB for genuinely variable or document-shaped data, not to avoid modeling stable, constrained, frequently joined business attributes.
- Treat every index as a workload decision. Validate selectivity, predicate and sort usage, write amplification, and planner behavior rather than indexing every filtered column.
- Do not partition by table size alone. Excessive partitions can increase planning and operational cost.
- Keep transactions short and define retry handling for serialization failures and deadlocks where applicable.
- Do not assume foreign keys, cascades, triggers, or queue-like tables are harmless under concurrency; test their lock and vacuum behavior.
- Treat RLS as one layer of security. Test table owners, privileged roles, views, functions, and bypass paths rather than assuming all access is filtered.
- Do not prescribe memory, parallelism, autovacuum, or connection settings without measurements and deployment context.
- Treat replication as availability design, not a substitute for backups; test recovery objectives with actual restores.
- Verify current behavior in [PostgreSQL official documentation](https://www.postgresql.org/docs/current/) before product-specific implementation.

## Required outputs

Adapt depth to the request, but include:

1. Workload, invariants, NFRs, assumptions, and version/deployment context
2. Logical ERD and physical schema/DDL with constraint rationale
3. Indexing and partitioning decision tables linked to representative queries
4. Transaction, isolation, locking, idempotency, and retry design
5. Security and role/RLS design with positive and negative test cases
6. Query-plan and benchmark evidence, or a validation plan when runtime access is unavailable
7. HA, backup/PITR, maintenance, observability, and schema-evolution runbooks
8. Migration/rollback treatment, residual risks, and ADRs for consequential choices

## Quality gate

Reject a design that lacks keys or critical constraints, uses generic indexes without query evidence, ignores transaction and lock behavior, leaves temporal semantics unclear, broadens access through privileged paths, or claims recovery readiness without restore and failure testing.
