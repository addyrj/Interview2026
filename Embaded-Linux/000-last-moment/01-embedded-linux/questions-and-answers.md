# Embedded Linux Q&A

**Q. What happens between power-on and the web UI becoming available?**

**A.** The boot ROM and bootloader select and load the system. The kernel initializes drivers and mounts the root filesystem. Init starts services. The UI can be served before acquisition is healthy, so check both paths.

**Q. What does a device tree describe?**

**A.** It describes hardware properties for the kernel where the board uses it. Drivers use that description to bind and expose operating-system interfaces. User-space code normally consumes those interfaces.

**Q. What is the difference between a process and a thread?**

**A.** A process owns a virtual address space and resources. Threads share process memory and require coordination when they mutate the same state.

**Q. What is a file descriptor?**

**A.** It is a process-local handle to an open file, socket or device interface. Close it when finished and handle short I/O, timeouts and failure.

**Q. How do you check whether the device service is actually healthy?**

**A.** Check systemctl status and journalctl if the target uses systemd. Then verify readiness, device access and the time of the last valid measurement. An active process may still be unable to acquire data.

**Q. Where should a device store data when its root filesystem is read-only?**

**A.** Use an intended writable persistent partition for durable configuration or records, and temporary storage for disposable data. Bound writes and rehearse restart and power-loss behavior.
