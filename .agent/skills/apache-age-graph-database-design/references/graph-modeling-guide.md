# Property Graph Modeling Guide for Apache AGE

## Contents

- Query-first modeling
- Vertices, edges, and identity
- Advanced relationship patterns
- Temporal and tenancy design
- Graph invariants and anti-patterns

## Query-first modeling

Write a query portfolio before labels:

| Query/write | Start and filters | Traversal | Output | Risk |
|---|---|---|---|---|
| Find direct relationships | Business ID and type | One directed hop | Selected properties | Start-point selectivity |
| Dependency/impact analysis | Entity and as-of time | Bounded multi-hop, direction | Paths or reachable set | Cycles and path explosion |
| Neighborhood summary | Entity and time window | One or two hops | Grouped aggregates | High-degree neighbors |
| Shortest/path evidence | Two entities | Bounded path search | Path and relationships | Multiple paths and cost |
| Graph synchronization | Source checkpoint | Writes/deletes | Checkpoint and counts | Retry and duplicate effects |

Include maximum acceptable depth, result size, latency, concurrent users, data freshness, and whether paths or only reachable vertices are required. A “return all paths” requirement can be far more expensive than a distinct-reachable-set requirement.

## Vertices, edges, and identity

### Vertex labels

Use a vertex for a business entity or concept with independent identity: `Person`, `Account`, `Device`, `Organization`, `Policy`, `Service`. Avoid separate labels for every status, source system, or low-cardinality attribute; properties or controlled type hierarchies may be clearer.

Record for each label:

- Business definition, owner, authoritative source, and lifecycle
- Stable business identifier and namespace
- Required/optional properties and types
- Security classification and tenancy
- Expected count, growth, degree distribution, and write rate
- Uniqueness/duplicate-resolution and deletion behavior

### Edge labels

Use an edge for a directed binary relationship with clear semantics: `OWNS`, `TRANSACTED_WITH`, `DEPENDS_ON`, `REPORTED_BY`. Record allowed start/end labels, cardinality, direction, properties, valid time, and whether multiple edges between the same ordered pair are meaningful.

Choose one canonical direction based on natural language and dominant query semantics. Use reverse traversal for the inverse question. Create both directions only when they are independent facts with separate ownership, and define synchronization if they must remain consistent.

### Identity

Prefer a stable domain key with an explicit namespace over exposing internal storage IDs as business identity. Define cross-source matching, survivorship, merges/splits, and historical aliases. Never assume a name, email, or mutable external identifier is globally unique.

## Advanced relationship patterns

### Relationship attributes

Use edge properties for attributes of the association, such as `since`, `role`, `weight`, or `source`. If the relationship has independent identity, many attributes, its own relationships, or n-ary participants, introduce an intermediary vertex.

### N-ary association or event

Instead of ambiguous pairwise edges:

```text
(:Person)-[:PARTICIPATED_IN]->(:Transaction)<-[:PARTICIPATED_IN]-(:Account)
(:Transaction)-[:INITIATED_AT]->(:Location)
```

Use a domain-specific event vertex such as `Transaction`, `Claim`, `Employment`, or `Deployment` with timestamp, amount, status, and source identity. This supports event-centric queries and preserves the association as a first-class fact.

### Hierarchy and dependency graphs

Define whether cycles are forbidden, permitted, or meaningful. For a strict tree/DAG, enforce and test the invariant during ingestion. Distinguish direct parent edges from transitive closure or precomputed ancestry projections; do not materialize closure without a maintenance and invalidation design.

### Weighted or ranked relationships

Define weight unit, direction, scale, and aggregation semantics. Do not assume all graph algorithms interpret weights as distance rather than strength.

### Provenance

Attach source, extraction/checkpoint, confidence, and ingestion time at the appropriate vertex/edge/event level. Preserve evidence links when entities or relationships are inferred rather than authoritative.

## Temporal and tenancy design

### Temporal graphs

Distinguish:

- **Valid time:** when the fact is true in the business world
- **Transaction/ingestion time:** when the database learned or recorded it

Define current-edge queries, as-of queries, corrections, overlapping intervals, open-ended intervals, deletion, and reproducibility. Avoid mutating away history when audit or backtesting is required. A property-only model may be sufficient for simple validity; versioned event/relationship vertices may be better for complex history.

### Tenancy and graph boundaries

Compare:

- Shared graph with tenant properties and enforced access controls
- Separate graphs per tenant or regulatory domain
- Hybrid grouping by region, tenant tier, or ownership

Evaluate tenant count, graph/namespace operational cost, isolation, backup/restore granularity, cross-tenant analytics, connection/session behavior, and automation. Do not create thousands of graphs by analogy with schemas without benchmarking catalog, security, backup, and management overhead.

## Graph invariants and anti-patterns

Express invariants explicitly:

- Allowed start/end labels for each relationship
- Required business key and uniqueness scope
- Maximum cardinality, such as one current primary owner
- Acyclicity for selected edge sets
- Valid-time non-overlap for current assignments
- Referential integrity for synchronized relational IDs
- Tenant isolation and permitted cross-tenant reference types

Reject:

- Generic labels and untyped relationships that make the graph a property bag
- Duplicating every relational table and foreign key without a graph use case
- Reciprocal edges without independent semantics
- Unbounded variable-length paths in production APIs
- Returning every path when only distinct reachable entities are needed
- High-degree “hub” vertices used as global indexes, such as one vertex per country connected to every person
- Silent graph/relational dual writes without atomic handoff or reconciliation
- Assuming graph queries bypass relational security, quality, or backup requirements
