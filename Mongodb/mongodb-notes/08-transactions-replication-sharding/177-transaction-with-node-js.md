# 177. Transaction with Node.js

## Concept

In Node.js, a session transaction callback can be retried by the driver under eligible conditions. Pass the session to each operation and avoid parallel operations inside it.

## Interview practice

Fail one statement in a fixture and confirm persisted state and external effects both follow the design.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)
