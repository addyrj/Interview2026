# 437. Memory Conflict Resolution

Conflict resolution needs typed provenance, policy and sometimes review.

## Interview practice

Resolve two language preferences by latest verified user update and flag disagreements about authoritative rules.

[Related lessons](../../13-memory/)

## Runnable Python example

Recency breaks ties between equally authoritative records. Evidence about an external rule should come from that rule's source.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Preference:
    language: str
    verified: bool
    revision: int


def resolve(records: list[Preference]) -> Preference | None:
    candidates = [record for record in records if record.verified]
    return max(candidates, key=lambda record: record.revision, default=None)


old = Preference("en", True, 1)
new = Preference("hi", True, 2)
assert resolve([old, new, Preference("fr", False, 3)]) == new
assert resolve([Preference("fr", False, 3)]) is None
```
