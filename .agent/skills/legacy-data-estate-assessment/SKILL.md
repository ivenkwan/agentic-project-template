---
name: legacy-data-estate-assessment
description: Assess legacy and existing analytical data estates before modernization. Use for data warehouse discovery, asset and consumer inventories, ETL/ELT and SQL dependency analysis, usage and workload profiling, migration complexity and risk screening, dormant-asset identification, current-state architecture assessments, modernization business-case baselines, and initial retain/retire/rehost/replatform/refactor/rebuild disposition analysis across on-premises, cloud, or hybrid environments.
---

# Legacy Data Estate Assessment

Build an evidence-led baseline that supports architecture and migration decisions. Do not select a target platform during discovery unless the user explicitly requests a separate options assessment.

## Workflow

1. **Frame decisions and scope.** Identify business capabilities, platforms, data domains, pipelines, BI assets, downstream consumers, regulatory boundaries, and the decisions the assessment must support.
2. **Build a connected inventory.** Cover tables, views, files, schemas, stored procedures, ETL/ELT jobs, schedules, reports, semantic models, extracts, APIs, service accounts, owners, and consumers. Assign stable asset IDs.
3. **Collect and grade evidence.** Use catalogs, system metadata, scheduler logs, lineage, transformation code, query history, incidents, quality results, service levels, and cost records. Mark findings observed, inferred, assumed, or unknown.
4. **Analyze usage and business value.** Trace assets to business capabilities, critical decisions, reports, metrics, interfaces, and owners. Separate asset existence from actual use. Cover daily, monthly, quarterly, and year-end peaks where evidence is available.
5. **Map dependencies.** Connect sources, datasets, jobs, shared dimensions, semantic objects, and consumers. Identify cycles, orphaned objects, hidden extracts, shared schedules, and single points of failure.
6. **Profile workload and complexity.** Assess data volume and growth, change rate, concurrency, latency, transformation complexity, custom code, procedural logic, scheduling windows, quality risk, sensitivity, and operational criticality.
7. **Screen dispositions.** Propose retain, retire, archive, consolidate, rehost, replatform, refactor, rebuild, or replace candidates. Treat automated scores as screening aids, not migration decisions.
8. **Establish the baseline.** Summarize run cost and delivery pain only where evidence exists. State time period, units, exclusions, and assumptions for any savings or effort range.
9. **Prioritize discovery gaps.** Assign an owner and resolution point to unknowns that could change target architecture, sequence, estimate, or acceptance criteria.

Read [references/assessment-guide.md](references/assessment-guide.md) for evidence collection, scoring anchors, interview prompts, and the assessment deliverable structure.

## Deterministic inventory screening

When a CSV inventory is available, use `scripts/score_inventory.py` to calculate transparent complexity, criticality, and risk scores:

```bash
python3 scripts/score_inventory.py inventory.csv --output-dir assessment_output
```

The script validates inputs, emits scored assets and a JSON summary, and flags low-usage assets for manual retirement review. Read the script header for the input schema. Never present its output as measured effort, business value, or an automatic disposition.

## Analysis rules

- Preserve raw evidence separately from interpreted findings.
- Include consumers and interfaces in lineage; a table-only graph is insufficient for migration.
- Do not label an asset unused from a short query-log window or missing telemetry alone.
- Treat high criticality and low usage as a review signal, not a contradiction to hide.
- Separate inherent complexity from poor documentation and from target-platform uncertainty.
- Identify data quality defects already present at source; do not assign them automatically to migration.
- Do not equate code volume with business criticality or migration effort.
- Surface compliance, residency, retention, encryption, and privileged-access constraints early.
- Make every priority recommendation traceable to evidence and a decision criterion.

## Required outputs

Adapt depth to the request, but include:

1. Executive findings and decisions enabled
2. Scope, evidence sources, coverage window, and confidence limitations
3. Connected current-state inventory and dependency/consumer map
4. Workload, usage, complexity, criticality, quality, security, and operational findings
5. Dormant-asset and consolidation candidates with verification steps
6. Initial disposition matrix with rationale and confidence
7. Material risks, assumptions, unknowns, owners, and next evidence actions
8. Measurable baseline for subsequent architecture, planning, and benefits tracking

## Quality gate

Before completing the assessment, verify that critical business capabilities and consumers are represented, shared components and cycles are visible, scoring inputs have declared provenance, peak workloads are considered, and no precise cost, effort, or savings claim lacks a stated basis.
