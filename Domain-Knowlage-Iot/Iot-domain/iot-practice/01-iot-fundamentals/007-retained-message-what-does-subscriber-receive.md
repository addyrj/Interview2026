# Q007. Retained message — what does subscriber receive?

## Question

A late subscriber joins a topic after an online status was published with retain enabled. What happens?

## Answer

With a matching subscription honoring retained delivery, the broker can send the stored latest status. Retention is per topic and differs from a history of all prior messages.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
