# 126. AutoGen v0.4 Architecture

**हिंदी में — AutoGen v0.4 की बनावट**

Core messages और runtime संभालता है, जबकि AgentChat agents और teams की abstractions देता है।

## How it works

Core exposes agent identities, message handlers, topic subscriptions and runtimes. AgentChat adds reusable conversational agents and teams. Choose the abstraction that matches how much control the application needs over routing and lifecycle.

## Tariff Agent example

A tariff service uses an AgentChat team for analyst and reviewer roles. A separate Core component can consume completed-analysis events when more explicit routing is needed.

## Interview question

**When would you reach for Core directly?**

Use it when message types, subscriptions, runtime placement or custom lifecycle control drive the design.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/index.html)
