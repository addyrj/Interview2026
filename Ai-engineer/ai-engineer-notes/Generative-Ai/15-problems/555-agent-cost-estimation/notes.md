# 555. Agent Cost Estimation

Estimate cost from input/output tokens, tool use, retries and compute, calibrated by measured traffic.

## Practice brief

Compute cost for expected and peak usage using example rates and label the assumptions.

[Related lessons](../../../21-interview-problems/)

[Implementation reference](../../../21-interview-problems/593-build-cost-tracker/notes.md)

## Runnable Python example

Use decimal arithmetic with explicit example rates. Multiply separately by expected and peak traffic.

```python
from decimal import Decimal

input_tokens = 2400
output_tokens = 600
input_per_million = Decimal("1.50")
output_per_million = Decimal("6.00")
tool_cost = Decimal("0.003")

per_run = (
    input_tokens * input_per_million + output_tokens * output_per_million
) / 1_000_000 + tool_cost

assert per_run == Decimal("0.0102")
assert per_run * 10_000 == Decimal("102")
assert per_run * 25_000 == Decimal("255")
```
