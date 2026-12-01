# 120. CrewAI + FastAPI

**हिंदी में — Crew को API से चलाना**

लंबे run को job की तरह चलाएँ और client को status दें।

## How it works

A fast API can accept a validated request and hand off longer crew work to a worker. Apply timeouts and enforce tenant ownership at status and result endpoints.

## Tariff Agent example

A submission returns a job ID. The client polls status, and the worker validates the output before saving the result.

## Interview question

**Why avoid running a blocking model call in an async request handler?**

Blocking work can occupy the event loop. Offload the operation or enqueue the job and keep the API responsive.

[CrewAI documentation](https://docs.crewai.com/en/concepts/production-architecture)
