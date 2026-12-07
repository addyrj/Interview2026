# 100 C++ interview questions and answers

Study the explanations and examples here. For the same numbered questions in a shorter format, use [quick revision](../000-last-moment/09-cpp-interview/questions-and-answers.md).

## Language and build basics

### 001. What are the main features of C++?

**Answer.** C++ combines procedural code, classes, generic programming with templates, deterministic resource cleanup, and a standard library of containers and algorithms.

**Example or follow-up.** For an instrument service, templates can share parsing logic across value types, RAII can close a file descriptor, and a class interface can switch between real and simulated devices. Inline substitution remains a compiler choice.

### 002. What is the difference between C and C++ for this role?

**Answer.** Both can work close to hardware. C++ adds types and abstractions such as constructors, RAII, templates, overloaded functions and the standard library. Choose based on the existing service, toolchain and resource constraints.

### 003. What is a namespace?

**Answer.** A namespace groups names and prevents collisions. Use qualified names such as std::vector and keep broad using directives out of public headers.

**Example or follow-up.** A project might declare instrument::Sample beside tests::Sample. The qualified names identify distinct types. A using declaration can import just a specific name into a narrow scope.

### 004. What are the main stages from source code to an executable?

**Answer.** Preprocessing handles directives and includes. Compilation and assembly produce object files. Linking resolves symbols and combines objects and libraries. Runtime loading may resolve shared libraries.

### 005. What belongs in a header versus a source file?

**Answer.** Put public declarations in headers and ordinary function definitions in source files. Template definitions and definitions intended to be inline are commonly visible in headers. Use include guards or the supported pragma once convention.

### 006. What is a declaration compared with a definition?

**Answer.** A declaration introduces a name and type or signature. A definition supplies the entity, body or storage as applicable. A missing linkable definition can produce an undefined reference.

### 007. What is the One Definition Rule?

**Answer.** C++ defines how many definitions an entity may have and when equivalent definitions can appear across translation units. Put ordinary external function definitions in one source file. Header-defined templates and inline entities have specific exceptions and requirements.

### 008. How do initialization and assignment differ?

**Answer.** Initialization creates an initial value during construction. Assignment changes a value or state of an existing object. Brace initialization can reject narrowing conversions.

### 009. What does auto do?

**Answer.** It deduces a type from an initializer. Plain auto usually drops top-level const and references. Use auto& to preserve a reference, or const auto& for read-only access by reference.

### 010. What is the difference between local, static and dynamic storage duration?

**Answer.** An automatic object's lifetime follows its scope. Static storage lasts for the program. Dynamic storage is obtained and released through allocation or its owner. These are storage-duration rules and do not require a particular physical memory layout.

### 011. When should you use an enum class?

**Answer.** Use a scoped enumeration for a fixed set of named states. Enumerators stay in the enum's scope and do not implicitly convert to an integer. Validate raw protocol values before mapping them.

### 012. What do const, constexpr and static mean?

**Answer.** const restricts mutation through the declared interface. constexpr permits compile-time evaluation when the expression and context qualify. static has context-dependent effects, such as static storage for a block-local variable or a member shared across instances.

### 013. What is undefined behavior?

**Answer.** It is a condition for which the standard imposes no requirements, such as an out-of-bounds access or a data race. A successful test run does not establish that the code is safe.

### 014. What is the difference between a compiler error, linker error and runtime error?

**Answer.** A compiler error rejects a translation unit. A linker error can result from missing or conflicting symbol definitions. A runtime error appears during execution, such as a device I/O failure or a missing shared library.

### 015. What does inline mean for a C++ function?

**Answer.** It permits qualifying equivalent definitions in multiple translation units under the language rules. It does not guarantee inlining for performance.

**Example or follow-up.** A short inline function in a header can be included by multiple source files. Compilers can inline ordinary functions too. Measure performance and check what the optimizer did.

### 016. What is the difference between a macro and a constexpr value or function?

**Answer.** Macros substitute tokens before compilation. constexpr declarations participate in types, scoping and normal evaluation rules.

**Example or follow-up.** Use a constexpr constant for a sample limit. A function-like macro can evaluate its argument multiple times, so prefer a typed function for calculations.

### 017. How do static_cast, dynamic_cast, const_cast and reinterpret_cast differ?

**Answer.** static_cast performs certain checked-at-compile-time conversions. dynamic_cast checks supported polymorphic casts at runtime. const_cast changes cv qualification. reinterpret_cast performs low-level reinterpretation with strict validity rules.

**Example or follow-up.** Check a dynamic_cast pointer result for null. Avoid using a cast to hide invalid ownership, lifetime or alignment. Removing const does not make a genuinely const object writable.

### 018. What is a translation unit?

**Answer.** It is a source file after preprocessing, including the content brought in from its headers.

**Example or follow-up.** Separate .cpp files compile independently. Use a linker to combine their object files. A name visible in one translation unit is not automatically visible in another.

### 019. Why declare a function in a header before calling it from another file?

**Answer.** The declaration gives the compiler the type and signature. The linker then connects the call to a matching definition.

**Example or follow-up.** A mismatch in namespaces or parameter types can lead to an unresolved external symbol even when a similarly named function exists.

### 020. What do literals such as 10U and 10.0F tell you?

**Answer.** They specify types. 10U has an unsigned integer type suitable for its value and 10.0F is float.

**Example or follow-up.** Be deliberate about signed and unsigned comparisons. For a count that may be negative during validation, validate before converting to the unsigned size used by a container.

[Practise with the C++ exercise](language-practice.cpp)

## Pointers, references and ownership

### 021. What is a pointer versus a reference?

**Answer.** A pointer is a value that can be null, can be reassigned, and must be dereferenced only when valid. A reference aliases an object and cannot be reseated. Both can dangle when the object dies.

### 022. When should you pass by value, const reference or nonconst reference?

**Answer.** Pass small values or deliberately owned copies by value, larger read-only inputs by const reference, and mutable required inputs by nonconst reference. Use a pointer for optional access and document lifetime.

### 023. What do const int*, int* const and const int* const mean?

**Answer.** The first points to a read-only integer through that pointer. The second is a non-reassignable pointer to a mutable integer. The third has both restrictions.

### 024. What is nullptr?

**Answer.** It is the language's null pointer literal. It avoids overload ambiguity that can happen with integer zero or a legacy NULL macro.

### 025. What is pointer arithmetic allowed to do?

**Answer.** Within an array you can form a pointer to an element or one past the end. Dereferencing the one-past pointer is invalid. Prefer a container or bounded view for routine code.

### 026. What causes a dangling pointer or reference?

**Answer.** The referenced object has expired or been invalidated. Examples include returning a reference to a local object or retaining a vector element pointer across reallocation.

### 027. What is the difference between a memory leak and use-after-free?

**Answer.** A leak loses intended access to unreleased resources. Use-after-free tries to access an object after its lifetime has ended. Use scoped ownership and test with suitable diagnostics.

### 028. What is RAII and why does it matter on a Linux device?

**Answer.** Bind resource ownership to an object's lifetime so its destructor releases the resource. Apply it to files, sockets, locks and buffers so return paths and exceptions do not bypass cleanup.

### 029. How do unique_ptr, shared_ptr and weak_ptr differ?

**Answer.** unique_ptr represents one owner and moves ownership. shared_ptr shares ownership through a control block. weak_ptr observes a shared object without extending its lifetime and uses lock to obtain a temporary owner.

### 030. When should you use make_unique over a bare new?

**Answer.** Use make_unique when you need a dynamically allocated object with sole ownership. It creates a scoped owner directly. Prefer a normal value or container when dynamic indirection is unnecessary.

### 031. What is a shared_ptr reference cycle?

**Answer.** Two owned objects can keep each other alive through shared ownership. Use weak_ptr for a back-reference or give ownership a clear acyclic direction.

### 032. What do string_view and span own?

**Answer.** Neither owns its contents. string_view views characters and span views a contiguous range. Keep the backing storage alive and prevent invalidating mutations while a view is used. span is available in C++20.

### 033. What is the difference between new/delete and malloc/free?

**Answer.** new and delete handle C++ construction and destruction as appropriate. malloc and free manage raw storage without those C++ operations. Never mix the allocation and release families.

### 034. What is dynamic memory allocation and when is it useful?

**Answer.** It obtains storage at runtime, such as when the size or lifetime is determined by input. Usually let a vector or smart pointer own it.

**Example or follow-up.** In an instrument service, allocate a bounded receive buffer at startup when the maximum is known. Reusing storage in the acquisition loop avoids unpredictable allocation work.

### 035. What are common causes of a C++ memory leak?

**Answer.** Unreleased allocations, leaked resource handles, and strong ownership cycles are common causes. Use RAII and make owners explicit.

**Example or follow-up.** If a device class opens a file descriptor and then fails initialization, a scoped resource wrapper can still close it. Observe descriptor count as well as memory.

### 036. Can a smart pointer make a raw observer safe after its owner is destroyed?

**Answer.** No. The owner controls lifetime. Raw pointers and references to the object still dangle if it expires.

**Example or follow-up.** If the owner is a shared_ptr and observation may outlive it, a weak_ptr can check for a live object via lock. Keep the locked shared_ptr while accessing that object.

### 037. What is an rvalue reference?

**Answer.** T&& in an ordinary non-deduced context can bind to rvalues and is commonly used for moving resources.

**Example or follow-up.** A named variable of rvalue-reference type is itself an lvalue expression. An implementation that intentionally transfers its member can use std::move when calling the receiving operation.

### 038. What happens when an allocation fails?

**Answer.** Ordinary throwing new reports failure with std::bad_alloc. The nothrow form can return null. Standard containers may propagate allocation failures.

**Example or follow-up.** An embedded acquisition path can limit allocations and handle initialization failures deliberately. Do not assume success simply because the board has enough RAM in a benchmark.

[Practise with the C++ exercise](language-practice.cpp)

## Classes, OOP and value semantics

### 039. What is object-oriented programming in C++?

**Answer.** It organizes related data and behavior into types whose interfaces define how callers may use them.

**Example or follow-up.** On an instrument, a SampleSource abstraction lets the service use a USB-backed reader or a fixture reader while keeping each implementation's resource management private.

### 040. What are public, protected and private access specifiers?

**Answer.** public members are exposed to callers. protected supports access from the class and its derived classes subject to language rules. private limits access to the class and its friends.

**Example or follow-up.** Expose read() as part of a device interface. Keep the file descriptor and framing state private so callers cannot accidentally violate the object's invariants.

### 041. What kinds of constructors should a candidate know?

**Answer.** Know default, parameterized, copy and move constructors. A delegating constructor calls another constructor of the same class. Derived classes can explicitly inherit eligible base constructors.

**Example or follow-up.** Initialize an object with its final invariants in a member initializer list. Default a special member when ordinary member behavior is correct. Delete copying when duplicating ownership would be wrong.

### 042. What is the difference between class and struct?

**Answer.** Both can have methods, constructors and inheritance. class defaults to private members and inheritance. struct defaults to public.

### 043. What are constructors and destructors for?

**Answer.** Constructors establish invariants. Destructors release resources owned by the object when its lifetime ends. Use member initialization lists to initialize members directly.

### 044. In what order are class members initialized?

**Answer.** Base classes initialize first, then members in declaration order regardless of the order written in the initializer list. Destruction is in reverse order.

### 045. What is the difference between encapsulation and polymorphism?

**Answer.** Encapsulation protects state and invariants behind an interface. Polymorphism allows different implementations to be used through a common interface.

### 046. When would you choose composition over inheritance?

**Answer.** Use composition to assemble capabilities or delegate work. Use public inheritance for a genuine substitutable relationship, such as implementations of a sample-source interface.

### 047. What is the difference between overloading and overriding?

**Answer.** Overloading gives multiple signatures the same name. Overriding supplies a derived implementation of a base virtual function. Add override so a signature mismatch is diagnosed.

### 048. What are a virtual function and a pure virtual function?

**Answer.** A virtual function supports dynamic dispatch through a base reference or pointer. A pure virtual declaration can make the class abstract and establishes an implementation requirement for concrete derived classes.

### 049. When does a base class need a virtual destructor?

**Answer.** If callers delete derived objects through a public base pointer, give the base a public virtual destructor. Where base deletion should be forbidden, an appropriate protected non-virtual destructor can enforce that interface.

### 050. What is object slicing?

**Answer.** Copying a derived object into a base value keeps only the base subobject. Use references or owning pointers to the base interface for polymorphic use.

### 051. What is a const member function?

**Answer.** It cannot mutate ordinary non-mutable members through this, and it can be called on a const object. It does not automatically make the object thread-safe.

### 052. What is the difference between copying and moving?

**Answer.** Copying makes another object with equivalent data according to the type's contract. Moving can transfer resources. The moved-from standard library object is generally valid but its state may be unspecified.

### 053. What does std::move actually do?

**Answer.** It casts an expression to an xvalue so a move overload can be selected. The cast alone transfers nothing. The selected operation determines what changes.

### 054. What are the Rule of Zero and Rule of Five?

**Answer.** Prefer members that manage resources so you need no custom special members. If you manually manage a resource, review the destructor, copy constructor, copy assignment, move constructor and move assignment together.

### 055. Why make a single-argument constructor explicit?

**Answer.** It prevents unintended implicit conversions in contexts such as passing a value to a function. Call construction explicitly when the conversion should require a deliberate choice.

### 056. Can a constructor or destructor be virtual?

**Answer.** A constructor cannot be virtual. A destructor can be virtual and should support proper destruction when polymorphic deletion is allowed.

**Example or follow-up.** Virtual calls during construction and destruction dispatch according to the class currently being constructed or destroyed. Avoid relying on derived state in such calls.

### 057. What is operator overloading?

**Answer.** It gives an existing operator meaningful behavior for a user-defined type. It does not create new operators or change their precedence.

**Example or follow-up.** For a Voltage value type, equality can compare values in a canonical unit. Avoid overloading operators for actions unrelated to their familiar meaning.

### 058. Can functions be overloaded by return type alone?

**Answer.** No. An ordinary overload needs a distinct parameter signature or another valid distinguishing rule. Return type alone cannot choose a call.

**Example or follow-up.** Two declarations with the same name and int parameter, returning int and double, cannot be overloaded. Different parameter types can form a valid overload set.

### 059. What does the friend keyword do?

**Answer.** It grants a named function or class access to private and protected members. Friendship is explicit and is not inherited or transitive.

**Example or follow-up.** A stream insertion operator may be a friend so it can format a value. Prefer a narrow public operation when granting access would expose unnecessary internals.

### 060. How do public and private inheritance differ?

**Answer.** Public inheritance models substitutability and preserves appropriately accessible base members. Private inheritance hides the base relationship from ordinary callers.

**Example or follow-up.** Private inheritance can implement reuse, but composition often makes ownership and the public contract simpler. Use public inheritance for a documented device-source interface.

### 061. What is the diamond problem in multiple inheritance?

**Answer.** Two base paths can introduce duplicate subobjects of a common ancestor. Virtual inheritance can share one virtual base when appropriate.

**Example or follow-up.** If two hardware interfaces both derive from a device identity base, define who owns that identity. Prefer a composed identity object if a shared inheritance graph adds unnecessary coupling.

[Practise with the C++ exercise](language-practice.cpp)

## STL, algorithms and templates

### 062. When should you choose vector, array or deque?

**Answer.** vector is a resizable contiguous sequence and is a reasonable default. array has a fixed compile-time size. deque supports efficient insertion and removal at both ends without a contiguity guarantee.

### 063. What is the difference between vector size and capacity?

**Answer.** Size counts current elements. Capacity is allocated room before growth needs reallocation. reserve may increase capacity without adding elements. resize changes element count.

### 064. When do vector iterators and references become invalid?

**Answer.** Reallocation invalidates all iterators and references. Without reallocation, insertion and erasure may still invalidate them at or after the affected position. Consult the exact operation contract before retaining an iterator.

### 065. What is the difference between map and unordered_map?

**Answer.** map stores keys in comparator order with logarithmic lookup and insertion. unordered_map uses hashing with average constant-time lookup and worst-case linear behavior. Choose based on ordering, memory and workload.

### 066. What is the difference between map::operator[] and find or at?

**Answer.** operator[] can insert a missing key and default-initialize its value. find returns an iterator or end without insertion. at checks existence and throws if the key is missing.

### 067. How do set and unordered_set differ?

**Answer.** They store unique keys. set keeps comparator order, while unordered_set uses hashing. Custom equality and hashing must agree for equivalent keys.

### 068. What is an iterator?

**Answer.** It is an abstraction for traversing a range. Different categories support different operations. The past-the-end iterator marks the boundary and must not be dereferenced.

### 069. What is the erase-remove idiom?

**Answer.** std::remove_if moves the retained elements into a prefix and returns a new logical end. Erase the trailing range to shrink the container. C++20 provides std::erase_if for supported containers.

### 070. How do sort, stable_sort and lower_bound differ?

**Answer.** sort orders a range. stable_sort keeps equivalent elements in their original relative order. lower_bound finds the first position not less than a value in a range partitioned for that comparison.

### 071. What is a lambda capture and a common lifetime bug?

**Answer.** A lambda can keep values or references from an enclosing scope. A callback stored past that scope can dangle if it captures a local by reference. Choose a capture with the required lifetime.

### 072. What are templates used for?

**Answer.** Templates parameterize functions and types by types or values. The compiler instantiates the required forms. Discuss compile-time diagnostics, code size and clear constraints when useful.

### 073. Why should you distinguish std::string from a C string?

**Answer.** std::string owns a sized sequence and may contain embedded nulls. C APIs often expect null-terminated data. Check the API contract and keep a c_str pointer only as long as its storage remains valid.

### 074. When should you choose queue, stack or priority_queue?

**Answer.** queue is first-in first-out. stack is last-in first-out. priority_queue selects an ordering-based next item, typically the highest-priority value by default.

**Example or follow-up.** Use queue for an ordered series of already bounded samples. Use priority_queue if the highest-priority eligible alarm should be handled first, and document ties.

### 075. When would you use optional instead of a sentinel value?

**Answer.** Use optional when a value can legitimately be absent and every normal value might occur.

**Example or follow-up.** Zero volts can be a real measurement. Use a missing value to represent no reading, and add a separate status when invalid and unavailable have different meanings.

### 076. What are pair and tuple useful for?

**Answer.** pair holds two values, and tuple can hold a fixed heterogeneous group. Prefer a named struct for a public contract whose fields have domain meanings.

**Example or follow-up.** A private helper can return a pair of iterator bounds. A public Reading with voltage and quality fields is more readable than an anonymous pair.

### 077. What is the difference between a template and a virtual interface?

**Answer.** A template provides compile-time specialization. A virtual interface can choose an implementation at runtime through a base reference or pointer.

**Example or follow-up.** Instantiate a parser template for different integer widths. Use runtime polymorphism when deployment configuration chooses a serial reader or a recorded fixture.

### 078. How does emplace_back differ from push_back?

**Answer.** emplace_back constructs the element from supplied arguments in the container. push_back accepts an existing element by copy or move. Either may reallocate a vector.

**Example or follow-up.** If an element already exists, push_back expresses the intent directly. Choose emplace when supplying constructor arguments and be aware of implicit conversions into the selected constructor.

[Practise with the C++ exercise](language-practice.cpp)

## Errors, concurrency and debugging

### 079. What are the trade-offs between exceptions and status returns?

**Answer.** Exceptions support propagation and RAII cleanup. Status-oriented APIs make possible failure visible at the call site. Follow the service's build and runtime constraints, especially if exceptions are disabled.

### 080. What does noexcept mean?

**Answer.** It promises that an exception will not escape the function. Escaping an exception calls terminate. Apply it where the implementation can honor the promise. It can affect how containers choose move operations.

### 081. What does assert do, and can it validate a device frame in production?

**Answer.** It checks an assumption in builds where assertions are enabled. A build with NDEBUG can remove it. Use explicit runtime validation for inputs and use assert for internal invariants or tests.

### 082. What is a data race?

**Answer.** Unsynchronized conflicting accesses to the same memory, with at least one write and at least one non-atomic access. In C++ a data race is undefined behavior.

### 083. When do you use a mutex versus an atomic?

**Answer.** Use a mutex for a critical section or invariant across multiple fields. An atomic suits some single-value communication or counters. Making one field atomic does not protect adjacent state.

### 084. What is a condition variable predicate for?

**Answer.** It makes the thread check whether the required condition is true while holding the associated lock. Recheck after waking because a wake-up may occur without the condition becoming true.

### 085. Why is volatile not a thread synchronization tool?

**Answer.** It does not establish thread ordering or atomicity. Use mutexes or the appropriate atomic operations. Platform code may use volatile for some hardware accesses under the device and toolchain rules.

### 086. How do you shut down a worker cleanly?

**Answer.** Signal cancellation or set a guarded stop flag, wake blocked waiters, and define how queued work is drained or discarded. Join the thread before destroying shared resources.

### 087. Which tools help diagnose C++ failures?

**Answer.** Use warnings and tests first. On a supported host use AddressSanitizer for memory errors, UndefinedBehaviorSanitizer for selected undefined behavior, and ThreadSanitizer for races. Use a debugger and symbols for relevant crashes.

### 088. What is deadlock and how can you prevent it?

**Answer.** Deadlock can occur when threads wait for resources held by each other. Define a consistent lock order and minimize time spent holding locks.

**Example or follow-up.** Keep blocking device I/O outside the critical section. If two mutexes must be acquired together, use an appropriate standard mechanism such as scoped_lock.

### 089. Why shouldn't a destructor allow an exception to escape?

**Answer.** A destructor often runs during stack unwinding. An escaping exception can terminate the process. Use a cleanup strategy that honors its exception contract.

**Example or follow-up.** For a close operation whose failure needs reporting, expose an explicit operation that reports the result. Keep the destructor a safe fallback.

[Practise with the C++ exercise](measurement-practice.cpp)

## Embedded C++ and instrument scenarios

### 090. What changes when you cross-compile C++ for Embedded Linux?

**Answer.** Use the target SDK compiler and sysroot. Match the architecture, ABI, runtime libraries and feature selection. Check the produced ELF before deployment.

### 091. How should a native service decode signed wire values?

**Answer.** Check length and version, reconstruct fixed-width fields in the specified byte order and apply signedness and scaling deliberately. Test negative values, boundaries and malformed inputs.

### 092. Why should you avoid serializing a native struct directly?

**Answer.** Padding, alignment, endianness and ABI can vary across targets and builds. Define a versioned format and serialize each field explicitly.

### 093. How do you distinguish a measurement value from transport status?

**Answer.** Represent value, units, acquisition time, sample identity and quality separately. A stream may stay connected while samples are stale. Avoid using zero as a missing-data marker.

### 094. How do you handle an input stream with partial or multiple frames?

**Answer.** Accumulate the bytes in a bounded buffer, parse complete frames in order and retain an incomplete suffix. Reject invalid lengths against the protocol limit before allocation.

### 095. What happens when the UI is slower than the instrument?

**Answer.** Use a bounded queue and explicit policy for the visualization stream. Count drops or downsample with a strategy that preserves important peaks. Keep required raw recording independent of browser consumption.

### 096. How do you design allocation for a latency-sensitive acquisition loop?

**Answer.** Allocate reusable buffers before the hot loop when possible, keep capacity bounded, and measure worst-case latency on the target. Choose containers and ownership by observed constraints.

### 097. How do you verify an update did not break the native service?

**Answer.** Check the deployed version, loader and libraries, then smoke-test service readiness, valid sample flow and behavior after reconnect. Exercise timeout and malformed input fixtures on the relevant target.

### 098. How does React communicate with C++ on an instrument?

**Answer.** The browser talks to an authenticated local API or gateway. The C++ service owns device I/O, timing and decoding and exposes versioned readings and commands. Keep hardware access behind the service boundary.

### 099. How do extern C and a C ABI help when integrating a C library?

**Answer.** C language linkage allows a C++ program to use compatible C interfaces without C++ name mangling for those declarations.

**Example or follow-up.** Use the vendor's header guards for C++ when available. Keep the boundary to compatible types, and wrap native handles in a C++ owner on your side.

### 100. What does alignment mean for an embedded decoder?

**Answer.** A type can require an address aligned to a particular boundary. Arbitrary incoming bytes need not satisfy that requirement.

**Example or follow-up.** Read individual bytes or copy into properly aligned storage with a validated length. Address alignment and byte order separately.

[Practise with the C++ exercise](measurement-practice.cpp)
