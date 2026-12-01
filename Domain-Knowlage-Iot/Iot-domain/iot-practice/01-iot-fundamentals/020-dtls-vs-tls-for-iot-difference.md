# Q020. DTLS vs TLS for IoT — difference

## Question

Why choose DTLS for a datagram application and TLS for a stream?

## Answer

DTLS provides TLS-like protections over datagram transports and handles datagram loss and reordering at the protocol layer. TLS assumes a reliable, ordered transport and is commonly used over TCP.

[Reference](https://www.rfc-editor.org/rfc/rfc9147.html)
