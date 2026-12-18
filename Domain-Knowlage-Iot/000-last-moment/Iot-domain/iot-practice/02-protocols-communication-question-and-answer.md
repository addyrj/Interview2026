# Protocols Communication Q&A

## Important scenario Q&A

**Q. A gateway reports negative readings as huge positives. What do you inspect?**

**A.** Compare known fixture bytes and verify signedness, byte order and scaling at the gateway boundary.

## [031. MQTT vs CoAP — choose for given scenario](../../../Iot-domain/iot-practice/02-protocols-communication/031-mqtt-vs-coap-choose-for-given-scenario.md)

**Q. What is the main interview takeaway from MQTT vs CoAP — choose for given scenario?**

**A.** Choose MQTT for brokered telemetry with multiple subscribers. CoAP offers a resource-oriented protocol commonly used over UDP on constrained links.

**Q. How can you practise or verify this topic?**

**A.** Compare a fleet reporting temperatures with a constrained controller reading one local resource. List the delivery and network assumptions.

[Reference](https://www.rfc-editor.org/rfc/rfc7252)

## [032. MQTT vs AMQP — choose for given scenario](../../../Iot-domain/iot-practice/02-protocols-communication/032-mqtt-vs-amqp-choose-for-given-scenario.md)

**Q. What is the main interview takeaway from MQTT vs AMQP — choose for given scenario?**

**A.** MQTT fits device telemetry and topic subscriptions. AMQP 1.0 is a general messaging protocol with link and settlement semantics that can suit service-side processing.

**Q. How can you practise or verify this topic?**

**A.** Sketch MQTT at the device boundary and AMQP in the backend. Explain where you acknowledge each message and prevent duplicated business effects.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [033. MQTT vs WebSocket — when to use which](../../../Iot-domain/iot-practice/02-protocols-communication/033-mqtt-vs-websocket-when-to-use-which.md)

**Q. What is the main interview takeaway from MQTT vs WebSocket — when to use which?**

**A.** MQTT defines message semantics. WebSocket provides a bidirectional channel for protocols, including MQTT, or for custom application messages.

**Q. How can you practise or verify this topic?**

**A.** A device publishes MQTT and a browser needs updates. Compare using an application WebSocket gateway with browser-side MQTT subscriptions.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [034. HTTP/REST vs MQTT for IoT — pros/cons](../../../Iot-domain/iot-practice/02-protocols-communication/034-http-rest-vs-mqtt-for-iot-pros-cons.md)

**Q. What is the main interview takeaway from HTTP/REST vs MQTT for IoT — pros/cons?**

**A.** HTTP works well for discrete queries and uploads. MQTT suits lightweight long-lived pub/sub and needs broker and session operations.

**Q. How can you practise or verify this topic?**

**A.** Explain why you might use HTTPS for firmware downloads but MQTT for telemetry.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [035. Modbus RTU vs Modbus TCP — difference](../../../Iot-domain/iot-practice/02-protocols-communication/035-modbus-rtu-vs-modbus-tcp-difference.md)

**Q. What is the main interview takeaway from Modbus RTU vs Modbus TCP — difference?**

**A.** Modbus RTU frames serial messages with address and CRC. Modbus TCP uses an MBAP header over TCP.

**Q. How can you practise or verify this topic?**

**A.** Trace how a gateway maps unit identifiers and explain where any access controls belong.

## [036. OPC-UA — what, when, why](../../../Iot-domain/iot-practice/02-protocols-communication/036-opc-ua-what-when-why.md)

**Q. What is the main interview takeaway from OPC-UA — what, when, why?**

**A.** OPC UA provides industrial information modeling, discovery and communication services. Choose the profile and security settings for the deployment.

**Q. How can you practise or verify this topic?**

**A.** Model a pump with attributes, alarms and historical readings. Explain the benefit of a typed model to another vendor.

## [037. Zigbee vs Z-Wave vs Thread — smart home](../../../Iot-domain/iot-practice/02-protocols-communication/037-zigbee-vs-z-wave-vs-thread-smart-home.md)

**Q. What is the main interview takeaway from Zigbee vs Z-Wave vs Thread — smart home?**

**A.** Zigbee, Z-Wave and Thread support different ecosystems and radio or network stacks. Thread carries IPv6 and Matter can run over it.

**Q. How can you practise or verify this topic?**

**A.** Compare three choices for battery sensors using supported devices, mesh coverage, gateway needs and interoperability.

## [038. LoRa vs LoRaWAN — difference](../../../Iot-domain/iot-practice/02-protocols-communication/038-lora-vs-lorawan-difference.md)

**Q. What is the main interview takeaway from LoRa vs LoRaWAN — difference?**

**A.** LoRa describes the radio modulation. LoRaWAN defines a network protocol and device/network roles around that radio.

**Q. How can you practise or verify this topic?**

**A.** Explain gateway versus application server responsibilities and identify how regional constraints affect reporting rate.

## [039. LoRaWAN vs NB-IoT vs LTE-M — choose](../../../Iot-domain/iot-practice/02-protocols-communication/039-lorawan-vs-nb-iot-vs-lte-m-choose.md)

**Q. What is the main interview takeaway from LoRaWAN vs NB-IoT vs LTE-M — choose?**

**A.** LoRaWAN can fit sparse telemetry where gateway coverage is available. NB-IoT and LTE-M use operator networks with different coverage and mobility characteristics.

**Q. How can you practise or verify this topic?**

**A.** Decide for a fixed meter and a moving tracker using coverage testing, power budget and message requirements.

## [040. BLE vs WiFi vs Zigbee — power comparison](../../../Iot-domain/iot-practice/02-protocols-communication/040-ble-vs-wifi-vs-zigbee-power-comparison.md)

**Q. What is the main interview takeaway from BLE vs WiFi vs Zigbee — power comparison?**

**A.** BLE can suit low-rate personal-area devices, Wi‑Fi can suit high bandwidth, and Zigbee can suit low-rate mesh.

**Q. How can you practise or verify this topic?**

**A.** Estimate duty cycle and connection overhead before ranking power. Include the cost of routers or gateways.

## [041. 6LoWPAN — what is it](../../../Iot-domain/iot-practice/02-protocols-communication/041-6lowpan-what-is-it.md)

**Q. What is the main interview takeaway from 6LoWPAN — what is it?**

**A.** 6LoWPAN adapts IPv6 to low-power links using mechanisms such as header compression and fragmentation.

**Q. How can you practise or verify this topic?**

**A.** Explain how a fragmentation loss can affect delivery of a larger packet and why keeping payloads small helps.

## [042. CoAP — confirmable vs non-confirmable](../../../Iot-domain/iot-practice/02-protocols-communication/042-coap-confirmable-vs-non-confirmable.md)

**Q. What is the main interview takeaway from CoAP — confirmable vs non-confirmable?**

**A.** CoAP Confirmable messages request acknowledgment and can be retried. Non-confirmable messages can avoid that overhead.

**Q. How can you practise or verify this topic?**

**A.** Choose message types for a periodic reading and a configuration write. Explain duplicates and application confirmation.

[Reference](https://www.rfc-editor.org/rfc/rfc7252)

## [043. STOMP protocol — when used in IoT](../../../Iot-domain/iot-practice/02-protocols-communication/043-stomp-protocol-when-used-in-iot.md)

**Q. What is the main interview takeaway from STOMP protocol — when used in IoT?**

**A.** STOMP is a text-oriented messaging protocol with commands for destinations, subscriptions and acknowledgments.

**Q. How can you practise or verify this topic?**

**A.** Explain how an organization might use STOMP over WebSocket for a browser without assuming it behaves like MQTT.

## [044. DDS (Data Distribution Service) — industrial IoT](../../../Iot-domain/iot-practice/02-protocols-communication/044-dds-data-distribution-service-industrial-iot.md)

**Q. What is the main interview takeaway from DDS (Data Distribution Service) — industrial IoT?**

**A.** DDS supports data-centric distributed pub/sub with configurable QoS and discovery.

**Q. How can you practise or verify this topic?**

**A.** Choose history and reliability settings for a control-room display and explain discovery constraints across network segments.

## [045. Sparkplug B — MQTT extension for industrial](../../../Iot-domain/iot-practice/02-protocols-communication/045-sparkplug-b-mqtt-extension-for-industrial.md)

**Q. What is the main interview takeaway from Sparkplug B — MQTT extension for industrial?**

**A.** Sparkplug standardizes an MQTT topic namespace, payload conventions and lifecycle messages for industrial systems.

**Q. How can you practise or verify this topic?**

**A.** Explain how birth and death information lets a consumer distinguish current equipment state from stale values.

## [046. MQTT 5.0 vs MQTT 3.1.1 — new features](../../../Iot-domain/iot-practice/02-protocols-communication/046-mqtt-5-0-vs-mqtt-3-1-1-new-features.md)

**Q. What is the main interview takeaway from MQTT 5.0 vs MQTT 3.1.1 — new features?**

**A.** MQTT 5 introduces capabilities including richer reason codes and properties, session and message expiry, and topic aliases.

**Q. How can you practise or verify this topic?**

**A.** Explain how message expiry differs from session expiry during an outage.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [047. Topic design best practices — real examples](../../../Iot-domain/iot-practice/02-protocols-communication/047-topic-design-best-practices-real-examples.md)

**Q. What is the main interview takeaway from Topic design best practices — real examples?**

**A.** Use stable topic levels for tenant, device and message class. Enforce permissions at the broker and keep sensitive values out of names.

**Q. How can you practise or verify this topic?**

**A.** Design tenant/acme/device/42/telemetry and a distinct command topic. Test that a second tenant cannot subscribe to either.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [048. Payload format — JSON vs CBOR vs MessagePack vs Protobuf](../../../Iot-domain/iot-practice/02-protocols-communication/048-payload-format-json-vs-cbor-vs-messagepack-vs-protobuf.md)

**Q. What is the main interview takeaway from Payload format — JSON vs CBOR vs MessagePack vs Protobuf?**

**A.** Text payloads simplify debugging. Binary encodings may reduce size. Protobuf also uses a schema and evolution rules.

**Q. How can you practise or verify this topic?**

**A.** Measure bytes and decode cost on representative telemetry, then test an older consumer against an added field.

## [049. Message ordering guarantees in MQTT](../../../Iot-domain/iot-practice/02-protocols-communication/049-message-ordering-guarantees-in-mqtt.md)

**Q. What is the main interview takeaway from Message ordering guarantees in MQTT?**

**A.** Treat order guarantees as scoped to the applicable publishing flow and protocol configuration. Consumers still need duplicate and gap handling.

**Q. How can you practise or verify this topic?**

**A.** Explain why two publishers do not provide a global order and how sequence numbers support reconciliation.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [050. Protocol bridge — MQTT to HTTP gateway](../../../Iot-domain/iot-practice/02-protocols-communication/050-protocol-bridge-mqtt-to-http-gateway.md)

**Q. What is the main interview takeaway from Protocol bridge — MQTT to HTTP gateway?**

**A.** An MQTT-to-HTTP bridge translates events into requests and needs a durable failure policy.

**Q. How can you practise or verify this topic?**

**A.** Return a temporary HTTP failure in a fixture and explain retry, deduplication and dead-letter behavior.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [051. TLS mutual authentication flow in IoT](../../../Iot-domain/iot-practice/02-protocols-communication/051-tls-mutual-authentication-flow-in-iot.md)

**Q. What is the main interview takeaway from TLS mutual authentication flow in IoT?**

**A.** Mutual TLS enables both peers to prove identity under configured trust. Broker authorization still maps device identity to allowed actions.

**Q. How can you practise or verify this topic?**

**A.** Explain certificate validation, private-key possession and a denied subscription after successful authentication.

## [052. Certificate rotation — zero downtime](../../../Iot-domain/iot-practice/02-protocols-communication/052-certificate-rotation-zero-downtime.md)

**Q. What is the main interview takeaway from Certificate rotation — zero downtime?**

**A.** Rotation needs trust overlap, staged deployment, and confirmation that old credentials can retire without isolating devices.

**Q. How can you practise or verify this topic?**

**A.** Plan a canary for old and new chains and define recovery for devices offline during rotation.

## [053. DTLS handshake — steps](../../../Iot-domain/iot-practice/02-protocols-communication/053-dtls-handshake-steps.md)

**Q. What is the main interview takeaway from DTLS handshake — steps?**

**A.** DTLS negotiates protection for datagrams while handling loss and reordering in its handshake machinery.

**Q. How can you practise or verify this topic?**

**A.** Compare a lost handshake datagram with dependence on reliable transport in TLS. Discuss startup cost and timeout handling.

[Reference](https://www.rfc-editor.org/rfc/rfc9147.html)

## [054. VPN vs TLS for IoT device communication](../../../Iot-domain/iot-practice/02-protocols-communication/054-vpn-vs-tls-for-iot-device-communication.md)

**Q. What is the main interview takeaway from VPN vs TLS for IoT device communication?**

**A.** A VPN protects configured network paths. TLS protects a particular application connection and verifies applicable peer identity.

**Q. How can you practise or verify this topic?**

**A.** Choose controls for a site gateway and an individual device connecting to a managed service.

## [055. Bandwidth optimization techniques in IoT](../../../Iot-domain/iot-practice/02-protocols-communication/055-bandwidth-optimization-techniques-in-iot.md)

**Q. What is the main interview takeaway from Bandwidth optimization techniques in IoT?**

**A.** Reduce bandwidth by measuring overhead, adapting sampling, compacting payloads and batching when deadlines allow.

**Q. How can you practise or verify this topic?**

**A.** Estimate wire usage before and after batching ten small readings and include retransmission overhead.

## [056. Message batching vs streaming — tradeoffs](../../../Iot-domain/iot-practice/02-protocols-communication/056-message-batching-vs-streaming-tradeoffs.md)

**Q. What is the main interview takeaway from Message batching vs streaming — tradeoffs?**

**A.** Batching reduces per-message overhead at the cost of waiting time and loss granularity. Streaming supports faster reactions.

**Q. How can you practise or verify this topic?**

**A.** Choose separate policies for alarms and temperature history with clear latency budgets.

## [057. Websocket in IoT — real-time dashboard](../../../Iot-domain/iot-practice/02-protocols-communication/057-websocket-in-iot-real-time-dashboard.md)

**Q. What is the main interview takeaway from Websocket in IoT — real-time dashboard?**

**A.** A WebSocket gateway can push authorized browser updates with reconnect and resync semantics.

**Q. How can you practise or verify this topic?**

**A.** Disconnect a test client, then restore state from a snapshot or sequence and verify no unauthorized subscription.

[Reference](https://www.rfc-editor.org/rfc/rfc6455)

## [058. gRPC in IoT — when to use](../../../Iot-domain/iot-practice/02-protocols-communication/058-grpc-in-iot-when-to-use.md)

**Q. What is the main interview takeaway from gRPC in IoT — when to use?**

**A.** gRPC suits typed service interfaces and streaming when both endpoints and infrastructure support it.

**Q. How can you practise or verify this topic?**

**A.** Compare gRPC between backend services with MQTT for constrained devices behind unreliable links.

## [059. MQTT over WebSocket — how and why](../../../Iot-domain/iot-practice/02-protocols-communication/059-mqtt-over-websocket-how-and-why.md)

**Q. What is the main interview takeaway from MQTT over WebSocket — how and why?**

**A.** MQTT over WebSocket carries MQTT packets on a WebSocket connection. The broker must support that listener and its security configuration.

**Q. How can you practise or verify this topic?**

**A.** Explain connection setup and what stays the same in topic, QoS and broker authorization semantics.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## [060. Offline buffering — store and forward pattern](../../../Iot-domain/iot-practice/02-protocols-communication/060-offline-buffering-store-and-forward-pattern.md)

**Q. What is the main interview takeaway from Offline buffering — store and forward pattern?**

**A.** Store and forward keeps events durably during outages and drains them under a controlled rate after recovery.

**Q. How can you practise or verify this topic?**

**A.** Choose queue capacity, eviction rules, sequence IDs and a test for restart halfway through replay.
