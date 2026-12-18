# React instrument dashboard Q&A

## Important scenario Q&A

**Q. A brief peak vanishes from a live chart receiving 200 samples per second. What should change?**

**A.** Separate acquisition and display rates. Retain extrema for chart summaries and keep exact records where required. Verify with a recorded spike.

**Q. How should a live chart show a disconnected sensor that still has saved readings?**

**A.** Show the last value with units and age, mark its connection and freshness separately, and prevent new commands if the state cannot be confirmed.

**Q. What is the architecture for a browser UI on a measuring instrument?**

**A.** An acquisition service validates device readings and exposes a local API. The UI loads an initial snapshot, subscribes to updates and sends authorized configuration requests through the service.

**Q. How do you choose polling, SSE or WebSocket?**

**A.** Use polling for simple infrequent refreshes, SSE for a one-way stream, and WebSocket when there is an interactive bidirectional need. Check reconnect behavior, identity, proxies and resource costs.

**Q. A sensor reports 200 readings per second. Should React render at that rate?**

**A.** Use a bounded buffer and update the chart at a measured visual cadence. Preserve peaks or raw data separately when required. Measure frame time, memory and latency on the target browser.

**Q. How do you recover from a dropped stream?**

**A.** Reconnect with bounded backoff. Use a session ID and sequence for continuity. Replay when supported and request a new snapshot after gaps or device restarts. Mark old data as stale.

**Q. How do you enforce the API contract in TypeScript?**

**A.** Describe expected data with types and validate incoming payloads at runtime. Keep distinct states for connecting, live, stale and disconnected.

**Q. How do you keep a device command safe after a timeout?**

**A.** Correlate it by request ID, reconcile the device's acknowledgment and distinguish accepted, applied and unknown outcomes. Use idempotent retry semantics only where supported.

**Q. What would you test on the dashboard?**

**A.** Test malformed payloads, reordered updates, reconnect, slow clients, navigation between devices, inaccessible controls and denied configuration requests.
