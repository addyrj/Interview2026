# Q019. Device shadow / digital twin concept

## Question

A device is offline when its desired mode changes. What does a shadow model provide?

## Answer

It can persist desired and last reported state so the device can reconcile when it reconnects. Commands that must happen exactly once need a separate action contract and acknowledgment.

[Reference](https://docs.aws.amazon.com/iot/latest/developerguide/iot-device-shadows.html)
