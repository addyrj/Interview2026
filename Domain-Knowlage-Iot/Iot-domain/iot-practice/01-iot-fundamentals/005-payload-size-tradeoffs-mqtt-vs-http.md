# Q005. Payload size tradeoffs — MQTT vs HTTP

## Question

Is MQTT always smaller than HTTP for a tiny payload?

## Answer

MQTT can avoid repeated request headers and reuse a connection. Compare actual wire bytes including transport setup, headers, acknowledgments and batching under the same usage pattern.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
