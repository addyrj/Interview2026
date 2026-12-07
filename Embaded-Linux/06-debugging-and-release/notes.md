# Debugging, testing, deployment and recovery

## Scenario · the dashboard is reachable but readings stopped

1. Ask which instrument and operator are affected, when the last valid value arrived, and whether a release or restart preceded it.
2. In the browser, check the snapshot response, streaming connection, last sequence and latest timestamp. Confirm whether the UI is rendering cached values.
3. On the device or gateway, check service readiness, last successful read, port listeners, stream client count and rejected frame counters. Compare evidence across the path with a correlation ID or stable sample ID.
4. At the instrument boundary, check documented connectivity, service identity and expected framing or version. Compare recorded fixtures and timestamps before changing a live configuration.
5. Validate the fix by observing new readings with correct units, sequence and timestamps. Add an alert or regression test for the failed boundary.

| Symptom | Hypothesis to investigate | Evidence |
| --- | --- | --- |
| UI shell loads, API returns an error | Service down or routing mismatch | Status, logs and intended API path |
| Connection opens, no new readings | Producer idle, invalid input or no stream fan-out | Sample counters, input timestamps and subscriber metrics |
| UI slows as it runs | Buffer growth or excessive rendering | Heap profile, queue depth and render profiles |
| Only updated clients fail | Build and contract incompatibility | UI revision, API version and supported protocol matrix |
| Reads work, config writes fail | Validation, authorization or hardware acknowledgment | Rejection reason and observed applied revision |

## Release and rollback

1. Run type checking and frontend tests, native parser tests and packaging checks. Build a versioned artifact with recorded source input.
2. Verify the UI service paths and installed files in the image. Use a compatible emulator for general boot and API checks when available, then test on target hardware.
3. Set smoke criteria for boot, connection, sample freshness, valid units, operator permissions and a configuration read. Test writes in a designated environment with authorized controls.
4. Roll out progressively where available. Track firmware, UI and API versions together. If health declines, stop expanding the rollout and decide whether a compatible earlier artifact can be restored.
5. For A/B-capable devices, verify the image, boot a candidate slot, confirm health, and fall back if it fails within policy. Model configuration migrations explicitly so rollback has a coherent data contract.

## Security and observability

Use a dedicated service identity and explicitly grant access to the necessary device interfaces. Keep credentials outside source and web assets. Enforce access in the service even if the UI hides controls. Consider TLS and network segmentation according to the deployment threat model. Record readiness, last valid sample time, rejected frames, buffer pressure and version metadata without logging sensitive fields unnecessarily.

Related reading · [WebSocket at scale](../../SystemDesign/04-Distributed-Systems/96-WebSocket-at-Scale.md) · [OTA fundamentals](../../Domain-Knowlage-Iot/Iot-domain/iot-practice/01-iot-fundamentals/018-ota-update-flow-step-by-step-output.md)
