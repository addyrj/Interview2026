# Native integration Q&A

## Cyient interview follow-ups

**Q. What is an interface?**

**A.** A contract for interaction between components. It covers inputs, results, errors, timing and ownership as needed. A real C++ sample source and a test source can share the same interface. Use the fixture to test the caller and target hardware to verify real device behavior. [Interface example](../03-native-integration/notes.md#what-is-an-interface)

## Important scenario Q&A

**Q. A serial read returns half a frame and the next returns one and a half. What does the decoder do?**

**A.** Keep a bounded buffer, process complete frames and retain the suffix. Reject invalid lengths and test split and concatenated input.

**Q. Why should you avoid casting arbitrary wire bytes to a C struct?**

**A.** Padding, alignment and host endianness can differ from the wire format. Validate length and version, then decode fixed-width fields explicitly.

**Q. What does a pointer and length contract buy you?**

**A.** The callee can verify the accessible buffer before reading and can reject incomplete data. Document ownership and lifetime as part of the interface.

**Q. What is RAII in C++?**

**A.** A resource is tied to an object's lifetime. Its destructor releases the resource on scope exit. This makes file descriptors, locks and memory cleanup easier to reason about.

**Q. What does Rust ownership help with at a device boundary?**

**A.** It makes buffer ownership and borrowing explicit. Keep hardware or foreign-function access behind narrowly scoped unsafe boundaries and validate inputs before interpreting data.

**Q. How should a reader and API share live measurements?**

**A.** Use a bounded queue or independently protected snapshot, with explicit ownership, synchronization and shutdown. Retain exact records through a separate path if required.

**Q. What should a decoder test include?**

**A.** Valid positive and negative values, truncated input, unsupported versions, invalid quality flags and boundary values. The product parser also needs stream-splitting and replay fixtures.
