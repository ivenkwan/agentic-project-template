# Distributed Database Design Guide

## Contents

- Distribution drivers and consistency contracts
- Partitioning and routing
- Replication, consensus, and failover
- Transactions and external effects
- Multi-region design and evolution

## Distribution drivers and consistency contracts

Start with the simplest viable topology: single-node with backups, primary/replicas, read scaling, vertical scaling, or managed equivalents. Distribute writes/data only when measured capacity, availability, residency, or geographic requirements justify it.

Use an operation-level consistency contract:

| Operation | Atomic scope | Isolation/visibility | Read guarantee | Acknowledgment | Failure behavior |
|---|---|---|---|---|---|
| Create order | One aggregate/shard or defined multi-shard scope | Required anomaly prevention | Read-your-writes or bounded staleness | Replica/durability condition | Retry, duplicate prevention, user-visible result |
| Read balance | Key/account | Latest, snapshot, or stale allowed | Session/causal requirement | Not applicable | Fail, serve stale, or change region |
| Transfer funds | Both accounts and ledger | Required serializable/invariant scope | Balance/history semantics | Durable commit rule | Unknown-outcome resolution and reconciliation |
| Publish event | Database plus external system | Atomic handoff or eventually reconciled | Consumer visibility | Broker/storage acknowledgment | Outbox replay and deduplication |

Distinguish:

- **Linearizability:** operations on an object appear atomic in a real-time-compatible order; scope and read path matter.
- **Serializability:** transactions appear to execute in some serial order; strict forms also respect real-time order.
- **Snapshot isolation:** transactions read a stable snapshot, but anomalies such as write skew can remain unless explicitly addressed.
- **Read committed/eventual/causal/session guarantees:** specify exactly which visibility and ordering properties applications can rely on.

Do not map product mode names to these definitions without checking vendor semantics and known exceptions.

### CAP and normal-operation trade-offs

CAP applies when a network partition prevents communication: the design must choose whether affected operations reject/degrade to preserve consistency or continue with possible divergence. It does not mean a system can only have two of three properties at all times. Outside partitions, use PACELC-style reasoning to examine latency versus consistency choices.

## Partitioning and routing

Score candidate shard keys against:

| Criterion | Questions |
|---|---|
| Transaction locality | Do strongly coupled records share a key? |
| Query routing | Can frequent requests target one/few shards? |
| Distribution | Are cardinality and request distribution adequate? |
| Hotspots | Can celebrities, large tenants, time sequences, or hot statuses overload a shard? |
| Growth | Will data/request growth remain balanced? |
| Rebalancing | Can ranges/buckets/tenants move without unacceptable downtime or dual-write complexity? |
| Residency | Does placement meet region/jurisdiction constraints? |
| Secondary access | What happens for queries not using the shard key? |

Prefer stable keys and explicit routing metadata. Design shard maps with versioning, atomic handoff, retry behavior, and client/cache invalidation. For directory-based routing, protect the directory itself with suitable availability and consistency.

Hotspot treatments include key salting, tenant isolation, bucket splitting, write batching, read replicas/caches, and workload backpressure. Salting improves distribution but adds scatter/gather and aggregation costs; document both sides.

Plan rebalancing as an online protocol: prepare destination, copy snapshot, catch up changes, briefly fence or route writes, atomically switch routing, validate, then clean up. Define failure recovery at every step.

## Replication, consensus, and failover

Document topology and guarantees separately for metadata/control plane and business data:

- Replica placement across failure domains and network latency
- Synchronous, asynchronous, or quorum-based write acknowledgment
- Consensus/election membership, leader lease/epoch, and fencing of old leaders
- Read paths: leader, follower, consistent snapshot, or stale replica
- Replication lag monitoring and application behavior when lag exceeds policy
- Failure detection, false-positive failovers, flapping prevention, and operator override
- Client reconnect, retry, unknown-commit outcome, and idempotency behavior

A former leader can continue accepting writes after losing contact with the majority. Use epochs/fencing tokens and ensure downstream storage or clients reject stale leaders where required. Failure detectors trade faster failover against false positives; measure both.

Quorum arithmetic alone does not establish strong consistency. Analyze whether reads see the latest acknowledged write during membership changes, leader failover, repair, sloppy quorum/handoff, and concurrent writes.

## Transactions and external effects

Prefer a single local transaction when invariants require atomicity. When this is impossible:

- **Distributed transaction/2PC:** use when the platform and latency/failure model support required atomicity; design coordinator failure, prepared-state recovery, locks, and timeouts.
- **Saga:** split into local transactions with compensations, recovery state, and business-visible intermediate states. Compensation is not always a semantic undo.
- **Outbox/inbox:** atomically record intent with the local transaction, then publish/retry and deduplicate at consumers.
- **Idempotent command:** use stable operation IDs, scoped uniqueness, deterministic effects, and a retention period aligned with maximum replay age.
- **Reconciliation:** independently detect missing, duplicated, or divergent effects and define repair ownership.

For every async handoff, define ordering scope, duplicate handling, poison messages, maximum retries, dead letters, schema compatibility, lag alerts, and recovery checkpoints.

Do not rely on wall-clock timestamps for causal ordering across nodes. Use database transaction/order guarantees, vector/causal metadata where appropriate, or explicitly accept ambiguity. For distributed IDs, evaluate uniqueness, ordering needs, predictability/security, and index/shard locality.

## Multi-region design and evolution

Choose a regional pattern per data class:

- **Home-region ownership:** one write region per record/tenant; other regions read or forward writes
- **Global consensus:** synchronous multi-region consistency with latency and availability trade-offs
- **Active-active with conflict handling:** only where concurrent-write semantics and resolution are well-defined
- **Regional isolation:** independent datasets with controlled cross-region replication and residency boundaries

Define user/session routing, failover changes to read-your-writes, data residency, backup location, cross-border telemetry, and region-loss behavior. Active-active labels do not eliminate write conflicts or network partitions.

For online schema evolution, use expand/migrate/contract with version-compatible readers/writers, resumable backfills, per-shard progress, and mixed-version tests. Include routing changes, schema registry/catalog updates, and rollback or forward recovery during rolling upgrades.
