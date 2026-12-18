# Debugging and release Q&A

## Cyient interview follow-ups

**Q. What is testing?**

**A.** Run software under defined conditions and compare actual with expected behavior. Unit tests check isolated logic, integration tests check boundaries, system tests exercise complete flows, and qualification tests provide evidence against approved criteria and requirements for a specified baseline. [Testing and validation](../06-debugging-and-release/notes.md#testing-and-validation-on-the-target)

**Q. How would you write a microcontroller test case?**

**A.** Trace it to a requirement. Record target board, build, preconditions, stimulus, expected output and tolerance, and actual evidence. Include relevant edge conditions and repeat against real hardware for timing or peripheral behavior. [Worked test](../06-debugging-and-release/notes.md#testing-and-validation-on-the-target)

**Q. What is the difference between verification and validation?**

**A.** Verification checks the software against specified requirements. Validation checks whether the complete system meets its intended use. For a measurement display, a timeout test verifies the stale threshold and an operator trial helps validate whether the warning is understood.

## Important scenario Q&A

**Q. A listener is up but measurements stop after deployment. What discriminates the causes?**

**A.** Check whether the acquisition timestamp still advances. If it stops upstream, inspect device and decoder logs. Otherwise trace fan-out and browser ingestion.

**Q. The UI loads but measurements stopped. Where do you look?**

**A.** Check browser stream and freshness, then API readiness, last acquired sample and decoder errors. Follow the last known successful sample through the layers before restarting a service.

**Q. The chart grows slower over time. How do you isolate the cause?**

**A.** Check retained samples, render counts and open subscriptions. Measure memory and frame times. Bound buffers and verify cleanup on navigation and reconnect.

**Q. Only new UI builds fail. What is your first hypothesis?**

**A.** Check API base path and UI, service and protocol version compatibility. Compare a known-good client and inspect the failing response before changing the device.

**Q. How do you ship UI and service changes together?**

**A.** Pin build inputs, package immutable artifacts, verify the deployed image manifest and smoke-test a real sample. Record both UI and service revisions for diagnosis.

**Q. What makes rollback reliable?**

**A.** An approved prior image, a supported recovery mechanism and compatible persistent state. Test a failed boot or unhealthy update and verify the old version can serve valid readings.

**Q. What operational signals would you alert on?**

**A.** Sample age, acquisition errors, discarded frames, queue pressure, reconnects, API error rates and release version. Separate failures at the device and UI boundaries.
