# Architecture and risk controls

## Contents

- Crate and module boundaries
- Ownership and concurrency
- Errors, panics, and lifecycle
- FFI and unsafe register
- Data and interface compatibility
- Security and dependency governance

## Crate and module boundaries

Derive boundaries from domain cohesion, deployment needs, compile-time isolation, and stable interfaces—not from legacy package names alone.

Use a default split when it improves clarity:

- **Domain:** deterministic state and rules with minimal infrastructure dependencies.
- **Application:** use-case orchestration, transactions, retries, and ports.
- **Adapters:** storage, network, clock, filesystem, FFI, and platform integrations.
- **Entry points:** CLI/service/process composition and configuration.
- **Compatibility:** temporary legacy contracts and translation logic, clearly marked for retirement.

Avoid both a single catch-all crate and premature crate-per-class decomposition. Keep public APIs narrow and test core behavior without requiring production infrastructure.

## Ownership and concurrency

Choose from evidence:

| Requirement | Starting design question |
|---|---|
| Single owner with sequential mutation | Can ownership remain local with `&mut` at controlled boundaries? |
| Multiple readers with limited writers | Are read/write scope and contention understood before selecting a lock? |
| Independent work items | Can ownership move between workers with bounded queues and explicit completion? |
| Shared cache or registry | What are consistency, eviction, failure, and shutdown requirements? |
| Blocking native or synchronous I/O | How is blocking isolated from latency-sensitive execution? |
| Cancellation and timeout | Who owns the task, how is cancellation observed, and what cleanup must complete? |
| Lock-free or atomic algorithm | What protocol proves correctness, and which concurrency tests justify the complexity? |

Do not sprinkle `Arc`, `Mutex`, channels, or async across the port as mechanical substitutes. Specify lock ordering, queue bounds, backpressure, task supervision, cancellation, and graceful shutdown. Consider deadlock and race testing proportional to risk.

## Errors, panics, and lifecycle

Create an error taxonomy before mapping exceptions or return codes:

- Expected domain rejection.
- Retryable dependency failure.
- Non-retryable external failure.
- Configuration or operator error.
- Invariant violation or programming defect.

Preserve public error codes/messages where contractual; keep internal diagnostics structured and non-sensitive. Define panic policy at process and FFI boundaries. Do not convert every defect into a recoverable error or every external failure into a panic.

Specify startup validation, partial initialization cleanup, signal handling, connection draining, final flush, resource close, and termination exit behavior.

## FFI and unsafe register

Record every unsafe boundary with:

- Location and purpose.
- Raw types and ABI requirements.
- Pointer validity, alignment, length, encoding, and lifetime invariants.
- Allocation/deallocation owner and exact matching functions.
- Threading, reentrancy, aliasing, and callback rules.
- Panic/unwind containment and failure behavior.
- Safe wrapper invariant and why callers cannot violate it.
- Tests and tools used, plus unsupported cases.

Reject abstractions that claim safety while allowing safe callers to violate their invariants. Prefer removing the unsafe boundary over expanding its use.

## Data and interface compatibility

Version any intentional protocol or schema change. Test defaults, missing and unknown fields, precision, timestamps, encodings, duplicate keys, large payloads, and backward/forward read compatibility as required.

For persistent-state migrations, specify backup, validation, batching, idempotency, concurrent old/new writers, reconciliation, and restoration. Never infer that a code rollback also rolls back mutated data.

## Security and dependency governance

Review trust boundaries, input validation, path handling, command execution, deserialization, secrets, logging, authentication/authorization propagation, and resource limits. A memory-safe core does not make unsafe adapters or application logic secure.

For each new dependency record purpose, alternatives considered, direct/transitive footprint, license compatibility, maintenance and release evidence, target support, feature flags, unsafe/native components, and update strategy. Pin or lock according to existing project policy. Run available vulnerability, license, and supply-chain checks without treating them as substitutes for design review.
