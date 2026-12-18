# My Input.Md Q&A

## Important scenario Q&A

**Q. A TV display misses an update while powered off. How do you isolate startup recovery?**

**A.** Check the wired IP and manually open the server URL. If reachable, verify the saved session, assigned display ID and latest content fetch on startup.

**Q. The display boots before the LAN is ready. How does it eventually show current content?**

**A.** Use a bounded retry loop for startup and reconnect, then load the latest assigned snapshot by display ID. Test startup without internet and without network link, then restore the LAN.

## [When to Use Which Protocol — Complete Decision Guide](../../../Iot-domain/iot-practice/My-input.md/mqtt.md)

**Q. What does MQTT add to IoT device communication?**

**A.** Brokered pub/sub decouples devices and consumers. Topic boundaries route data, QoS defines delivery behavior, and the app still needs duplicate handling and reconnection logic.

## [Real-Time Communication — Complete Guide](../../../Iot-domain/iot-practice/My-input.md/websocket.md)

**Q. When should you pick polling, SSE or WebSocket for an IoT dashboard?**

**A.** Use polling for infrequent updates, SSE for one-way server events, and WebSocket for interactive bidirectional messages. Plan authentication, reconnect and state resync.
