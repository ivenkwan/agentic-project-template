---
name: data-warehouse-migration-assurance
description: Verify data warehouse and analytical platform migrations with risk-based, auditable evidence. Use for source-to-target reconciliation, differential SQL and ETL testing, schema and data-quality validation, aggregate and row-level comparisons, BI and semantic-layer regression testing, performance and concurrency benchmarks, security validation, dual-run acceptance, migration defect triage, cutover go/no-go decisions, hypercare monitoring, and decommissioning evidence.
---

# Data Warehouse Migration Assurance

Prove that migrated data products and workloads are fit for acceptance. Establish expected behavior before conversion and distinguish equivalence, approved improvement, timing differences, pre-existing source defects, and migration defects.

## Workflow

1. **Define acceptance criteria.** Trace business outcomes, service levels, controls, mappings, and approved semantic changes to measurable tests and accountable signatories.
2. **Establish trusted baselines.** Freeze or record source snapshots, watermarks, query results, schemas, metric definitions, report outputs, performance measurements, and control evidence. Align changing source and target observations to the same consistency point.
3. **Build a risk-based coverage matrix.** Prioritize regulated, financially material, highly consumed, complex, historically defective, and business-critical assets. Include positive, negative, boundary, late-data, replay, and recovery cases.
4. **Test in layers.** Run static code/config checks, schema and contract tests, transformation unit tests, pipeline integration tests, dataset reconciliation, semantic/report comparisons, security tests, performance/concurrency tests, and operational recovery tests.
5. **Define comparison rules.** Use exact comparison for keys, counts, discrete codes, and monetary values where required. Define explicit tolerances only for justified floating-point, rounding, timestamp, or approximation behavior. Never silently coerce away differences.
6. **Execute dual running.** Compare equivalent business periods and workloads, monitor trends rather than isolated runs, and prevent duplicate downstream effects.
7. **Triage evidence.** Classify each variance as source defect, target defect, approved semantic change, timing/consistency difference, nondeterministic test issue, or test defect. Record owner, root cause, correction, rerun, and approval.
8. **Make the go/no-go recommendation.** Summarize coverage, critical failures, accepted variances, residual risks, operational readiness, rollback readiness, and sign-offs.
9. **Verify hypercare and legacy exit.** Monitor freshness, quality, query service, business KPIs, incidents, and consumer behavior. Require consumer and dependency evidence before decommissioning.

Read [references/assurance-guide.md](references/assurance-guide.md) for test patterns, reconciliation rules, defect classification, acceptance gates, and report structure.

## Deterministic metric reconciliation

For precomputed source and target metrics, use:

```bash
python3 scripts/compare_reconciliation.py reconciliation.csv --output-dir assurance_output
```

The script supports exact, absolute, relative, and percentage tolerances; emits row-level results and a JSON summary; and returns a nonzero status for failed or invalid comparisons. Read the script header for the schema and semantics. Use it as evidence automation—not as a substitute for dataset, semantic, performance, security, or business testing.

## Assurance rules

- Do not use row counts as proof of equivalence.
- Compare counts, keys, nulls, uniqueness, distributions, aggregates, and high-risk row content as appropriate.
- Normalize only documented representations such as precision or time zone; retain raw values for audit.
- Handle duplicate keys, late-arriving records, slowly changing dimensions, deletes, and snapshot boundaries deliberately.
- Test incremental loads, reruns, backfills, replay, and failure recovery—not only the initial full load.
- Include BI calculations, filters, joins, drill paths, default formats, access controls, and scheduled extracts in regression scope.
- Benchmark representative queries and concurrent workloads on comparable data, resources, and warm/cold conditions.
- Verify that security migration does not broaden access through service accounts, shared roles, public extracts, or test environments.
- Do not “repair” target results to match a known-bad source without an approved business rule.
- Record accepted differences with business rationale and an expiration/review point where temporary.

## Required outputs

Adapt depth to the request, but include:

1. Acceptance criteria and requirements-to-test traceability matrix
2. Baseline definitions, consistency points, comparison rules, and tolerances
3. Test coverage across data, pipelines, semantics/BI, security, performance, and operations
4. Reconciliation results and variance/defect register with disposition and evidence
5. Dual-run observations and residual-risk assessment
6. Go/no-go recommendation with explicit approvers and conditions
7. Hypercare measures and legacy-decommissioning evidence checklist

## Quality gate

Do not recommend cutover with open critical variances, unaligned snapshots, untested critical consumers, unapproved semantic differences, inadequate rollback evidence, unresolved security exposure, or missing business and operational acceptance. A high test count does not compensate for missing risk coverage.
