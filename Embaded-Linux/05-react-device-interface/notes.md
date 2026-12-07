# Designing a React interface for a measuring instrument

## Walkthrough

Assume an authorized operator opens a browser on the instrument's local network. The product needs live readings, an alarm summary and a small set of configurable parameters. Confirm required data fidelity, device count, client count, offline behavior, latency and operator roles with the interviewer.

```text
Sensor or instrument
  -> native acquisition service: timing, decoding, quality
  -> bounded live buffer and separate historical recording as needed
  -> local API or gateway: authorization, validation, versioning
  -> React UI: status, trends, alarms and configuration
```

| Interface | Example contract |
| --- | --- |
| Device status | GET /api/devices/:id/status returns readiness, sample freshness and service version |
| Initial view | GET /api/devices/:id/snapshot returns current values and snapshot sequence |
| Live updates | GET /api/devices/:id/events streams readings and session-scoped sequence IDs |
| Config change | PATCH /api/devices/:id/config accepts approved fields and an expected revision, then returns the applied or pending state |

The API is illustrative. Use SSE for this one-way update path if it meets authentication and proxy needs. A WebSocket can carry bidirectional traffic when needed, but browser WebSocket APIs provide no automatic backpressure. Use bounded buffers and an application-level overload policy. [SSE guide](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) · [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)

## Implement and test the UI

- **Validate the payload at runtime.** TypeScript types describe your expected data. Reject malformed readings before committing them to the view. Use a discriminated union for connecting, live, degraded and disconnected states.
- **Separate chart data from UI interactions.** Hold a bounded ring buffer outside high-frequency component state and publish chart updates at a measured visual cadence. Keep alarms and controls responsive. Measure render cost and memory on the intended browser or device.
- **Own the stream lifecycle.** Subscribe per device, clean up on device change or unmount, and resume from a sequence if supported. Fetch a fresh snapshot when a gap or restart invalidates the local view. Distinguish disconnected from connected-but-stale.
- **Keep operator actions explicit.** Validate ranges, units, role and expected configuration version in the service. Display whether a command was accepted, applied or failed, according to device acknowledgment. Handle retries safely where operators can resubmit.
- **Test representative failures.** Test old messages after reconnect, sequence gaps, invalid data, stale status, oversized batches, rejected configuration changes and complete loss of the device API. Use deterministic fixtures for the stream and accessibility checks for alarms and controls.

Read [React Hooks Q&A](../../react-next-js/000-last-moment/02-hooks/questions-and-answers.md), [TypeScript narrowing](../../Typescript/000-last-moment/typescript-notes/02-functions-narrowing/questions-and-answers.md), and [the live dashboard exercise](../../SystemDesign/09-FullStack-Design-Problems/P10-Real-Time-Admin-Analytics-Dashboard.md) for adjacent practice.
