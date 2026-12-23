# Data Warehouse Migration Assurance Guide

## Contents

- Acceptance and baseline design
- Test layers
- Reconciliation patterns
- Variance triage
- Performance, security, and operations
- Acceptance and decommissioning

## Acceptance and baseline design

Create acceptance criteria before conversion. Link each requirement, mapping, service level, and control to a test or evidence item, owner, dataset/period, comparison rule, and approver.

For every baseline, record:

- Source and target object/version and code commit
- Source snapshot, watermark, extraction timestamp, and business period
- Filters, time zone, currency/unit, precision, and metric-definition version
- Query text and parameters
- Runtime resource and cache conditions for performance comparisons
- Known source defects and approved semantic changes
- Evidence location and access classification

For changing sources, compare equivalent consistency points. A target extracted later is not automatically defective; establish whether the difference is explained by included changes.

## Test layers

| Layer | Minimum questions |
|---|---|
| Static | Are mappings, code, configuration, dependencies, policies, and lineage complete and reviewed? |
| Schema/contracts | Are names, types, keys, nullability, grain, constraints, and evolution behavior as specified? |
| Transformation units | Do business rules pass positive, negative, boundary, null, duplicate, and late-data cases? |
| Pipeline integration | Do full, incremental, rerun, backfill, failure, retry, replay, and recovery behave correctly? |
| Dataset reconciliation | Do counts, keys, distributions, aggregates, and sampled/high-risk rows agree within approved rules? |
| Semantic/BI | Do metrics, filters, joins, drill paths, formats, schedules, and report outputs behave as approved? |
| Security/privacy | Are entitlements, masking, row/column controls, service accounts, audit, and data copies compliant? |
| Performance/capacity | Do representative and peak workloads meet agreed response, concurrency, freshness, and cost expectations? |
| Operations | Are monitoring, alerts, runbooks, backup, restore, disaster recovery, and support ownership proven? |
| Business acceptance | Do accountable users accept outcomes, differences, and residual risk for the intended business period? |

Risk-weight depth. Do not run the same superficial comparison across every table while leaving complex financial or regulatory logic untested.

## Reconciliation patterns

### Counts and keys

Compare total counts, counts by business period/partition, distinct business keys, null keys, and duplicate groups. Investigate both missing and extra rows.

```sql
SELECT business_key, COUNT(*) AS row_count
FROM target_table
GROUP BY business_key
HAVING COUNT(*) > 1;
```

### Aggregates by meaningful groups

Compare sums, minimum/maximum, averages, and counts by dimensions that expose join or filter defects. Avoid relying on one grand total.

```sql
SELECT business_date, region, COUNT(*) AS rows,
       SUM(amount) AS total_amount
FROM target_table
GROUP BY business_date, region;
```

Run equivalent logic against aligned source and target snapshots. Preserve SQL and results as evidence.

### Set and row comparisons

Use full outer joins, EXCEPT/MINUS patterns, or keyed hash comparisons as supported. Include a collision-resistant hash only where appropriate and define canonical column order, null representation, precision, and time-zone normalization. A hash mismatch identifies a difference; it does not diagnose its cause.

### Distribution and temporal checks

Compare null rates, distinct counts, min/max, quantiles or buckets, category frequencies, referential orphans, and historical continuity. Check slowly changing dimensions for overlapping effective periods, open/closed records, and late-arriving corrections.

### Tolerances

- Prefer exact equality for counts, keys, codes, identifiers, and fixed-precision financial values.
- Use absolute tolerance for a justified measurement or rounding difference in the same unit.
- Use relative or percentage tolerance only when the acceptable difference scales with magnitude and zero/small baselines are handled explicitly.
- Never use tolerance to suppress unexplained reconciliation failures or approved-difference documentation.

## Variance triage

Classify each discrepancy as:

1. **Source defect:** Existing source behavior is demonstrably wrong; obtain business disposition rather than hiding it.
2. **Target defect:** Migration or target implementation violates expected behavior; correct and rerun affected evidence.
3. **Approved semantic change:** Intentional improvement or changed definition; link requirement and approval.
4. **Timing/consistency difference:** Snapshots or watermarks include different changes; realign and rerun.
5. **Nondeterministic behavior:** Unstable ordering, ties, floating-point aggregation, random functions, or uncontrolled time; make comparison and implementation deterministic where required.
6. **Test defect:** Incorrect mapping, query, filter, baseline, or tolerance; correct the test and preserve history.

Record severity by business impact and cutover consequence, not by row percentage alone. One wrong regulatory total can be more severe than many low-impact formatting differences.

## Performance, security, and operations

### Performance

Use representative query mixes, data volumes, concurrency, ETL windows, and peak cycles. Compare like-for-like resource and cache conditions, then separately optimize for target-native operation. Record percentiles, throughput, freshness, failures, and unit cost where available.

### Security

Test user and service identities, inherited roles, row/column policies, masking, export paths, shared links, test environments, logging, encryption, retention, and break-glass access. Verify denied cases as well as permitted access.

### Operations

Exercise scheduler failures, retries, duplicate events, corrupted input, late data, backfills, replay, checkpoint recovery, alert routing, backup restoration, and disaster recovery. Confirm that incomplete or uncertified outputs cannot silently reach consumers.

## Acceptance and decommissioning

A go/no-go pack should contain:

- Scope, release/wave, decision time, and decision authority
- Requirements-to-test coverage and unexecuted critical tests
- Results summary by risk and evidence layer
- Open defects, accepted variances, residual risks, and approvers
- Performance, security, operational, and rollback readiness
- Consumer cutover status and communication/training completion
- Conditions, owner, and due point for any conditional approval

During hypercare, monitor data freshness, completeness, quality, pipeline failures, query service, report usage, business KPIs, security events, and support incidents. Compare with the agreed baseline and include peak business cycles.

Decommissioning evidence should demonstrate that consumers and interfaces are off legacy, retention/archive obligations are met, legacy jobs and access are disabled, required rollback provisions have expired or been retired by approval, and cost-bearing resources are actually released.

## Assurance report structure

1. Executive go/no-go recommendation
2. Scope, baseline, evidence provenance, and consistency points
3. Acceptance criteria and coverage matrix
4. Data, pipeline, semantic/BI, security, performance, and operational results
5. Variance/defect register and approved semantic differences
6. Dual-run and business-period observations
7. Residual risk, rollback readiness, and conditions
8. Sign-offs, hypercare plan, and decommissioning evidence checklist
