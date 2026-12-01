# 049. Message ordering guarantees in MQTT

## Concept

Treat order guarantees as scoped to the applicable publishing flow and protocol configuration. Consumers still need duplicate and gap handling.

## Interview practice

Explain why two publishers do not provide a global order and how sequence numbers support reconciliation.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
