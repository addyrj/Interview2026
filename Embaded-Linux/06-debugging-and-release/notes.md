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

## Testing and validation on the target

**Q. What is testing?**

**Answer.** Testing runs software under defined conditions and compares what it does with expected results. It provides evidence about requirements and risks. Manual and automated tests can both produce evidence when setup, expected outcomes, and actual results are recorded.

| Level or purpose | Example for an embedded measurement system |
| --- | --- |
| Unit | Decode a known byte frame and validate signed values, bounds and invalid fields |
| Integration | Run the acquisition driver and service together on the relevant board and check timestamps, units and failures |
| System | Exercise the complete sensor-to-dashboard flow, including reconnect and stale status |
| Qualification | Execute the approved requirement-linked procedures for the designated baseline and record evidence under the project's qualification criteria |
| Regression | Re-run an incident's reproducer and nearby cases after a fix |

**Verification and validation.** Verification asks whether the software fulfills specified requirements. Validation asks whether the resulting system supports the intended use in its operating context. The two can use overlapping tests and other evidence.

### Q. How would you write and execute a microcontroller test case?

1. Start with a requirement and an observable expected result. Name the target board, firmware or configuration, equipment and preconditions.
2. Use a controlled stimulus. For an acquisition module, exercise valid readings, threshold edges, invalid frames, timing, disconnect, and recovery. Choose a signal fixture, HIL rig, or debugger appropriate to the hardware.
3. Observe outputs using a test harness, timestamped logs, telemetry or measurement equipment. Define tolerances in advance and record actual values and pass or fail.
4. Capture the build identifier, board revision, tools, logs, and defect ID so another engineer can repeat the case. Keep automated host tests for pure logic and use hardware tests for behaviors that depend on real peripherals or timing.

**Worked test.** TC-02 supplies a known valid frame at a fixture time, then sends invalid frames and advances the clock. The expected result is that invalid frames do not refresh the last-valid timestamp. On the target, repeat with the configured stimulus and verify stale status at the service and display boundaries. The [Cyient practice matrix](../07-mock-interview/cyient-interview.md#q-how-do-you-turn-a-product-need-into-high-level-and-low-level-software-requirements) shows how the test maps to requirements.
