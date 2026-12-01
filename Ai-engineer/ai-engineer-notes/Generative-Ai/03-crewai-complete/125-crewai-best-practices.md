# 125. CrewAI Best Practices

**हिंदी में — CrewAI के production अभ्यास**

Structured output, bounded retries और audit trail साथ रखें।

## How it works

Define task contracts and capability boundaries, limit iterations, and make review gates explicit. Measure the quality and cost of extra agents.

## Tariff Agent example

Keep rule lookup read-only and route uncertain results through review. Log trace IDs and the chosen rule version.

## Interview question

**What should fail closed?**

Missing evidence, denied permissions, and unverified structured outputs should stop automated submission and surface a clear review state.

[CrewAI documentation](https://docs.crewai.com/en/concepts/production-architecture)
