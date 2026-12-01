# 109. @start decorator

**हिंदी में — Flow का शुरुआती step**

Entry step में request normalize करके state initialize करें।

## How it works

The start decorator declares a Flow entry method. Establish validated starting state there before work that depends on it.

## Tariff Agent example

Normalize the origin country and validate the shipment reference at kickoff. Downstream steps receive a consistent request.

## Interview question

**Should an entry step perform a costly write?**

Prefer validation and preparation first. If a write is necessary, give it an idempotency key that survives retries.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)
