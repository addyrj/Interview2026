# 119. CrewAI Testing

**हिंदी में — Crew और Flow की testing**

पहले fake model और tools से rules जाँचें, फिर outputs evaluate करें।

## How it works

Use deterministic tests for routing, argument validation and failures. Evaluate model-dependent output using labeled scenarios and measurable criteria.

## Tariff Agent example

Stub the lookup to return missing evidence and assert that the Flow chooses review. Evaluate classification quality on a separate sample.

## Interview question

**Why split tests from evaluations?**

A fixed test catches a logic regression quickly. Repeated evaluations estimate model behavior and expose variation in final answers.

[CrewAI documentation](https://docs.crewai.com/en/concepts/testing)
