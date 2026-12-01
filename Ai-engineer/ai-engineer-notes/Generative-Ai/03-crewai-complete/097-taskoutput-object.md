# 097. TaskOutput object

**हिंदी में — TaskOutput object**

हर task के result को उसके contract के अनुसार पढ़ें।

## How it works

TaskOutput represents an individual task result. A configured schema can expose a structured value alongside raw output.

## Tariff Agent example

Inspect the evidence extraction result separately from the final recommendation. Reject a candidate whose cited rule ID is absent from the evidence step.

## Interview question

**Why inspect a TaskOutput if the final answer looks valid?**

A correct-looking answer can hide a failed lookup. Validate intermediate evidence where the application needs provenance.

[CrewAI documentation](https://docs.crewai.com/en/concepts/tasks)
