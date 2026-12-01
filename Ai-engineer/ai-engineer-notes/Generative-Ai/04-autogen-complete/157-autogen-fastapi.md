# 157. AutoGen + FastAPI

**हिंदी में — AutoGen को FastAPI से चलाना**

API request validate करे और हर user की conversation अलग रखे।

## How it works

Create shared resources with the service lifecycle. Load or create team state in a run-specific context and cap the concurrent work the service accepts.

## Tariff Agent example

Accept a shipment review request and return a run ID. Stream or poll for progress and tie the run ID to the authenticated tenant.

## Interview question

**Can all requests share one mutable team object?**

Concurrent runs can mix context and interfere with each other. Use a separate team for each conversation or serialize access to a scoped instance.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)
