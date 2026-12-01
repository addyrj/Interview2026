# 102. Short-term Memory

**हिंदी में — Run के अंदर का context**

Current run के facts को temporary state में रखें।

## How it works

Short-term context supports later steps in the same run. Pass exact values through typed state when correctness depends on them.

## Tariff Agent example

Carry shipment ID, country and candidate code from extraction to evidence lookup. Discard temporary text after the request retention window.

## Interview question

**When is typed state sufficient?**

Use it for facts already known in the run with a fixed structure. Retrieval helps when you need to search across a larger set of observations.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)
