# 112. Flow State

**हिंदी में — Workflow की typed state**

State में request, evidence और status को अलग fields में रखें।

## How it works

Typed state exposes the values shared by Flow steps. Keep it serializable if execution must resume, and store references to large artifacts.

## Tariff Agent example

Store shipment ID, tariff version, evidence IDs, and the current status. Keep bulky sources outside workflow state.

## Basic example

This Python example models the state and route as ordinary functions, so the
decision can be exercised without a model or framework installation. A CrewAI
router can call the same function after the evidence step.

```python
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class TariffState:
    shipment_id: str
    rule_version: str
    evidence_ids: tuple[str, ...] = ()
    conflicting_rules: bool = False


def decide(state: TariffState) -> Literal["ready", "review"]:
    if not state.evidence_ids or state.conflicting_rules:
        return "review"
    return "ready"


assert decide(TariffState("shipment-1", "2026-11")) == "review"
assert decide(TariffState("shipment-1", "2026-11", ("rule-42",))) == "ready"
assert decide(TariffState("shipment-1", "2026-11", ("rule-42",), True)) == "review"
```

## Interview question

**Does a checkpoint make an external write safe to repeat?**

The write needs its own idempotency contract. Test interruption after the write and before checkpoint commit.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)
