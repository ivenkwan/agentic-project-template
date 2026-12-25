# Apache AGE Implementation and Review Guide

## Contents

- Version and session contract
- SQL/Cypher integration
- Indexing and traversal validation
- Synchronization and security
- Operations and design pack

## Version and session contract

Record the exact AGE artifact, PostgreSQL version, build/package source, managed-service support, driver, and deployment topology. Verify supported PostgreSQL/AGE combinations and upgrade compatibility before writing deployment instructions.

Apache AGE represents a property graph inside PostgreSQL: each graph has a PostgreSQL namespace, and vertex/edge labels have corresponding storage structures. Official AGE documentation recommends not executing arbitrary DML or DDL in the graph-reserved namespace; use supported AGE interfaces unless a reviewed official procedure says otherwise.

Document application/session initialization, including extension loading, `search_path`, graph selection, connection-pool behavior, transaction handling, and driver parsing. A connection pool can leak session settings between borrowers unless initialization/reset behavior is explicit.

Use official documentation for the deployed release:

- [Graph storage and graph creation](https://age.apache.org/age-manual/master/intro/graphs.html)
- [Cypher CREATE clause](https://age.apache.org/age-manual/master/clauses/create.html)
- [Apache AGE project](https://age.apache.org/)

## SQL/Cypher integration

AGE Cypher is invoked through SQL and returns typed values such as `agtype`. Keep graph name, query text, result-column definitions, and application type mapping under version control.

Illustrative read pattern—verify syntax and supported clauses for the deployed release:

```sql
SELECT *
FROM cypher('enterprise_graph', $$
    MATCH (p:Person)-[r:REPORTS_TO]->(manager:Person)
    WHERE p.person_id = 'P-10042'
    RETURN manager.person_id, r.since
$$) AS (manager_id agtype, valid_since agtype);
```

For writes, use supported create/update clauses and an explicit transaction/idempotency strategy. Terminal Cypher clauses can have different result-column requirements from returning clauses; do not reuse one wrapper blindly.

Define application mappings for:

- Vertex, edge, and path values
- Maps, lists, nulls, booleans, and numeric precision
- Date/time representations and time-zone assumptions
- Database/driver exceptions, statement timeouts, and retry classification
- Conversion between `agtype` and relational types for SQL joins

Avoid string-concatenating untrusted values into Cypher text. Use the parameterization facilities supported by the deployed AGE/driver combination, or strict server-side wrapping and validation where parameters are unsupported. Test injection-like input explicitly.

## Indexing and traversal validation

AGE supports property indexes, but syntax and planner behavior are release-specific. Build an index plan from representative Cypher and underlying PostgreSQL plans rather than copying examples from another graph engine.

For each critical query, capture:

1. Start-label/property lookup and selectivity
2. Start/end relationship access and direction
3. Traversal depth and estimated neighborhood growth per hop
4. Filters applied before versus after expansion
5. Distinct/path result cardinality and aggregation
6. Property/index usage and actual row estimates where visible
7. Memory, temporary storage, execution time, and write impact

Test empty, average, high-degree, and adversarial neighborhoods. Include cyclic graphs and repeated paths. Enforce API-level timeouts and output limits in addition to query bounds.

Optimization options to evaluate:

- More selective start points and earlier filters
- Lower maximum depth or separate asynchronous deep analytics
- Returning reachable entities instead of all paths
- Event/intermediary vertices or decomposition of dense relationships
- Precomputed projections with explicit freshness and ownership
- Alternative graph engines when measured requirements exceed AGE/PostgreSQL fit

Do not claim graph performance from a small synthetic graph with uniform degree; skew is often the deciding factor.

## Synchronization and security

### Relational–graph synchronization

Choose one pattern and make authority explicit:

- **Same-transaction projection:** relational and graph changes share one controlled PostgreSQL transaction where supported and tested
- **Outbox/change-feed projection:** relational commit emits a replayable change; graph consumer checkpoints and deduplicates
- **Batch rebuild:** graph is disposable and reproducible from authoritative relational snapshots
- **Graph-authoritative:** graph owns writes and relational projections follow a controlled flow

Define checkpoint, deletion, entity merge/split, backfill, replay, conflict, and reconciliation behavior. Reconcile vertex/edge counts by type plus business-key samples, duplicate checks, and critical relationship/path results.

### Security

Map graph and namespace privileges, relational table privileges, roles, connection credentials, and driver behavior. Test:

- Permitted and denied graph names and labels
- SQL access to underlying graph-related objects
- Tenant predicates and cross-tenant references
- Security-definer functions and application owner roles
- Read/write separation and administrative operations
- Export, logging, error, backup, and viewer/tooling paths

Do not assume PostgreSQL RLS on relational source tables automatically filters separately stored graph data, or that a policy written for SQL automatically covers every Cypher path.

## Operations and design pack

Cover:

- Graph/label creation and schema-migration ownership
- Bulk-load batching, checkpointing, duplicate handling, and backpressure
- Query latency/depth/result metrics, slow-query logs, connection/session settings, and source database load
- Vacuum and maintenance impact of high-churn graph labels
- Extension-aware backup/restore drills, including extension/version availability at restore
- AGE/PostgreSQL upgrades with driver, SQL/Cypher, and query-plan regression tests
- Rollback or forward recovery for graph-model changes and synchronized relational changes

### Apache AGE design pack

1. Graph-fit assessment and query portfolio
2. Domain/ontology and vertex/edge catalogs
3. Identity, temporal, tenancy, provenance, and invariants
4. Relational mapping, authority, synchronization, replay, and reconciliation
5. SQL/Cypher wrappers, result/driver contracts, and index decisions
6. Traversal-risk analysis and benchmarks using skewed neighborhoods
7. Role/namespace/tenant security matrix and denied-access tests
8. Load, maintenance, backup/restore, upgrade, and incident runbooks
9. ADRs, unsupported-feature assumptions, limitations, and next validation actions
