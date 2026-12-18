# C, C++, Rust and the device boundary

You can stay frontend-focused while explaining native integration in senior-level terms. The browser consumes a contract exposed by a device service. The service owns device access, framing, validation, timing and error reporting. The native code should expose typed values and quality flags to the UI, with independently enforced authorization for configuration or calibration actions.

## Prepare one language well

| Topic | C | C++ | Rust |
| --- | --- | --- | --- |
| Memory and ownership | Pointers, lengths, initialization, lifetime and paired allocation/free | RAII, value semantics, scoped resources and smart pointers | Ownership, borrowing, lifetimes and safe wrappers around unsafe interfaces |
| Errors | Return status with an explicit output contract | Error types or exceptions according to the codebase, with RAII cleanup | Result for failures and Option for absence |
| Data formats | Fixed-width types and explicit decoding | Fixed-width types, bytes and explicit decoding | Fixed-width integers and checked slices |
| Concurrency | Use OS or C library primitives and define ownership | Mutexes, atomics, thread lifetime and bounded queues | Thread-safe types and synchronization, with bounded channels |

Use bounds checks before decoding. Avoid relying on compiler struct padding, native byte order or alignment for a wire format. Use fixed-width values, define signedness and scaling, and reject unsupported versions. For a real device with a continuous byte stream, handle partial reads and multiple frames per read.

## Offline C exercise

The [fixture parser](decode-sample.c) decodes a synthetic instrument frame, not a real product protocol. It checks length and version, reconstructs a signed big-endian reading and preserves a quality flag. Copy the logic into your preferred language to practise explaining ownership and error cases.

From this folder, with a C compiler installed:

```sh
cc -std=c11 -Wall -Wextra -Werror decode-sample.c -o /tmp/interview-decode-sample
/tmp/interview-decode-sample
```

The test cases cover a positive sample, a negative sample, an invalid version and a truncated frame. This is a host-side exercise. The deployed application would build with the target's toolchain and test against recorded and live device data.

## Concurrency example

A reader thread validates frames and publishes state through a bounded queue. A service worker consumes the queue and serves browser clients. If a chart consumer falls behind, it can receive a downsampled current view. If exact records must be preserved, acquisition needs its own reliable recording path. Keep queue bounds, loss counters and shutdown behavior explicit.

For a C++-focused interview, continue with the [C++ study guide](../09-cpp-interview/README.md) and [quick revision Q&A](../000-last-moment/09-cpp-interview-question-and-answer.md).

## What is an interface?

**Q. What is an interface?**

**Answer.** An interface is a contract between components. It defines what a caller can request, what results and errors to expect, and any rules for timing, ownership, or concurrency. A language-level interface, such as an abstract C++ class, expresses part of that contract. An API, device protocol, or hardware abstraction layer can also be an interface.

**Embedded example.** A measurement service consumes a source abstraction. A real implementation reads the board and a fixture implementation returns recorded frames. Agree on units, quality, acquisition timestamps, deadline behavior, and the meaning of no reading. Then run the same contract cases against both implementations and hardware-specific tests against the target. [C++ sample source example](../09-cpp-interview/measurement-practice.cpp)

**Follow-up.** What does a mock prove? It lets you reproduce particular inputs, timeouts and errors and verify the caller's behavior. Hardware integration still needs to verify the real driver, timing, and device behavior.
