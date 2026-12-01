# 180. Retry Logic for Transactions

## Concept

Use driver-supported retry handling or correct error-label logic with a deadline. A callback may run multiple times.

## Interview practice

Verify a retry does not duplicate a logical reservation or send multiple notifications.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)
