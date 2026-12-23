---
name: apache-age-graph-database-design
description: Design property-graph databases using Apache AGE on PostgreSQL. Use for graph use-case fit, domain and ontology modeling, vertex and edge labels, relationship direction and cardinality, graph identifiers, temporal and n-ary relationships, query-driven Cypher design, SQL/Cypher integration, relational-to-graph mapping, graph partitioning and tenancy, property indexing, traversal performance, supernode control, graph security, loading and synchronization, testing, backup, and Apache AGE schema or query reviews.
---

# Apache AGE Graph Database Design

Design a property graph from the questions and traversals the system must answer, while preserving PostgreSQL transaction, security, and operational discipline. Record the Apache AGE release, PostgreSQL version, deployment support, drivers, and extension configuration before implementation.

## Workflow

1. **Prove graph fit.** Identify multi-hop, path, neighborhood, dependency, impact, recommendation, identity-resolution, or relationship-intelligence needs. Compare against relational recursive queries and dedicated graph platforms using workload evidence.
2. **Write the query portfolio.** Capture representative start points, filters, direction, depth, path constraints, projections, aggregations, writes, concurrency, latency, and freshness requirements. Include worst-case neighborhoods.
3. **Define graph boundaries and ownership.** Establish domains, authoritative sources, graph names, tenancy/residency boundaries, relational-system ownership, and whether the graph is authoritative, derived, or a synchronized projection.
4. **Model vertices and edges.** Define labels, business identifiers, properties, cardinality, direction, relationship semantics, lifecycle, and invariants. Use edge properties for relationship attributes and intermediary vertices for events or n-ary associations when needed.
5. **Model time and change.** Distinguish valid time from transaction/ingestion time. Define current versus historical edges, versioning, corrections, deletion, and reproducible point-in-time queries.
6. **Design relational–graph integration.** Map relational keys to stable graph identifiers and specify type conversions, synchronization, transactional boundaries, replay, duplicate handling, and conflict resolution. Avoid unowned dual writes.
7. **Design AGE implementation.** Define graph/label creation, SQL-wrapped Cypher calls, `agtype` result mappings, session setup, driver handling, and supported indexing mechanisms. Verify the exact AGE dialect rather than assuming Neo4j compatibility.
8. **Control traversal and storage risk.** Address supernodes, dense neighborhoods, variable-length paths, cycles, path explosion, Cartesian products, unbounded result sets, and high-write labels.
9. **Design security and tenancy.** Map users and workloads to PostgreSQL roles and graph namespaces. Test SQL and Cypher paths end to end; do not assume table policies automatically protect every graph access path.
10. **Validate and operate.** Benchmark representative traversals and writes, verify relational/graph reconciliation, test failure and replay behavior, and include extension-aware backup, restore, upgrade, monitoring, and runbooks.

Read [references/graph-modeling-guide.md](references/graph-modeling-guide.md) for graph patterns and invariants. Read [references/age-implementation-guide.md](references/age-implementation-guide.md) for AGE-specific implementation, validation, and the design deliverable.

## Design rules

- Use meaningful, stable label and relationship vocabularies; avoid generic `Node`, `Edge`, `RELATED_TO`, or property-bag models that hide semantics.
- Give every edge a canonical direction and business meaning. Reverse traversal does not require a duplicate inverse edge unless the reverse represents an independent fact.
- Do not model every foreign key as an edge automatically; retain relational structures where they best enforce integrity or serve tabular workloads.
- Enforce business identity and duplicate prevention explicitly. Do not assume Cypher constraints, procedures, functions, or transaction syntax from other graph products exist in AGE.
- Bound variable-length traversals by business depth, time, filters, or result limits wherever possible.
- Treat high-degree vertices as a modeling and capacity risk; consider event vertices, relationship decomposition, precomputed projections, or alternative engines when measurements justify them.
- Keep one authoritative write path for synchronized relational and graph state, with replayable change capture and reconciliation.
- Avoid issuing direct DML/DDL against AGE-internal graph tables unless official documentation and an reviewed operational procedure explicitly support it.
- Test driver mapping for vertices, edges, paths, maps, lists, nulls, numeric values, and timestamps; `agtype` handling is part of the application contract.
- Verify current behavior in [Apache AGE official documentation](https://age.apache.org/age-manual/master/intro/graphs.html) and the documentation for the deployed release.

## Required outputs

Adapt depth to the request, but include:

1. Graph-fit assessment and representative query/traversal portfolio
2. Graph boundary, ownership, tenancy, and authoritative-source decisions
3. Vertex/edge label catalog, identifiers, properties, direction, cardinality, and invariants
4. Temporal, relational-mapping, synchronization, and replay designs
5. AGE SQL/Cypher patterns, driver/`agtype` mappings, and indexing decisions
6. Traversal-risk analysis, benchmark plan/results, and reconciliation tests
7. Security, backup/restore, upgrade, observability, and operational runbooks
8. ADRs, alternatives, unresolved limitations, and validation actions

## Quality gate

Reject a graph design that lacks query-driven justification, stable identity, authoritative ownership, bounded traversal treatment, relational/graph reconciliation, security testing across SQL and Cypher, or version-verified AGE implementation assumptions.
