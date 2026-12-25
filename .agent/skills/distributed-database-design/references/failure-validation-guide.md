# Distributed Database Failure and Validation Guide

## Contents

- Correctness invariants
- Failure matrix
- Test method
- Capacity and recovery evidence
- Design pack and acceptance gates

## Correctness invariants

Turn business and database guarantees into executable checks:

- No duplicate or lost committed operation IDs
- Account/ledger conservation and other domain invariants hold
- A committed write remains durable within the promised acknowledgment model
- Read-your-writes holds where promised, including reconnect/failover
- Only one fenced leader can perform authoritative writes for a partition/epoch
- Stale reads never exceed the declared bound or policy
- Saga state and external effects converge after retries
- Shard routing points to one authoritative owner during and after movement
- Tenant and residency isolation survives failover and rebalancing
- Backup restoration preserves required consistency across related shards/tables

For each invariant, define observation points, log/metric evidence, checker frequency, tolerated transient state, and final convergence deadline.

## Failure matrix

Adapt this matrix to the architecture; inject faults safely in a controlled environment.

| Fault | Injection | Required observations |
|---|---|---|
| Leader crash | Stop leader during acknowledged/unacknowledged writes | Election time, lost/unknown writes, duplicate retries, fencing |
| Old leader partition | Isolate former leader while clients can still reach it | Rejected stale writes, split-brain prevention, recovery |
| Asymmetric network | Allow one-way traffic between nodes/regions | False failover, quorum behavior, client-visible errors |
| Slow node/disk | Add latency without crashing | Timeout amplification, retry storms, false failure detection |
| Follower lag | Delay replication and reads | Staleness bound, read-your-writes, backpressure/failover |
| Region loss | Remove a full failure domain | RTO/RPO, quorum availability, residency and routing |
| Clock jump/skew | Shift clocks on selected nodes | Lease/timeout/order behavior; no false causal ordering |
| Duplicate/reordered delivery | Replay and shuffle messages | Deduplication, ordering scope, saga recovery |
| Shard movement | Rebalance under live reads/writes | Routing handoff, dual writes, data completeness, hotspot shift |
| Rolling upgrade | Run mixed versions during failures | Compatibility, schema/protocol behavior, rollback |
| Backup/restore | Restore at a chosen point into an isolated environment | Cross-shard consistency, RTO/RPO, replay/reconciliation |
| Recovery storm | Restore many nodes/clients simultaneously | Capacity collapse, backoff, cache warmup, queue buildup |

Include slow and intermittent failures, not only clean crashes. Test during peak-like load and while maintenance operations are active.

## Test method

For each scenario record:

1. Initial topology, versions, data shape, workload, and configuration
2. Invariants and expected consistency/availability choice
3. Fault start/end, affected nodes/links, and concurrent operations
4. Client-visible success, failure, timeout, and unknown-outcome counts
5. Leader/epoch/member and routing histories
6. Data validation before, during, and after convergence
7. Latency percentiles, lag, retries, duplicates, resource usage, and alerts
8. RTO/RPO and operator actions
9. Defect, accepted behavior, mitigation, owner, and rerun evidence

Use deterministic fault injection where possible and preserve logs with synchronized enough timestamps for analysis. Do not infer correctness solely because the service remained available or no errors reached the client.

## Capacity and recovery evidence

Benchmark more than uniform average load:

- Skewed keys, celebrity tenants, large transactions, and secondary-index/scatter queries
- Hot shards during splits/moves and cold caches after failover
- Cross-region latency and bandwidth constraints
- Replication/backfill/recovery traffic competing with client traffic
- Retry amplification and connection/queue exhaustion
- Mixed-version and degraded-capacity operation

Report offered versus completed load, throughput, latency percentiles, error/timeout/unknown outcomes, lag, and resource saturation. Include cost per workload under normal and degraded topologies.

For recovery, prove both infrastructure restoration and data correctness. Measure detection, decision, failover, client reconnection, catch-up, validation, and return-to-normal separately. A fast failover that violates fencing or durability is not a successful recovery.

## Design pack and acceptance gates

### Required design pack

1. Distribution drivers and simpler alternatives
2. Operation consistency/durability contract and invariant catalog
3. Shard-key, routing, hotspot, and rebalancing decisions
4. Replication, consensus, fencing, placement, and acknowledgment design
5. Transaction/saga/outbox/idempotency and ordering designs
6. Regional/residency and online schema-evolution designs
7. Fault matrix, test evidence, capacity/degraded-mode results
8. Monitoring, incident, failover, restore, and reconciliation runbooks
9. ADRs, residual risks, and product-specific guarantee verification

### Acceptance gates

Do not approve implementation or production cutover when:

- Consistency or unknown-commit behavior is undefined for critical operations
- Old leaders or duplicate retries can create uncontrolled writes
- Shard hotspots and movement have not been tested under load
- Regional failover violates residency or promised session guarantees
- Cross-system effects lack idempotency and reconciliation
- Restore evidence does not demonstrate required consistency and RTO/RPO
- Operational alerts cannot distinguish slow, partitioned, and failed components
