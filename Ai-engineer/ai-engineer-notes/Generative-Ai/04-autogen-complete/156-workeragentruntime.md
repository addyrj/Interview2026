# 156. WorkerAgentRuntime

**हिंदी में — Distributed agent worker runtime**

Worker अलग processes में चल सकते हैं। Message schema और failures की handling पहले तय करें।

## How it works

AutoGen documents a distributed runtime with worker processes and a host for communication. Check the support and API of your exact package version before choosing it for production.

## Tariff Agent example

Keep document handling and evidence review in separate workers. Send a reference to a source document instead of a large document body.

## Interview question

**Does distributing agents guarantee delivery or exactly-once side effects?**

Define those guarantees in the application and storage layer. Audit duplicates, timeouts and worker restarts with failure tests.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/distributed-agent-runtime.html)
