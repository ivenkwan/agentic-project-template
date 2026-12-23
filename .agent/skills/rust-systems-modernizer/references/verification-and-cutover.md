# Verification and cutover

## Contents

- Contract matrix
- Equivalence test strategy
- Performance evidence
- Cutover and rollback
- Completion evidence

## Contract matrix

For each observable behavior record:

| Field | Required content |
|---|---|
| Contract | Stable identifier and consumer-facing meaning |
| Legacy evidence | Source location, test, fixture, trace, or documentation |
| Compatibility target | Exact, intended, or approved changed behavior |
| Rust implementation | Module and boundary responsible |
| Verification | Test/harness and representative cases |
| Difference | None, known, suspected, or approved; include rationale |
| Operational control | Telemetry, alert, feature flag, or reconciliation |
| Status | Unverified, passing, failing, waived, or accepted |

Do not mark a contract equivalent because code compiles or a happy-path test passes.

## Equivalence test strategy

Select layers according to risk:

1. **Characterization:** lock down legacy observable behavior before replacement.
2. **Unit/property:** exercise domain rules, invariants, boundary values, and generated input classes.
3. **Differential:** run legacy and Rust with the same logical inputs and normalize only differences proven irrelevant.
4. **Contract/integration:** verify real protocols, persistence, configuration, errors, and side effects with representative dependencies.
5. **Fuzzing:** target parsers, binary/text formats, FFI inputs, state machines, and untrusted input.
6. **Concurrency:** exercise races, lock ordering, cancellation, timeouts, backpressure, and shutdown; use specialized model/testing tools when warranted.
7. **Fault injection:** cover crashes, partial writes, network failures, disk/resource exhaustion, dependency timeouts, and repeated retries.
8. **Soak/recovery:** observe leaks, drift, fragmentation, restart behavior, and long-running queues.

For differential testing, control clocks, randomness, environment, locale, time zones, dependency versions, and external state. Compare outputs, errors, side effects, ordering, and resource cleanup. Save minimized counterexamples as regression tests.

## Performance evidence

Baseline before optimizing. Use equivalent production-representative data, release/configuration modes, warm-up, concurrency, hardware, and dependency conditions. Separate microbenchmarks from end-to-end service results.

Report as applicable:

- Throughput and achieved load.
- Median and tail latency, not only averages.
- CPU, resident/allocated memory, allocations, and peak footprint.
- Startup, shutdown, and recovery time.
- Runs/samples, dispersion, environment, and tool/command.
- Regressions and confidence limits rather than unsupported precision.

Investigate correctness under load before accepting a faster result. A path that skips work, retries, validation, or cleanup is not an equivalent benchmark.

## Cutover and rollback

Prefer an incremental sequence:

1. Deploy dark or disabled with full observability.
2. Compare shadow results only when side effects are safely isolated.
3. Shift a bounded cohort or traffic percentage.
4. Reconcile business outcomes and technical service levels.
5. Expand only while acceptance criteria hold.
6. Retain a tested rollback path for the agreed observation window.
7. Remove legacy code only after explicit retirement approval.

Define numeric or otherwise observable acceptance/rollback triggers before release. Include error mix, business correctness, data reconciliation, tail latency, saturation, memory, and operational alerts. Name the decision owner and observation window where possible.

For stateful systems, prove that rollback handles data written by the new path. If it cannot, define forward recovery, dual-read compatibility, or a stop condition instead of claiming rollback is available.

## Completion evidence

Attach or reference:

- Exact commands and environment used.
- Test/build results and unexecuted checks.
- Differential corpus scope and unresolved mismatches.
- Benchmark setup and raw result location.
- Unsafe/FFI and dependency registers.
- Monitoring dashboard/alerts and rollback test evidence.
- Approved behavior changes and known limitations.

Use “verified,” “unverified,” “not applicable,” and “blocked” precisely. Never convert missing evidence into a passing result.
