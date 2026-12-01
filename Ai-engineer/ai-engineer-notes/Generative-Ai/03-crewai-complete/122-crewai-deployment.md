# 122. CrewAI Deployment

**हिंदी में — Crew deployment**

API, workers और state को deployment में अलग संभालें।

## How it works

Version the runtime configuration and deploy workers with explicit concurrency and timeout limits. Define how queued work is recovered after restart.

## Tariff Agent example

Run the tariff worker behind a queue. Record the model, rule snapshot and prompt version for each result.

## Interview question

**How do you handle rollout with queued jobs?**

Attach a configuration version to the job and keep workers able to decode supported job schemas during rollout.

[CrewAI documentation](https://docs.crewai.com/en/concepts/production-architecture)
