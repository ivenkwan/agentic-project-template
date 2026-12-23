---
name: distributed-database-design
description: Design and review distributed SQL, NewSQL, geo-distributed, replicated, and sharded database architectures. Use for partitioning and shard keys, replication and consensus, consistency and isolation contracts, quorum analysis, distributed transactions, sagas and idempotency, multi-region and data-residency design, hotspot and rebalancing control, distributed schema evolution, failover and split-brain prevention, disaster recovery, capacity planning, and failure-mode or correctness testing.
---

# Distributed Database Design

Design correctness and failure behavior before scale and topology. Identify the deployed database and version when available, but keep the initial analysis vendor-neutral and distinguish database guarantees from application assumptions.

## Workflow

1. **Justify distribution.** Define the capacity, throughput, availability, latency, residency, or fault-isolation requirements that a simpler single-node or primary/replica design cannot meet.
2. **Map workloads and ownership.** Capture entities, aggregate/transaction boundaries, read/write patterns, data gravity, tenants, regions, growth, contention, and service objectives.
3. **Write the consistency contract.** For each operation, specify atomicity, isolation, visibility, durability, read-your-writes, monotonic reads, causal ordering, stale-read allowance, and behavior during failure. Avoid a single vague “strong consistency” label.
4. **Design partitioning.** Evaluate shard/partition keys for cardinality, distribution, transaction locality, query routing, hotspot risk, growth, rebalancing, cross-shard operations, and tenant isolation.
5. **Design replication and leadership.** Specify replicas, placement, synchronous/asynchronous boundaries, consensus or election behavior, quorum assumptions, fencing, read paths, write acknowledgment, and failure detection.
6. **Design transactions across boundaries.** Use local database transactions where possible. For cross-shard or cross-system flows, evaluate distributed transactions, sagas, compensations, outbox/inbox patterns, idempotency, deduplication, and recovery.
7. **Design multi-region behavior.** Address latency, data residency, write placement, conflict resolution, regional isolation, clock assumptions, globally unique IDs, and user/session consistency.
8. **Design evolution and rebalancing.** Cover online schema changes, rolling upgrades, shard splits/moves, backfills, version compatibility, and consumer behavior during transition.
9. **Build the failure matrix.** Model node, rack/AZ, region, network, disk, clock, DNS, and dependency failures; include partitions, slow—not only crashed—nodes, split brain, lost writes, stale reads, and recovery storms.
10. **Validate capacity and recovery.** Benchmark skew and peaks, test failover and restoration, measure RTO/RPO and consistency under failure, and document operational runbooks and ADRs.

Read [references/distributed-design-guide.md](references/distributed-design-guide.md) for consistency, partitioning, replication, and transaction patterns. Use [references/failure-validation-guide.md](references/failure-validation-guide.md) for failure modeling, test scenarios, and the design deliverable.

## Design rules

- Do not invoke CAP as a general three-way trade-off. During a network partition, state the consistency-versus-availability choice for each affected operation; separately address normal-operation latency/consistency trade-offs.
- Do not treat `R + W > N` alone as proof of linearizable reads or writes. Analyze read repair, synchronization, leader/fencing behavior, write acknowledgment, and failure modes.
- Define the scope and duration of consistency guarantees: object, key, shard, transaction, session, region, or global.
- Prefer colocating strongly coupled transactional data over routinely spanning shards or regions.
- Avoid hot sequential keys and celebrity/tenant hotspots; design for skew rather than only average distribution.
- Treat retries as potential duplicate execution. Make operations idempotent and define deduplication lifetimes and transaction semantics.
- Do not use wall-clock timestamps as proof of causal order across nodes without a justified clock and ordering design.
- Treat leader election without fencing as vulnerable to split brain and dual writers.
- Do not confuse failover with disaster recovery or backups with tested recoverability.
- Verify actual isolation, consistency, failover, and geographic guarantees in the selected database’s current documentation; similarly named modes can differ across products.

## Required outputs

Adapt depth to the request, but include:

1. Distribution drivers, workload map, SLOs, and simpler alternatives considered
2. Operation-level consistency/isolation and durability contract
3. Partition/shard-key analysis, routing, hotspot, and rebalancing design
4. Replication, consensus/leadership, fencing, read/write acknowledgment, and placement design
5. Transaction, saga, idempotency, ordering, and external side-effect treatment
6. Multi-region/residency and schema-evolution design
7. Failure matrix, correctness tests, capacity evidence, and recovery runbooks
8. ADRs with trade-offs, residual risks, and product-specific assumptions requiring verification

## Quality gate

Reject a design with vague consistency claims, routine unexamined cross-shard transactions, no hotspot/rebalancing analysis, no fencing or duplicate-retry treatment, untested partition/failover behavior, or recovery objectives unsupported by measured restoration and consistency evidence.
