# Q028. Heartbeat vs keepalive — difference + output

## Question

A device sends MQTT PINGREQ but no business telemetry. Is the application healthy?

## Answer

PINGREQ can help maintain the transport session. A separate application heartbeat should reflect the device or workload's ability to perform the work you care about.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
