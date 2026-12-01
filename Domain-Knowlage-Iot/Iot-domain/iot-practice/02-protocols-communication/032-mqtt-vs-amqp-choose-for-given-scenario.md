# 032. MQTT vs AMQP — choose for given scenario

## Concept

MQTT fits device telemetry and topic subscriptions. AMQP 1.0 is a general messaging protocol with link and settlement semantics that can suit service-side processing.

## Interview practice

Sketch MQTT at the device boundary and AMQP in the backend. Explain where you acknowledge each message and prevent duplicated business effects.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
