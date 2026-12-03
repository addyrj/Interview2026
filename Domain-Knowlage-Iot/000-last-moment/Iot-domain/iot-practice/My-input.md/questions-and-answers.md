# My Input.Md Q&A

## [When to Use Which Protocol — Complete Decision Guide](../../../../Iot-domain/iot-practice/My-input.md/mqtt.md)

**Q. What does MQTT add to IoT device communication?**

**A.** Brokered pub/sub decouples devices and consumers. Topic boundaries route data, QoS defines delivery behavior, and the app still needs duplicate handling and reconnection logic.

## [Real-Time Communication — Complete Guide](../../../../Iot-domain/iot-practice/My-input.md/websocket.md)

**Q. When should you pick polling, SSE or WebSocket for an IoT dashboard?**

**A.** Use polling for infrequent updates, SSE for one-way server events, and WebSocket for interactive bidirectional messages. Plan authentication, reconnect and state resync.
