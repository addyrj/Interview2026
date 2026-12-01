# 155. SingleThreadedAgentRuntime

**हिंदी में — एक local event loop पर agent runtime**

एक process में async handlers चलाकर message flow को local test करें।

## How it works

Use the local Core runtime to register agents, dispatch messages and exercise application wiring in one process. Async handlers can overlap around waits, so shared mutable state still needs careful ownership.

## Tariff Agent example

Run evidence and review handlers with fixture messages and inspect the emitted recommendation without network infrastructure.

## Interview question

**What can block this runtime?**

Synchronous network calls or CPU-heavy processing stall its event loop. Use asynchronous I/O or offload heavy work.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/agent-and-agent-runtime.html)
