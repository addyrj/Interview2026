# Measurements, timing and protocols

A reading is more than a number. The contract should specify quantity and unit, acquisition timestamp, sequence number or sample identity, device/session identity and quality information such as valid, stale or out of range. Include the calibration version where measurements must be traced. Preserve precision until display formatting.

## Concepts interviewers can turn into a scenario

| Concept | What it means for the UI |
| --- | --- |
| Accuracy and precision | Closeness to a reference and repeatability are distinct. Decimal places do not establish either. |
| Resolution and range | Display useful precision and distinguish values beyond the supported range. |
| Calibration | A reference-based procedure characterizes or adjusts the measurement relationship. Record which calibration applies. |
| Sampling rate | Affects which behavior can be observed. Use analog filtering and an adequate sampling rate for the signal bandwidth. |
| Acquisition versus display rate | The instrument can acquire faster than the screen can display. Keep required raw records independently of chart rendering. |
| Clock drift | Timestamps from multiple devices can disagree. Capture synchronization status if cross-device correlation matters. |
| Missing, zero and invalid | Treat them as different states. Label gaps and preserve units and quality in exports. |

## Pick the protocol at the right boundary

| Boundary | Candidates | Discussion |
| --- | --- | --- |
| Internal hardware | UART, SPI, I²C, USB or Ethernet | Compare distance, throughput and supported driver contracts. |
| Instrument protocol | Vendor frames, Modbus or OPC UA where relevant | Agree on framing, scaling, signedness, byte order and error semantics with the device team. |
| Local service to browser | HTTP, SSE or WebSocket | Use request/response for configuration, SSE for one-way telemetry, or WebSocket when an interactive channel is needed. |
| Fleet or broker integration | MQTT where the architecture calls for pub/sub | Specify topic access, delivery guarantees and duplicate handling. |

When decoding a serial stream, buffer incomplete frames and process complete ones. Enforce supported versions and length limits before allocating. CRC can detect accidental corruption but does not authenticate a device. Keep reads bounded and track why an input was dropped.

## Worked scenario

A sensor emits 200 samples per second but the chart only needs ten visual updates per second. Choose a bounded buffer and send visual summaries with enough detail to retain relevant peaks. A min/max envelope can be useful when averaging would hide a spike. Store raw samples separately if the product promises exact history. Display acquisition time and the last valid sample so operators can distinguish a flat trace from an offline instrument.

Review [Modbus](../../Domain-Knowlage-Iot/Iot-domain/iot-practice/02-protocols-communication/035-modbus-rtu-vs-modbus-tcp-difference.md), [OPC UA](../../Domain-Knowlage-Iot/Iot-domain/iot-practice/02-protocols-communication/036-opc-ua-what-when-why.md) and [IoT fundamentals](../../Domain-Knowlage-Iot/Iot-domain/iot-practice/01-iot-fundamentals/) for related questions.
