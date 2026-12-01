# 121. CrewAI Tracing

**हिंदी में — Crew run को trace करना**

Trace में run ID रखें और sensitive prompt data redact करें।

## How it works

Trace a workflow by correlating the request, crew, tasks, tools and provider calls. Record durations and outcomes with a small set of useful fields.

## Tariff Agent example

Find whether a slow tariff answer spent its time waiting for the provider or fetching evidence. Keep customer details out of diagnostic payloads.

## Interview question

**What should a trace explain?**

It should identify the slow or failing step, carry enough context to reproduce it on a test fixture, and explain retry cost.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)
