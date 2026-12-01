# 198. Checkpoint + Resume Pattern

Checkpointing persists progress for resumption. External effects need idempotency even when progress is checkpointed.

## Interview practice

Crash after recording a review but before saving state, and verify resumption does not create a duplicate.

[Related lessons](../../11-langgraph/)

## Runnable Python example

A checkpoint can lag behind a successful write. An idempotency key makes replay return the original receipt.

```python
receipts: dict[str, str] = {}


def record_review(run_id: str, classification: str) -> str:
    return receipts.setdefault(run_id, classification)


assert record_review("run-17", "7208") == "7208"
assert record_review("run-17", "replayed") == "7208"
assert len(receipts) == 1
```
