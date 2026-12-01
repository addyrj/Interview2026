# 165. AutoGen Deployment

**हिंदी में — AutoGen deployment**

Versions, dependencies और resource limits तय करके agents deploy करें।

## How it works

Pick one-process or distributed deployment based on measured requirements. Version message schemas and configuration. Limit in-flight work and preserve trace IDs across workers.

## Tariff Agent example

A tariff review queue records the run ID, rule snapshot and model configuration. A restart resumes queued work under controlled retry and deduplication rules.

## Interview question

**How do you validate a deployment rollout?**

Exercise a mixed-version worker rollout with existing queued jobs, and verify that failures remain visible and safe to retry.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/distributed-agent-runtime.html)
