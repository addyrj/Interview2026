# 101. CrewAI Memory — Complete

**हिंदी में — CrewAI memory**

Memory में उपयोगी जानकारी scope के साथ रखें और recall की सीमा तय करें।

## How it works

Persistent agent memory can retrieve relevant run context. Keep authoritative rules in a versioned source and use memory for context that can safely become stale.

## Tariff Agent example

Remember the customer's typical shipment properties within their scope. Look up the effective tariff from a separate source at decision time.

## Interview question

**What should an evaluation cover?**

Measure recall on useful facts, irrelevant retrieval, and isolation across tenants. Exercise correction and deletion too.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)
