# Target Data Architecture Guide

## Contents

- Architecture drivers and NFRs
- Pattern selection
- Modeling and semantics
- Processing invariants
- Governance, security, and operations
- Option evaluation and ADRs
- Target-architecture deliverable

## Architecture drivers and NFRs

Start with measurable requirements. Replace placeholders with observed or agreed values and record their provenance.

| Driver | Example measure | Design consequence to examine |
|---|---|---|
| Freshness | 95% of critical datasets available within an agreed interval | CDC versus batch, orchestration, recovery, cost |
| Query service | Response targets by workload class and percentile | Storage layout, compute isolation, caching, semantic design |
| Concurrency | Simultaneous users/jobs at identified peaks | Workload management, scaling, capacity and cost controls |
| Volume/change | Stored size, daily change, growth, retention | Partitioning, lifecycle, incremental processing, transfer |
| Recovery | RTO, RPO, maximum tolerable data loss | Replication, backups, replay, region/site design |
| Quality | Critical rules and acceptable defect thresholds | Contracts, validation, quarantine, ownership, observability |
| Protection | Classification, residency, retention, audit | Encryption, access policy, masking, topology, logging |
| Delivery | Release frequency, environments, team skills | Modularity, CI/CD, managed services, platform operating model |
| Economics | Unit-cost and budget constraints | Workload isolation, lifecycle, efficiency, commitment versus elasticity |

Do not use a single “performance must be fast” requirement. Separate ingestion, transformation, interactive query, scheduled BI, export, and recovery workloads.

## Pattern selection

### Warehouse, lakehouse, or hybrid

- Prefer a warehouse-centered pattern when governed relational analytics, predictable SQL workloads, and managed consumption dominate.
- Prefer a lakehouse-centered pattern when open storage, diverse data types, data science/engineering interoperability, and scalable processing dominate.
- Prefer a hybrid when distinct workloads, regulatory boundaries, existing investments, or transition needs justify multiple engines. Define authoritative storage, interoperability, metadata, security, and data-copy boundaries explicitly.

### Centralized, domain-oriented, or federated

- Centralize shared platform capabilities, controls, and enterprise semantics where consistency is essential.
- Assign domain ownership where teams have the knowledge and accountability to operate reliable data products.
- Avoid federating ownership without enforcing contracts, interoperability, cataloging, quality, and consumer-oriented service levels.

### Batch, micro-batch, CDC, or streaming

Choose by consumer latency and source capability. For every incremental pattern, define event time versus processing time, ordering, duplicates, deletes, snapshots, schema changes, replay, and recovery. Do not call frequent micro-batches “real time.”

## Modeling and semantics

Apply models by purpose:

- **Raw/staging:** Preserve source evidence and support replay; avoid premature business transformations.
- **Integration/conformance:** Resolve entities, keys, reference data, historization, and shared rules.
- **Dimensional:** Support consistent analytical consumption with explicit grain, conformed dimensions, facts, and slowly changing behavior.
- **Data Vault or similar integration modeling:** Support auditable, adaptable integration where source change and historization justify its structures and automation.
- **Normalized operational-style models:** Use where update behavior and integrity needs warrant them; do not assume they are ideal consumption models.
- **Wide/denormalized products:** Use for specific consumption or performance needs while preserving lineage to authoritative logic.

For every data product, define grain, keys, authoritative source, owner, quality expectations, freshness, classification, retention, schema-evolution policy, and consumers.

For shared metrics, specify name, business meaning, formula, filters, time basis, granularity, currency/unit, dimensions, owner, version, and approved exceptions. Resolve source-system versus enterprise definitions rather than blending them silently.

## Processing invariants

Require these behaviors where applicable:

1. Rerunning the same input does not create unintended duplicates or different accepted results.
2. A load can be replayed from durable raw input or a recoverable checkpoint.
3. Watermarks and snapshots identify exactly which source changes are included.
4. Late and out-of-order data have explicit correction and restatement behavior.
5. Deletes and source purges are represented according to business and retention rules.
6. Schema additions, type changes, and removed fields have compatible or intentionally breaking behavior.
7. Partial failures do not publish incomplete certified outputs without a visible state.
8. Backfills do not corrupt current incremental state.
9. Orchestration records lineage, data quality, freshness, and ownership for incident response.

## Governance, security, and operations

Design controls as executable policy and monitored behavior:

- Classify at domain and dataset/column level; propagate handling requirements through lineage.
- Use named identities and least privilege for users, workloads, and automation; control service-account inheritance.
- Apply row/column policies, masking/tokenization, secure views, or isolated products according to consumer need.
- Define development and test-data controls; do not copy restricted production data by default.
- Establish retention, deletion, legal hold, residency, audit, and subject-rights behavior where applicable.
- Monitor service-level indicators for freshness, completeness, quality, query service, failures, and cost.
- Define alert ownership, runbooks, escalation, backup, restore testing, disaster recovery, and capacity review.
- Measure unit economics such as cost per successful pipeline run, consumed data product, or workload class where meaningful.

## Option evaluation and ADRs

Use weighted criteria derived from requirements. A reasonable starting set is:

- Functional/workload fit: 20%
- Security, privacy, and regulatory fit: 15%
- Performance, scalability, and resilience: 15%
- Migration and delivery feasibility: 15%
- Operability and observability: 10%
- Semantic, metadata, and interoperability fit: 10%
- Skills and operating-model fit: 5%
- Total cost and commercial/exit considerations: 10%

Change weights with stakeholders and run sensitivity analysis. Do not let a small difference in weighted score conceal a mandatory requirement failure.

Use this ADR structure:

```markdown
# ADR: [Decision]
Status: proposed | accepted | superseded
Context and drivers:
Requirements and constraints:
Options considered:
Evaluation and evidence:
Decision:
Consequences and trade-offs:
Security/operational/migration implications:
Risks and mitigations:
Reversal or review triggers:
Owner and approvers:
```

## Target-architecture deliverable

1. Executive architecture intent and outcomes
2. Requirements, NFRs, constraints, and assumptions
3. Current constraints and target principles
4. Business information and semantic architecture
5. Logical data/integration architecture and trust boundaries
6. Data product/model standards and processing behavior
7. Governance, security, privacy, and compliance architecture
8. Physical/deployment options and evaluation, if requested
9. Observability, resilience, performance, and FinOps design
10. Transition architecture, coexistence boundaries, and migration implications
11. ADR register, risks, unresolved decisions, and validation roadmap

Provide diagrams plus explanatory text and traceability. A diagram without decisions, ownership, and behavior is not an implementable architecture.
