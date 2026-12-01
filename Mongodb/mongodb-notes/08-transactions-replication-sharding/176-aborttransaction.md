# 176. abortTransaction()

## Concept

Abort discards uncommitted changes. Failure handling should preserve useful diagnostics and close the session.

## Interview practice

Trigger a business rule violation and verify writes are absent after abort.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)
