# Q008. Last Will and Testament — when does it trigger?

## Question

When does a broker publish an MQTT Will?

## Answer

A broker can publish the registered Will after unexpected connection loss, subject to protocol and session settings. A normal DISCONNECT generally suppresses it unless the client explicitly requests Will publication.

[Reference](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
