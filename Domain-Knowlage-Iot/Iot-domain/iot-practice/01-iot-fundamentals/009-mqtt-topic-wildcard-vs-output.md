# Q009. MQTT topic wildcard — + vs # output

## Question

Does devices/+/temp match devices/site/a/temp?

## Answer

No. Plus consumes exactly one topic level. A terminal hash matches multiple remaining levels, subject to the protocol's rules for special topics.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
