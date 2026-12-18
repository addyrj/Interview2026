# 100 C++ interview questions · quick revision

## Important scenario Q&A

**Q. A C++ queue holds views into a reused receive buffer. Why do old values change?**

**A.** Each view aliases bytes overwritten by the next read. Decode into an owning value or transfer bounded buffer ownership. Test two consecutive frames.

**Q. How would you stop a worker from using a native handle after the service begins shutdown?**

**A.** Signal the worker, unblock or time-limit its read, and join before destroying the owning handle. Reproduce shutdown while a read is pending.

## Language and build basics

**Q001. What are the main features of C++?**

**A.** C++ combines procedural code, classes, generic programming with templates, deterministic resource cleanup, and a standard library of containers and algorithms.

**Q002. What is the difference between C and C++ for this role?**

**A.** Both can work close to hardware. C++ adds types and abstractions such as constructors, RAII, templates, overloaded functions and the standard library. Choose based on the existing service, toolchain and resource constraints.

**Q003. What is a namespace?**

**A.** A namespace groups names and prevents collisions. Use qualified names such as std::vector and keep broad using directives out of public headers.

**Q004. What are the main stages from source code to an executable?**

**A.** Preprocessing handles directives and includes. Compilation and assembly produce object files. Linking resolves symbols and combines objects and libraries. Runtime loading may resolve shared libraries.

**Q005. What belongs in a header versus a source file?**

**A.** Put public declarations in headers and ordinary function definitions in source files. Template definitions and definitions intended to be inline are commonly visible in headers. Use include guards or the supported pragma once convention.

**Q006. What is a declaration compared with a definition?**

**A.** A declaration introduces a name and type or signature. A definition supplies the entity, body or storage as applicable. A missing linkable definition can produce an undefined reference.

**Q007. What is the One Definition Rule?**

**A.** C++ defines how many definitions an entity may have and when equivalent definitions can appear across translation units. Put ordinary external function definitions in one source file. Header-defined templates and inline entities have specific exceptions and requirements.

**Q008. How do initialization and assignment differ?**

**A.** Initialization creates an initial value during construction. Assignment changes a value or state of an existing object. Brace initialization can reject narrowing conversions.

**Q009. What does auto do?**

**A.** It deduces a type from an initializer. Plain auto usually drops top-level const and references. Use auto& to preserve a reference, or const auto& for read-only access by reference.

**Q010. What is the difference between local, static and dynamic storage duration?**

**A.** An automatic object's lifetime follows its scope. Static storage lasts for the program. Dynamic storage is obtained and released through allocation or its owner. These are storage-duration rules and do not require a particular physical memory layout.

**Q011. When should you use an enum class?**

**A.** Use a scoped enumeration for a fixed set of named states. Enumerators stay in the enum's scope and do not implicitly convert to an integer. Validate raw protocol values before mapping them.

**Q012. What do const, constexpr and static mean?**

**A.** const restricts mutation through the declared interface. constexpr permits compile-time evaluation when the expression and context qualify. static has context-dependent effects, such as static storage for a block-local variable or a member shared across instances.

**Q013. What is undefined behavior?**

**A.** It is a condition for which the standard imposes no requirements, such as an out-of-bounds access or a data race. A successful test run does not establish that the code is safe.

**Q014. What is the difference between a compiler error, linker error and runtime error?**

**A.** A compiler error rejects a translation unit. A linker error can result from missing or conflicting symbol definitions. A runtime error appears during execution, such as a device I/O failure or a missing shared library.

**Q015. What does inline mean for a C++ function?**

**A.** It permits qualifying equivalent definitions in multiple translation units under the language rules. It does not guarantee inlining for performance.

**Q016. What is the difference between a macro and a constexpr value or function?**

**A.** Macros substitute tokens before compilation. constexpr declarations participate in types, scoping and normal evaluation rules.

**Q017. How do static_cast, dynamic_cast, const_cast and reinterpret_cast differ?**

**A.** static_cast performs certain checked-at-compile-time conversions. dynamic_cast checks supported polymorphic casts at runtime. const_cast changes cv qualification. reinterpret_cast performs low-level reinterpretation with strict validity rules.

**Q018. What is a translation unit?**

**A.** It is a source file after preprocessing, including the content brought in from its headers.

**Q019. Why declare a function in a header before calling it from another file?**

**A.** The declaration gives the compiler the type and signature. The linker then connects the call to a matching definition.

**Q020. What do literals such as 10U and 10.0F tell you?**

**A.** They specify types. 10U has an unsigned integer type suitable for its value and 10.0F is float.

## Pointers, references and ownership

**Q021. What is a pointer versus a reference?**

**A.** A pointer is a value that can be null, can be reassigned, and must be dereferenced only when valid. A reference aliases an object and cannot be reseated. Both can dangle when the object dies.

**Q022. When should you pass by value, const reference or nonconst reference?**

**A.** Pass small values or deliberately owned copies by value, larger read-only inputs by const reference, and mutable required inputs by nonconst reference. Use a pointer for optional access and document lifetime.

**Q023. What do const int*, int* const and const int* const mean?**

**A.** The first points to a read-only integer through that pointer. The second is a non-reassignable pointer to a mutable integer. The third has both restrictions.

**Q024. What is nullptr?**

**A.** It is the language's null pointer literal. It avoids overload ambiguity that can happen with integer zero or a legacy NULL macro.

**Q025. What is pointer arithmetic allowed to do?**

**A.** Within an array you can form a pointer to an element or one past the end. Dereferencing the one-past pointer is invalid. Prefer a container or bounded view for routine code.

**Q026. What causes a dangling pointer or reference?**

**A.** The referenced object has expired or been invalidated. Examples include returning a reference to a local object or retaining a vector element pointer across reallocation.

**Q027. What is the difference between a memory leak and use-after-free?**

**A.** A leak loses intended access to unreleased resources. Use-after-free tries to access an object after its lifetime has ended. Use scoped ownership and test with suitable diagnostics.

**Q028. What is RAII and why does it matter on a Linux device?**

**A.** Bind resource ownership to an object's lifetime so its destructor releases the resource. Apply it to files, sockets, locks and buffers so return paths and exceptions do not bypass cleanup.

**Q029. How do unique_ptr, shared_ptr and weak_ptr differ?**

**A.** unique_ptr represents one owner and moves ownership. shared_ptr shares ownership through a control block. weak_ptr observes a shared object without extending its lifetime and uses lock to obtain a temporary owner.

**Q030. When should you use make_unique over a bare new?**

**A.** Use make_unique when you need a dynamically allocated object with sole ownership. It creates a scoped owner directly. Prefer a normal value or container when dynamic indirection is unnecessary.

**Q031. What is a shared_ptr reference cycle?**

**A.** Two owned objects can keep each other alive through shared ownership. Use weak_ptr for a back-reference or give ownership a clear acyclic direction.

**Q032. What do string_view and span own?**

**A.** Neither owns its contents. string_view views characters and span views a contiguous range. Keep the backing storage alive and prevent invalidating mutations while a view is used. span is available in C++20.

**Q033. What is the difference between new/delete and malloc/free?**

**A.** new and delete handle C++ construction and destruction as appropriate. malloc and free manage raw storage without those C++ operations. Never mix the allocation and release families.

**Q034. What is dynamic memory allocation and when is it useful?**

**A.** It obtains storage at runtime, such as when the size or lifetime is determined by input. Usually let a vector or smart pointer own it.

**Q035. What are common causes of a C++ memory leak?**

**A.** Unreleased allocations, leaked resource handles, and strong ownership cycles are common causes. Use RAII and make owners explicit.

**Q036. Can a smart pointer make a raw observer safe after its owner is destroyed?**

**A.** No. The owner controls lifetime. Raw pointers and references to the object still dangle if it expires.

**Q037. What is an rvalue reference?**

**A.** T&& in an ordinary non-deduced context can bind to rvalues and is commonly used for moving resources.

**Q038. What happens when an allocation fails?**

**A.** Ordinary throwing new reports failure with std::bad_alloc. The nothrow form can return null. Standard containers may propagate allocation failures.

## Classes, OOP and value semantics

**Q039. What is object-oriented programming in C++?**

**A.** It organizes related data and behavior into types whose interfaces define how callers may use them.

**Q040. What are public, protected and private access specifiers?**

**A.** public members are exposed to callers. protected supports access from the class and its derived classes subject to language rules. private limits access to the class and its friends.

**Q041. What kinds of constructors should a candidate know?**

**A.** Know default, parameterized, copy and move constructors. A delegating constructor calls another constructor of the same class. Derived classes can explicitly inherit eligible base constructors.

**Q042. What is the difference between class and struct?**

**A.** Both can have methods, constructors and inheritance. class defaults to private members and inheritance. struct defaults to public.

**Q043. What are constructors and destructors for?**

**A.** Constructors establish invariants. Destructors release resources owned by the object when its lifetime ends. Use member initialization lists to initialize members directly.

**Q044. In what order are class members initialized?**

**A.** Base classes initialize first, then members in declaration order regardless of the order written in the initializer list. Destruction is in reverse order.

**Q045. What is the difference between encapsulation and polymorphism?**

**A.** Encapsulation protects state and invariants behind an interface. Polymorphism allows different implementations to be used through a common interface.

**Q046. When would you choose composition over inheritance?**

**A.** Use composition to assemble capabilities or delegate work. Use public inheritance for a genuine substitutable relationship, such as implementations of a sample-source interface.

**Q047. What is the difference between overloading and overriding?**

**A.** Overloading gives multiple signatures the same name. Overriding supplies a derived implementation of a base virtual function. Add override so a signature mismatch is diagnosed.

**Q048. What are a virtual function and a pure virtual function?**

**A.** A virtual function supports dynamic dispatch through a base reference or pointer. A pure virtual declaration can make the class abstract and establishes an implementation requirement for concrete derived classes.

**Q049. When does a base class need a virtual destructor?**

**A.** If callers delete derived objects through a public base pointer, give the base a public virtual destructor. Where base deletion should be forbidden, an appropriate protected non-virtual destructor can enforce that interface.

**Q050. What is object slicing?**

**A.** Copying a derived object into a base value keeps only the base subobject. Use references or owning pointers to the base interface for polymorphic use.

**Q051. What is a const member function?**

**A.** It cannot mutate ordinary non-mutable members through this, and it can be called on a const object. It does not automatically make the object thread-safe.

**Q052. What is the difference between copying and moving?**

**A.** Copying makes another object with equivalent data according to the type's contract. Moving can transfer resources. The moved-from standard library object is generally valid but its state may be unspecified.

**Q053. What does std::move actually do?**

**A.** It casts an expression to an xvalue so a move overload can be selected. The cast alone transfers nothing. The selected operation determines what changes.

**Q054. What are the Rule of Zero and Rule of Five?**

**A.** Prefer members that manage resources so you need no custom special members. If you manually manage a resource, review the destructor, copy constructor, copy assignment, move constructor and move assignment together.

**Q055. Why make a single-argument constructor explicit?**

**A.** It prevents unintended implicit conversions in contexts such as passing a value to a function. Call construction explicitly when the conversion should require a deliberate choice.

**Q056. Can a constructor or destructor be virtual?**

**A.** A constructor cannot be virtual. A destructor can be virtual and should support proper destruction when polymorphic deletion is allowed.

**Q057. What is operator overloading?**

**A.** It gives an existing operator meaningful behavior for a user-defined type. It does not create new operators or change their precedence.

**Q058. Can functions be overloaded by return type alone?**

**A.** No. An ordinary overload needs a distinct parameter signature or another valid distinguishing rule. Return type alone cannot choose a call.

**Q059. What does the friend keyword do?**

**A.** It grants a named function or class access to private and protected members. Friendship is explicit and is not inherited or transitive.

**Q060. How do public and private inheritance differ?**

**A.** Public inheritance models substitutability and preserves appropriately accessible base members. Private inheritance hides the base relationship from ordinary callers.

**Q061. What is the diamond problem in multiple inheritance?**

**A.** Two base paths can introduce duplicate subobjects of a common ancestor. Virtual inheritance can share one virtual base when appropriate.

## STL, algorithms and templates

**Q062. When should you choose vector, array or deque?**

**A.** vector is a resizable contiguous sequence and is a reasonable default. array has a fixed compile-time size. deque supports efficient insertion and removal at both ends without a contiguity guarantee.

**Q063. What is the difference between vector size and capacity?**

**A.** Size counts current elements. Capacity is allocated room before growth needs reallocation. reserve may increase capacity without adding elements. resize changes element count.

**Q064. When do vector iterators and references become invalid?**

**A.** Reallocation invalidates all iterators and references. Without reallocation, insertion and erasure may still invalidate them at or after the affected position. Consult the exact operation contract before retaining an iterator.

**Q065. What is the difference between map and unordered_map?**

**A.** map stores keys in comparator order with logarithmic lookup and insertion. unordered_map uses hashing with average constant-time lookup and worst-case linear behavior. Choose based on ordering, memory and workload.

**Q066. What is the difference between map::operator[] and find or at?**

**A.** operator[] can insert a missing key and default-initialize its value. find returns an iterator or end without insertion. at checks existence and throws if the key is missing.

**Q067. How do set and unordered_set differ?**

**A.** They store unique keys. set keeps comparator order, while unordered_set uses hashing. Custom equality and hashing must agree for equivalent keys.

**Q068. What is an iterator?**

**A.** It is an abstraction for traversing a range. Different categories support different operations. The past-the-end iterator marks the boundary and must not be dereferenced.

**Q069. What is the erase-remove idiom?**

**A.** std::remove_if moves the retained elements into a prefix and returns a new logical end. Erase the trailing range to shrink the container. C++20 provides std::erase_if for supported containers.

**Q070. How do sort, stable_sort and lower_bound differ?**

**A.** sort orders a range. stable_sort keeps equivalent elements in their original relative order. lower_bound finds the first position not less than a value in a range partitioned for that comparison.

**Q071. What is a lambda capture and a common lifetime bug?**

**A.** A lambda can keep values or references from an enclosing scope. A callback stored past that scope can dangle if it captures a local by reference. Choose a capture with the required lifetime.

**Q072. What are templates used for?**

**A.** Templates parameterize functions and types by types or values. The compiler instantiates the required forms. Discuss compile-time diagnostics, code size and clear constraints when useful.

**Q073. Why should you distinguish std::string from a C string?**

**A.** std::string owns a sized sequence and may contain embedded nulls. C APIs often expect null-terminated data. Check the API contract and keep a c_str pointer only as long as its storage remains valid.

**Q074. When should you choose queue, stack or priority_queue?**

**A.** queue is first-in first-out. stack is last-in first-out. priority_queue selects an ordering-based next item, typically the highest-priority value by default.

**Q075. When would you use optional instead of a sentinel value?**

**A.** Use optional when a value can legitimately be absent and every normal value might occur.

**Q076. What are pair and tuple useful for?**

**A.** pair holds two values, and tuple can hold a fixed heterogeneous group. Prefer a named struct for a public contract whose fields have domain meanings.

**Q077. What is the difference between a template and a virtual interface?**

**A.** A template provides compile-time specialization. A virtual interface can choose an implementation at runtime through a base reference or pointer.

**Q078. How does emplace_back differ from push_back?**

**A.** emplace_back constructs the element from supplied arguments in the container. push_back accepts an existing element by copy or move. Either may reallocate a vector.

## Errors, concurrency and debugging

**Q079. What are the trade-offs between exceptions and status returns?**

**A.** Exceptions support propagation and RAII cleanup. Status-oriented APIs make possible failure visible at the call site. Follow the service's build and runtime constraints, especially if exceptions are disabled.

**Q080. What does noexcept mean?**

**A.** It promises that an exception will not escape the function. Escaping an exception calls terminate. Apply it where the implementation can honor the promise. It can affect how containers choose move operations.

**Q081. What does assert do, and can it validate a device frame in production?**

**A.** It checks an assumption in builds where assertions are enabled. A build with NDEBUG can remove it. Use explicit runtime validation for inputs and use assert for internal invariants or tests.

**Q082. What is a data race?**

**A.** Unsynchronized conflicting accesses to the same memory, with at least one write and at least one non-atomic access. In C++ a data race is undefined behavior.

**Q083. When do you use a mutex versus an atomic?**

**A.** Use a mutex for a critical section or invariant across multiple fields. An atomic suits some single-value communication or counters. Making one field atomic does not protect adjacent state.

**Q084. What is a condition variable predicate for?**

**A.** It makes the thread check whether the required condition is true while holding the associated lock. Recheck after waking because a wake-up may occur without the condition becoming true.

**Q085. Why is volatile not a thread synchronization tool?**

**A.** It does not establish thread ordering or atomicity. Use mutexes or the appropriate atomic operations. Platform code may use volatile for some hardware accesses under the device and toolchain rules.

**Q086. How do you shut down a worker cleanly?**

**A.** Signal cancellation or set a guarded stop flag, wake blocked waiters, and define how queued work is drained or discarded. Join the thread before destroying shared resources.

**Q087. Which tools help diagnose C++ failures?**

**A.** Use warnings and tests first. On a supported host use AddressSanitizer for memory errors, UndefinedBehaviorSanitizer for selected undefined behavior, and ThreadSanitizer for races. Use a debugger and symbols for relevant crashes.

**Q088. What is deadlock and how can you prevent it?**

**A.** Deadlock can occur when threads wait for resources held by each other. Define a consistent lock order and minimize time spent holding locks.

**Q089. Why shouldn't a destructor allow an exception to escape?**

**A.** A destructor often runs during stack unwinding. An escaping exception can terminate the process. Use a cleanup strategy that honors its exception contract.

## Embedded C++ and instrument scenarios

**Q090. What changes when you cross-compile C++ for Embedded Linux?**

**A.** Use the target SDK compiler and sysroot. Match the architecture, ABI, runtime libraries and feature selection. Check the produced ELF before deployment.

**Q091. How should a native service decode signed wire values?**

**A.** Check length and version, reconstruct fixed-width fields in the specified byte order and apply signedness and scaling deliberately. Test negative values, boundaries and malformed inputs.

**Q092. Why should you avoid serializing a native struct directly?**

**A.** Padding, alignment, endianness and ABI can vary across targets and builds. Define a versioned format and serialize each field explicitly.

**Q093. How do you distinguish a measurement value from transport status?**

**A.** Represent value, units, acquisition time, sample identity and quality separately. A stream may stay connected while samples are stale. Avoid using zero as a missing-data marker.

**Q094. How do you handle an input stream with partial or multiple frames?**

**A.** Accumulate the bytes in a bounded buffer, parse complete frames in order and retain an incomplete suffix. Reject invalid lengths against the protocol limit before allocation.

**Q095. What happens when the UI is slower than the instrument?**

**A.** Use a bounded queue and explicit policy for the visualization stream. Count drops or downsample with a strategy that preserves important peaks. Keep required raw recording independent of browser consumption.

**Q096. How do you design allocation for a latency-sensitive acquisition loop?**

**A.** Allocate reusable buffers before the hot loop when possible, keep capacity bounded, and measure worst-case latency on the target. Choose containers and ownership by observed constraints.

**Q097. How do you verify an update did not break the native service?**

**A.** Check the deployed version, loader and libraries, then smoke-test service readiness, valid sample flow and behavior after reconnect. Exercise timeout and malformed input fixtures on the relevant target.

**Q098. How does React communicate with C++ on an instrument?**

**A.** The browser talks to an authenticated local API or gateway. The C++ service owns device I/O, timing and decoding and exposes versioned readings and commands. Keep hardware access behind the service boundary.

**Q099. How do extern C and a C ABI help when integrating a C library?**

**A.** C language linkage allows a C++ program to use compatible C interfaces without C++ name mangling for those declarations.

**Q100. What does alignment mean for an embedded decoder?**

**A.** A type can require an address aligned to a particular boundary. Arbitrary incoming bytes need not satisfy that requirement.
