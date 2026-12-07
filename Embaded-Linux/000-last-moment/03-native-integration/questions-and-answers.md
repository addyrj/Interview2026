# Native integration Q&A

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
