# Debugging and release Q&A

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
