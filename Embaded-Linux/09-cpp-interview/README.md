# C++ basics for an embedded Linux interview

Use the [100 interview questions](100-interview-questions.md) for study and the [100-question quick revision page](../000-last-moment/09-cpp-interview/questions-and-answers.md) before the interview. The interview material assumes broadly available modern C++. The lab targets **C++17**. Questions involving a newer standard, such as C++20's span and erase_if, identify it explicitly. Confirm the team's compiler, language standard and exception policy when discussing deployment.

## Start with types and lifetime

Be able to draw three separate things: the value, the object that owns it, and any non-owning reference to it. Explain when each ceases to be valid.

- Use an owning standard-library type such as a string or vector for stored data. Prefer a value or scoped owner to a manually paired allocation and release.
- A const reference avoids a copy for a read-only call. If a service stores the reference beyond the call, it also needs an ownership and lifetime agreement.
- A pointer can represent optional access. A non-null pointer by itself proves neither ownership nor that an object is still alive.
- A view such as string_view refers to someone else's memory. Constructing a view from a temporary string and keeping the view after the expression is a lifetime bug.
- For a resource like an open descriptor, use a scoped owner that releases it on every exit path. A read-only reference or pointer to that owner does not transfer ownership. [RAII](https://en.cppreference.com/cpp/language/raii) · [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)

## Be ready to explain object and interface design

Use a plain struct for data that naturally fits a record. Use a class when you need to enforce invariants or hide implementation details. An interface such as a sample source lets the same service consume a recorded fixture and a real device. Use a virtual destructor when users can delete through the base interface. Passing a polymorphic object by value as its base type can slice the derived part.

For copy and move questions, start with what the object owns. A vector or unique owner already manages resources. Default member behavior is often the right design. std::move only changes the expression category. The selected constructor or assignment performs any transfer. Keep code that receives a moved-from object within the type's documented contract.

## Choose containers by access pattern

| Situation | Starting choice | What to verify |
| --- | --- | --- |
| Batch of decoded readings | vector | Expected growth, reference invalidation and allocation behavior |
| Fixed-size protocol field | array | Field size in bytes and explicit wire encoding |
| Stable key order for diagnostics | map | Whether sorted iteration is needed and whether memory fits |
| Fast device-ID lookup without ordering | unordered_map | Hashing, worst-case behavior, allocation and expected size |
| Fixed-capacity stream of recent readings | Bounded buffer | Overflow policy, ownership and thread safety |

Before keeping a vector reference or iterator, check what the next operation can invalidate. Reserve can prevent reallocation until capacity is exceeded, but does not create elements. Describe expected and worst-case workload rather than only Big O. [vector reference](https://en.cppreference.com/cpp/container/vector)

## Explain failure and concurrency explicitly

Use status returns or exceptions according to the product's error-handling policy. Validate input at runtime. A release build may compile assertions out, so a protocol parser cannot rely on assert for length checks. A mutex protects a multi-field invariant. An atomic protects the operations performed on that atomic itself. A queue also needs bounded capacity, a wake-up policy and a defined shutdown path. volatile does not make shared state thread-safe.

For embedded interviews, explain how this maps onto a native device service: a bounded reader owns its buffers, decodes fixed-width values, records validity and timestamp, and passes validated readings to a service. The browser consumes a typed API. Avoid interpreting incoming wire bytes by casting them to a native struct.

## Runnable practice

The [language basics example](language-practice.cpp) covers namespaces, function overloading, a virtual interface and vector capacity. The [C++ measurement example](measurement-practice.cpp) covers a virtual interface, unique ownership, bounded decoding, negative readings, and invalid or incomplete input. It uses synthetic data.

Run from this directory:

```sh
build_dir=$(mktemp -d)
c++ -std=c++17 -Wall -Wextra -Wpedantic -Werror measurement-practice.cpp -o "$build_dir/readings"
"$build_dir/readings"
c++ -std=c++17 -Wall -Wextra -Wpedantic -Werror language-practice.cpp -o "$build_dir/language-practice"
"$build_dir/language-practice"
```

Expected outputs are `C++ measurement checks passed` and `C++ language checks passed`. Try adding a second source that returns a truncated frame. Explain where the invalid result is handled and how a real serial decoder would retain a partial frame across reads. For the role interview, finish by explaining exposure through the [React instrument dashboard](../05-react-device-interface/notes.md) and packaging with [Yocto](../02-yocto-build/notes.md).
