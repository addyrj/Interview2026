# 107. CrewAI Flows — New Feature

**हिंदी में — CrewAI Flows**

Flow से workflow और उसके निर्णय Python में साफ़ लिखें।

## How it works

A Flow coordinates stateful Python functions and can call a crew for reasoning. Visible transitions make branching and failure handling easier to test.

## Tariff Agent example

Normalize the shipment, call an analysis crew, validate its evidence, and route the result to either a response or review.

## Interview question

**Which decisions belong outside the model?**

Keep required validation, retry budgets, permission checks and review gates in deterministic steps.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)
