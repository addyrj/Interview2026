# Q006. QoS levels — output for given scenario

## Question

If a QoS 1 publisher retransmits after a lost acknowledgment, can the application see the same event twice?

## Answer

Yes. QoS 1 permits duplicates. Attach an application event ID and deduplicate where the event has an effect. Subscriber delivery also depends on its granted QoS.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
