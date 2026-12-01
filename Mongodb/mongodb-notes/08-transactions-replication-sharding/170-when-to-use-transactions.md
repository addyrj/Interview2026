# 170. When to Use Transactions

## Concept

Use transactions where partial persistence would violate a real invariant. Keep external effects outside retried callbacks or record intent atomically.

## Interview practice

Choose how to send a notification after the transaction commits, with a durable outbox where needed.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)
