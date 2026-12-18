# Mock interview for JR-074207

For the reported questions and process responsibilities, use the [Cyient interview prep](cyient-interview.md).

## 45-minute system design round

**Prompt.** Design the browser interface and supporting software for a networked instrument. An operator needs live readings, alarms and an authorized configuration screen. The product has limited device resources and may be disconnected from the internet.

| Time | What to cover |
| --- | --- |
| 5 minutes | Clarify sampling and visual cadence, expected users, offline operation, alarm requirements, supported device and security boundaries |
| 10 minutes | Draw the sensor-to-browser path. Define a snapshot, telemetry session and configuration contract |
| 10 minutes | Explain React state, chart updates, accessibility, authentication and handling stale or unusable readings |
| 10 minutes | Discuss Yocto packaging, service startup, compatibility and a rollback |
| 10 minutes | Diagnose one stopped-stream scenario and define test evidence for recovery |

## Coding prompts

1. **React and TypeScript** · Consume a fixture stream of readings. Validate values, reject older sequences and keep only the most recent fixed number of display points. Verify that changing device closes the old stream.
2. **Native basics** · Decode the offline fixture with explicit signedness and byte order. Handle short or malformed input without accessing invalid memory. [Fixture and instructions](../03-native-integration/notes.md#offline-c-exercise)
3. **Failure handling** · An update command times out. Return a pending or unknown state until the service can correlate the request with a device acknowledgment. Design retries so the same logical change does not repeat an unintended effect.

## Questions about your experience

- Which React feature did you personally design and own? Explain a trade-off, an observable failure and the evidence that your fix worked.
- How did you collaborate with a team that owned another interface? Explain how you agreed on schema, timing, compatibility and diagnostic ownership.
- Which Linux, Yocto or native tasks have you actually done? Give a concrete example and distinguish your hands-on work from the system design you have prepared.

## Questions for the interviewer

- Which part of the acquisition and web stack would this role own?
- Which native language, target boards, instrument interfaces and Yocto release does the team use?
- How do they test the web UI on the actual instrument, and what is their recovery process after an update?
