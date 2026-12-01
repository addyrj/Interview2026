# 098. CrewAI Tools — Complete

**हिंदी में — CrewAI tools का design**

Tool का input, output और failure पहले तय करें।

## How it works

Design a tool around one operation with a tight input contract, a bounded response, and predictable errors. Retry only failures that are transient and safe to repeat.

## Tariff Agent example

Expose lookup by rule ID. Return a short record with rule ID, effective date, and provenance, and represent a missing record explicitly.

## Interview question

**How do you keep tools economical?**

Return the fields the next decision needs. Measure tool latency, downstream token use and timeout rate.

[CrewAI documentation](https://docs.crewai.com/en/concepts/tools)
