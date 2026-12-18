# Iot Fundamentals Q&A

## Important scenario Q&A

**Q. A temperature graph goes flat. How do you distinguish steady temperature from stale data?**

**A.** Check acquisition timestamp, sequence and quality separately from value. Replay known steady data and a simulated disconnect.

## [Q001. What is IoT architecture — 3-layer vs 5-layer](../../../Iot-domain/iot-practice/01-iot-fundamentals/001-what-is-iot-architecture-3-layer-vs-5-layer.md)

**Q.**

What changes when you use a five-layer view for a temperature-monitoring system?

**A.** The three-layer view separates sensing, networking and application. A common five-layer model adds processing and business views, making storage, analysis and business decisions explicit. The models describe responsibilities and can share a physical deployment.

## [Q002. Edge vs Fog vs Cloud computing difference](../../../Iot-domain/iot-practice/01-iot-fundamentals/002-edge-vs-fog-vs-cloud-computing-difference.md)

**Q.**

Where should a safety alarm, site-wide aggregation and long-term fleet reporting run?

**A.** Evaluate the alarm at the edge for local responsiveness, aggregate across devices in a nearby gateway or fog tier, and use cloud services for fleet history and cross-site analysis.

## [Q003. Sensor vs Actuator vs Transducer](../../../Iot-domain/iot-practice/01-iot-fundamentals/003-sensor-vs-actuator-vs-transducer.md)

**Q.**

Classify a thermistor and a relay-controlled valve.

**A.** A thermistor senses temperature by changing resistance. The valve acts on the process. Transducer is a broader term for a device that converts between physical forms or signals.

## [Q004. Sampling rate — Nyquist theorem in IoT](../../../Iot-domain/iot-practice/01-iot-fundamentals/004-sampling-rate-nyquist-theorem-in-iot.md)

**Q.**

What sampling rate is needed for a band-limited signal whose highest frequency is 20 Hz?

**A.** Sample above 40 samples per second in the practical design. Use an analog anti-alias filter and additional headroom for its transition band.

## [Q005. Payload size tradeoffs — MQTT vs HTTP](../../../Iot-domain/iot-practice/01-iot-fundamentals/005-payload-size-tradeoffs-mqtt-vs-http.md)

**Q.**

Is MQTT always smaller than HTTP for a tiny payload?

**A.** MQTT can avoid repeated request headers and reuse a connection. Compare actual wire bytes including transport setup, headers, acknowledgments and batching under the same usage pattern.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [Q006. QoS levels — output for given scenario](../../../Iot-domain/iot-practice/01-iot-fundamentals/006-qos-levels-output-for-given-scenario.md)

**Q.**

If a QoS 1 publisher retransmits after a lost acknowledgment, can the application see the same event twice?

**A.** Yes. QoS 1 permits duplicates. Attach an application event ID and deduplicate where the event has an effect. Subscriber delivery also depends on its granted QoS.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [Q007. Retained message — what does subscriber receive?](../../../Iot-domain/iot-practice/01-iot-fundamentals/007-retained-message-what-does-subscriber-receive.md)

**Q.**

A late subscriber joins a topic after an online status was published with retain enabled. What happens?

**A.** With a matching subscription honoring retained delivery, the broker can send the stored latest status. Retention is per topic and differs from a history of all prior messages.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [Q008. Last Will and Testament — when does it trigger?](../../../Iot-domain/iot-practice/01-iot-fundamentals/008-last-will-and-testament-when-does-it-trigger.md)

**Q.**

When does a broker publish an MQTT Will?

**A.** A broker can publish the registered Will after unexpected connection loss, subject to protocol and session settings. A normal DISCONNECT generally suppresses it unless the client explicitly requests Will publication.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [Q009. MQTT topic wildcard — + vs # output](../../../Iot-domain/iot-practice/01-iot-fundamentals/009-mqtt-topic-wildcard-vs-output.md)

**Q.**

Does devices/+/temp match devices/site/a/temp?

**A.** No. Plus consumes exactly one topic level. A terminal hash matches multiple remaining levels, subject to the protocol's rules for special topics.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [Q010. Pub/Sub vs Request/Response in IoT](../../../Iot-domain/iot-practice/01-iot-fundamentals/010-pub-sub-vs-request-response-in-iot.md)

**Q.**

Which communication style suits continuous telemetry and which suits a one-time status lookup?

**A.** Pub/sub fits telemetry with multiple independent consumers. Request/response fits a caller that needs one correlated answer by a deadline.

## [Q011. Connection-oriented vs connectionless protocols](../../../Iot-domain/iot-practice/01-iot-fundamentals/011-connection-oriented-vs-connectionless-protocols.md)

**Q.**

What do you lose when replacing a reliable ordered stream with datagrams?

**A.** Datagrams preserve message boundaries but by themselves do not provide reliable ordered delivery. The application or a datagram-based protocol must supply any required retries and ordering.

## [Q012. Bandwidth vs latency vs throughput in IoT](../../../Iot-domain/iot-practice/01-iot-fundamentals/012-bandwidth-vs-latency-vs-throughput-in-iot.md)

**Q.**

How can an uplink have high bandwidth and still feel slow?

**A.** Bandwidth is capacity. Throughput is actual transfer rate. Latency is delay. Queueing, propagation, handshakes and retransmission can produce long delay even when a link has ample capacity.

## [Q013. Power consumption — sleep modes output](../../../Iot-domain/iot-practice/01-iot-fundamentals/013-power-consumption-sleep-modes-output.md)

**Q.**

A device sleeps 59 seconds at 0.02 mA and is active one second at 30 mA. What is its ideal average current?

**A.** The time-weighted average is (59 × 0.02 + 30) ÷ 60, about 0.520 mA. Real battery estimates also need radio startup, retries, regulator efficiency and sleep leakage.

## [Q014. ADC resolution — 10-bit vs 12-bit output](../../../Iot-domain/iot-practice/01-iot-fundamentals/014-adc-resolution-10-bit-vs-12-bit-output.md)

**Q.**

How many ideal code levels do 10-bit and 12-bit ADCs provide?

**A.** They provide 1,024 and 4,096 levels. At the same reference voltage, the ideal quantization step for 12 bits is one quarter as large. Noise can reduce usable resolution.

## [Q015. I2C vs SPI vs UART — which to use?](../../../Iot-domain/iot-practice/01-iot-fundamentals/015-i2c-vs-spi-vs-uart-which-to-use.md)

**Q.**

Which bus would you choose for several low-rate addressed sensors, a fast display and a serial console?

**A.** I²C often fits a shared addressed sensor bus, SPI often fits high-rate peripherals with chip selects, and UART fits a simple asynchronous console. Compare distance, electrical constraints and board resources.

## [Q016. GPIO interrupt vs polling — output scenario](../../../Iot-domain/iot-practice/01-iot-fundamentals/016-gpio-interrupt-vs-polling-output-scenario.md)

**Q.**

When is an interrupt preferable to polling a GPIO input?

**A.** An interrupt can wake the processor for infrequent events. Keep its handler short, defer work, and handle debounce. Polling is useful when a fixed sample cadence is simpler or expected.

## [Q017. Watchdog timer — what happens output](../../../Iot-domain/iot-practice/01-iot-fundamentals/017-watchdog-timer-what-happens-output.md)

**Q.**

What happens when firmware stops feeding its watchdog?

**A.** After the configured deadline, a hardware watchdog typically resets the system or triggers a configured recovery action. Capture reset cause and avoid an endless reboot cycle after repeated failures.

## [Q018. OTA update flow — step by step output](../../../Iot-domain/iot-practice/01-iot-fundamentals/018-ota-update-flow-step-by-step-output.md)

**Q.**

How would you roll out a firmware update safely?

**A.** Authenticate the artifact, check compatibility, stage the download, verify it, and boot into a recoverable candidate slot. Confirm health before committing and roll back if validation fails.

## [Q019. Device shadow / digital twin concept](../../../Iot-domain/iot-practice/01-iot-fundamentals/019-device-shadow-digital-twin-concept.md)

**Q.**

A device is offline when its desired mode changes. What does a shadow model provide?

**A.** It can persist desired and last reported state so the device can reconcile when it reconnects. Commands that must happen exactly once need a separate action contract and acknowledgment.

[Reference](https://docs.aws.amazon.com/iot/latest/developerguide/iot-device-shadows.html)

## [Q020. DTLS vs TLS for IoT — difference](../../../Iot-domain/iot-practice/01-iot-fundamentals/020-dtls-vs-tls-for-iot-difference.md)

**Q.**

Why choose DTLS for a datagram application and TLS for a stream?

**A.** DTLS provides TLS-like protections over datagram transports and handles datagram loss and reordering at the protocol layer. TLS assumes a reliable, ordered transport and is commonly used over TCP.

[Reference](https://www.rfc-editor.org/rfc/rfc9147.html)

## [Q021. Certificate-based auth vs token auth IoT](../../../Iot-domain/iot-practice/01-iot-fundamentals/021-certificate-based-auth-vs-token-auth-iot.md)

**Q.**

How do certificate and token credentials differ for fleets?

**A.** Certificates with proof of private-key possession fit per-device identity and mutual TLS. Tokens require an issuer, protected delivery and expiry. Both designs need provisioning, rotation, scope and revocation.

## [Q022. Firmware vs software in IoT context](../../../Iot-domain/iot-practice/01-iot-fundamentals/022-firmware-vs-software-in-iot-context.md)

**Q.**

How is device firmware different from ordinary application software?

**A.** Firmware runs close to the hardware and often owns boot, peripherals and radio behavior. The distinction is about the runtime and update constraints, not a different kind of source code.

## [Q023. RTOS vs bare-metal — which scenario](../../../Iot-domain/iot-practice/01-iot-fundamentals/023-rtos-vs-bare-metal-which-scenario.md)

**Q.**

When would you choose an RTOS instead of a bare-metal loop?

**A.** An RTOS helps coordinate tasks with timing priorities and drivers. A simple loop can fit one predictable workload with tighter memory and complexity constraints.

## [Q024. DMA — what is it, when to use](../../../Iot-domain/iot-practice/01-iot-fundamentals/024-dma-what-is-it-when-to-use.md)

**Q.**

Why does DMA help when sampling continuously?

**A.** DMA can move samples between a peripheral and memory with reduced CPU intervention. Choose buffer ownership and cache-coherency rules and handle completion without overwriting unread data.

## [Q025. CRC checksum — why needed in IoT](../../../Iot-domain/iot-practice/01-iot-fundamentals/025-crc-checksum-why-needed-in-iot.md)

**Q.**

What can a CRC tell you about a received message?

**A.** It detects many accidental transmission errors. It does not authenticate a sender or protect against deliberate changes. Use an authenticated protocol for security.

## [Q026. Endianness — big endian vs little endian output](../../../Iot-domain/iot-practice/01-iot-fundamentals/026-endianness-big-endian-vs-little-endian-output.md)

**Q.**

How is the integer 0x1234 represented in two bytes?

**A.** Big-endian sends 0x12 then 0x34. Little-endian sends 0x34 then 0x12. Validate byte order explicitly at serialization boundaries.

## [Q027. Time synchronization — NTP vs PTP in IoT](../../../Iot-domain/iot-practice/01-iot-fundamentals/027-time-synchronization-ntp-vs-ptp-in-iot.md)

**Q.**

When would you consider PTP rather than NTP?

**A.** NTP serves general clock synchronization. PTP may fit stricter timing goals when supported by network and hardware. Choose by measured error targets and deployment constraints.

[Reference](https://www.rfc-editor.org/rfc/rfc5905.html)

## [Q028. Heartbeat vs keepalive — difference + output](../../../Iot-domain/iot-practice/01-iot-fundamentals/028-heartbeat-vs-keepalive-difference-output.md)

**Q.**

A device sends MQTT PINGREQ but no business telemetry. Is the application healthy?

**A.** PINGREQ can help maintain the transport session. A separate application heartbeat should reflect the device or workload's ability to perform the work you care about.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [Q029. Telemetry vs command vs event](../../../Iot-domain/iot-practice/01-iot-fundamentals/029-telemetry-vs-command-vs-event.md)

**Q.**

Classify a periodic temperature reading, a valve-close request and a verified overheat transition.

**A.** The reading is telemetry, the request is a command, and the transition is an event. Give each suitable reliability, retention and correlation semantics.

## [Q030. Thing vs Device vs Asset — terminology](../../../Iot-domain/iot-practice/01-iot-fundamentals/030-thing-vs-device-vs-asset-terminology.md)

**Q.**

How can one asset relate to multiple devices?

**A.** An asset is the business object, such as a pump. Devices are physical connected units. A thing is commonly the logical registry identity. Define the mapping explicitly so device replacement preserves asset history.
