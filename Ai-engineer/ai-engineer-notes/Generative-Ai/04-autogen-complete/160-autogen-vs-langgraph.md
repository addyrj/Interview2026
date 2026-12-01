# 160. AutoGen vs LangGraph

**हिंदी में — AutoGen और LangGraph में अंतर**

Conversation और message passing चाहिए या explicit state graph, यह पहले तय करें।

## How it works

AutoGen models interacting agents and messages. LangGraph models a stateful computation with nodes and transitions. Compare how each expresses state, termination and resumption for your workload.

## Tariff Agent example

Use a conversation for open-ended analyst/reviewer feedback. Use explicit states when validation, review and resume paths must be visible to operators.

## Interview question

**How do you compare reliability?**

Prototype an interrupted run and a malformed intermediate result in both. Compare recovery behavior and the information exposed to the operator.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/index.html)
