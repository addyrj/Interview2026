# Q011. Connection-oriented vs connectionless protocols

## Question

What do you lose when replacing a reliable ordered stream with datagrams?

## Answer

Datagrams preserve message boundaries but by themselves do not provide reliable ordered delivery. The application or a datagram-based protocol must supply any required retries and ordering.
