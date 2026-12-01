# 047. Topic design best practices — real examples

## Concept

Use stable topic levels for tenant, device and message class. Enforce permissions at the broker and keep sensitive values out of names.

## Interview practice

Design tenant/acme/device/42/telemetry and a distinct command topic. Test that a second tenant cannot subscribe to either.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
