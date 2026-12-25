# Source-language playbooks

## Contents

- Shared controls
- Java to Rust
- C to Rust
- Python to Rust
- Interoperability choices

## Shared controls

Identify the exact compiler/runtime, language version, dependencies, target platforms, and build modes before mapping behavior. Inspect call sites and tests; a local construct can have system-wide semantics.

Create a semantic map for every affected contract: source behavior, Rust representation, evidence, intentional difference, and approver. Keep byte/Unicode, numeric, time, ordering, error, and side-effect decisions explicit.

## Java to Rust

### Inspect JVM-specific behavior

| Java behavior | Migration control |
|---|---|
| `null`, optional values, and null-driven failures | Distinguish absence from invalid input; use `Option` only where absence is meaningful and preserve boundary errors. |
| Checked/unchecked exceptions and exception hierarchies | Classify expected, retryable, fatal, and programming failures; preserve externally visible status/error mapping. |
| `equals`, `hashCode`, identity comparison, and mutable keys | Specify value versus identity equality and hash stability before using Rust collections. |
| Primitive overflow, casting, division, and floating point | Match widths, signedness, rounding, NaN/infinity behavior, and divide-by-zero semantics deliberately. |
| `BigDecimal`/`BigInteger` | Do not replace exact or arbitrary-precision values with primitive numbers without an approved range/precision analysis. |
| UTF-16 strings, charset conversion, collation, and normalization | Define the boundary encoding and test supplementary characters, malformed input, and locale-sensitive operations. |
| Dates, time zones, calendars, and daylight-saving transitions | Preserve instant versus local-time meaning, zone database behavior, precision, and formatting. |
| Interface/default methods, inheritance, overloads, and dynamic proxies | Inspect runtime dispatch and framework use; select traits, enums, composition, or explicit registries from actual needs. |
| Reflection, annotations, class loading, and generated code | Inventory runtime discovery and generated sources; provide explicit registration or equivalent generation. |
| Serialization and ORM behavior | Preserve schemas, field names, defaults, unknown-field handling, transactions, lazy loading, and flush timing. |
| Threads, executors, synchronization, volatile fields, interruption, and virtual threads | Derive the actual happens-before, cancellation, backpressure, and blocking requirements; do not equate thread count with concurrency semantics. |
| GC, finalizers, and resource cleanup | Replace lifetime assumptions with deterministic ownership and explicit close/shutdown behavior. |

### Prefer these mappings when justified

- Map sum types and sealed hierarchies to enums; map stable extension points to traits.
- Map implementation inheritance to composition unless behavior genuinely requires another mechanism.
- Map nullable return values to `Option` and recoverable failures to a domain-specific `Result`; do not collapse both into one generic error.
- Map mutable shared state to owned state with controlled access or message passing; do not default to `Arc<Mutex<T>>` without contention and deadlock analysis.
- Map streams to iterators only when laziness, short-circuiting, exception behavior, and resource closure remain equivalent.

## C to Rust

### Inspect memory and ABI behavior

| C behavior | Migration control |
|---|---|
| Raw pointers, null pointers, pointer arithmetic, and provenance | Encode nullability, validity, length, alignment, lifetime, and ownership; avoid converting pointers to references until invariants hold. |
| Manual allocation and ownership transfer | Identify allocator, free function, ownership direction, and failure paths on both sides of every boundary. |
| Arrays, buffers, sentinel values, and separate lengths | Prefer slices or owned buffers internally; validate lengths before constructing safe references. |
| Mutable and immutable aliasing | Enforce Rust aliasing rules; never create simultaneous incompatible references to satisfy legacy C patterns. |
| Integer widths, signedness, overflow, shifts, and bit operations | Use explicit-width types and checked/wrapping operations according to observed and intended behavior; do not reproduce undefined behavior accidentally. |
| Struct layout, padding, packing, unions, and bit-fields | Specify ABI layout explicitly and verify size, alignment, offsets, and bit ordering on each target. |
| Endianness and unaligned access | Convert at boundaries and avoid reference creation to potentially unaligned data. |
| C strings and arbitrary bytes | Distinguish NUL-terminated strings, length-delimited bytes, and Unicode; preserve embedded NUL and invalid UTF-8 cases. |
| `errno`, return codes, signals, `setjmp`/`longjmp`, and process-global state | Map error channels and nonlocal control flow explicitly; audit global state and async-signal constraints. |
| Atomics and memory ordering | Record the synchronization protocol and required ordering; avoid weakening ordering as an optimization without proof. |
| Callbacks and thread-local state | Define lifetime, reentrancy, threading, panic containment, and cleanup rules for every callback. |

### Contain native interop

- Keep `extern` declarations and raw bindings in a small internal module; expose a safe Rust API with documented invariants.
- Use explicit C ABI representation where required. Treat generated bindings as reviewed source, not proof of correctness.
- Decide who may destroy each object, which threads may call it, whether calls may reenter, and how panics are prevented from crossing an incompatible FFI boundary.
- Place `unsafe` in the smallest possible scope and attach a safety justification that identifies the invariants making the operation valid.
- Test boundary failures, nulls, invalid lengths, allocation failure policy, callback reentrancy, shutdown, and concurrent use.
- Run suitable memory/concurrency tools on both legacy C and FFI adapters. Use Miri only where its supported execution model fits; do not treat a clean tool run as a proof of all behavior.

## Python to Rust

### Inspect runtime and dynamic behavior

| Python behavior | Migration control |
|---|---|
| Arbitrary-precision integers and mixed numeric operations | Prove value ranges before choosing fixed-width integers; retain arbitrary precision where required. |
| Dynamic typing, duck typing, monkeypatching, and runtime introspection | Recover actual value shapes from call sites and runtime evidence; model valid variants explicitly rather than creating a universal dynamic value everywhere. |
| `str` versus `bytes`, filesystem encoding, and normalization | Preserve Unicode/byte boundaries and invalid-input behavior; avoid lossy implicit decoding. |
| Equality, hashing, truthiness, and cross-type comparisons | Define domain equality and hashing explicitly; test booleans, numbers, empty containers, and custom objects. |
| Dict/set iteration and ordering | Determine whether insertion order, sorted order, stable output, or no order is part of the contract. |
| Exceptions, exception groups, and traceback-dependent handling | Preserve error categories and retry behavior; do not expose internal Rust errors where stable public errors are required. |
| Generators, iterators, context managers, and destructors | Preserve laziness, early termination, cleanup, and resource lifetime; do not eagerly collect without a boundedness decision. |
| Mutability, aliasing, shallow/deep copying, and default arguments | Identify shared mutable objects and copy boundaries before assigning Rust ownership. |
| Async tasks, cancellation, timeouts, and backpressure | Specify task ownership, cancellation propagation, queue bounds, blocking-call handling, and shutdown semantics. |
| Threads, processes, native extensions, and the GIL | Distinguish parallelism from concurrency and identify which operations previously released the GIL. |
| Import side effects and global registries | Replace implicit initialization with explicit lifecycle management while preserving required ordering. |
| Serialization frameworks and validation | Preserve aliases, defaults, coercion, unknown-field handling, validation order, and produced error payloads. |

### Prefer these mappings when justified

- Map closed dynamic shapes to structs/enums and open validated payloads to a bounded boundary representation.
- Map generators to iterators or streams only after checking cleanup and backpressure.
- Map context managers to RAII guards and explicit async cleanup where needed.
- Map process parallelism to explicit worker ownership and message protocols; do not assume async Rust preserves throughput.
- Replace monkeypatched behavior with configuration, traits, or explicit registration only at tested seams.

## Interoperability choices

Select the least permanent coupling that meets the migration slice:

- **In-process FFI:** appropriate for narrow native interfaces with explicit ownership and ABI tests; highest soundness burden.
- **Subprocess or worker boundary:** appropriate for crash isolation or incompatible runtimes; account for serialization, backpressure, lifecycle, and latency.
- **Network/service boundary:** appropriate for independently deployable slices; version protocols and handle retries, idempotency, and partial failure.
- **File/data boundary:** appropriate for batch workflows; define schemas, atomicity, locking, encoding, and compatibility.

Do not introduce a new RPC framework, async runtime, serialization stack, or concurrency library solely for translation. Evaluate existing project choices and candidate dependencies for feature fit, target support, MSRV/toolchain compatibility, maintenance, license, transitive footprint, unsafe usage, interoperability, and operational cost.
