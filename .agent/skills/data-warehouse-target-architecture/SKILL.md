---
name: data-warehouse-target-architecture
description: Design target-state enterprise data warehouse, lakehouse, and hybrid analytical architectures. Use for legacy data warehouse modernization target architectures, architecture principles and NFRs, warehouse versus lakehouse decisions, data modeling and historization, batch/CDC/streaming integration, semantic and metrics layers, data products or domain-oriented designs, governance and security, lineage and observability, resilience and FinOps, technology option evaluation, reference architectures, and architecture decision records.
---

# Data Warehouse Target Architecture

Produce a target architecture that traces every consequential choice to business, data, operational, regulatory, and financial drivers. Keep logical design distinct from product selection.

## Workflow

1. **Define architecture drivers.** Capture business capabilities, consumer personas, workload classes, latency, concurrency, data volume and growth, schema evolution, quality, recovery, security, residency, retention, cost, skills, and delivery constraints.
2. **Write measurable NFRs.** Define service levels, RTO/RPO, freshness, query response expectations, throughput, recovery, auditability, scalability, and operability. Record peak and exception behavior, not only averages.
3. **Establish information semantics.** Identify authoritative sources, business entities and keys, metric definitions, ownership, time semantics, historization, quality rules, and data contracts before physical modeling.
4. **Select the architectural style.** Evaluate warehouse, lakehouse, or hybrid; centralized or domain-oriented ownership; batch, micro-batch, CDC, or streaming; ETL or ELT. Justify fit rather than following trends.
5. **Design the logical layers.** Specify source, ingestion, raw or staging, conformance/integration, historized or dimensional structures where appropriate, consumption, semantic, and serving layers. Add metadata, lineage, policy, and observability as cross-cutting capabilities.
6. **Design processing behavior.** Cover idempotency, replay, watermarks, CDC ordering, deletes, late-arriving data, schema drift, deduplication, backfills, transaction boundaries, and dependency-aware orchestration.
7. **Design controls.** Apply classification, least privilege, row/column controls, masking or tokenization, encryption, retention, residency, audit, privacy, and secure development requirements by data domain and consumer.
8. **Design operability and economics.** Include environments, CI/CD, testing, monitoring, service-level indicators, incident response, workload isolation, capacity, backup/recovery, data lifecycle, unit-cost measures, and legacy exit considerations.
9. **Evaluate options.** Compare viable alternatives with weighted, requirement-linked criteria. Include current-state retention where reasonable and expose lock-in, egress, skills, interoperability, and exit costs.
10. **Record decisions and transition implications.** Create ADRs and identify what must change in migration sequencing, testing, operating model, and consumer transition.

Read [references/architecture-guide.md](references/architecture-guide.md) for pattern selection, modeling guidance, evaluation criteria, ADR structure, and the target-architecture deliverable template.

## Decision rules

- Use a hybrid architecture when workloads or constraints genuinely differ; do not force a single pattern across all domains.
- Choose dimensional, Data Vault, normalized, wide-table, or other models by consumption, change, audit, and integration needs. Avoid applying one modeling method to every layer.
- Treat a semantic or metrics layer as part of the architecture when multiple consumers depend on consistent business definitions.
- Use streaming only when a measurable latency requirement justifies its operational complexity.
- Separate raw preservation from trusted consumption and define the controls required to promote data between them.
- Design reproducible pipelines: rerunning a load must not silently duplicate or change accepted results.
- Address BI reports, semantic models, extracts, APIs, data sharing, and downstream applications as first-class consumers.
- Make shared platform services explicit: identity, catalog, lineage, quality, orchestration, observability, secrets, networking, deployment, and support.
- Confirm version-specific capabilities and syntax against current vendor documentation before product-specific implementation.

## Required outputs

Adapt depth to the request, but include:

1. Architecture drivers and measurable NFRs
2. Current constraints and target design principles
3. Logical architecture and information/semantic model
4. Integration, processing, storage, consumption, governance, security, and observability patterns
5. Physical/deployment options and requirement-linked comparison where requested
6. Resilience, performance, cost, operating-model, and migration implications
7. ADRs with alternatives, trade-offs, risks, and review/reversal triggers
8. Phased transition view, unresolved decisions, and validation actions

## Quality gate

Reject the design if it is only a product diagram, lacks consumer and semantic treatment, leaves NFRs unmeasurable, omits security or operational ownership, hides material trade-offs, or cannot explain how the legacy estate transitions into the target state.
