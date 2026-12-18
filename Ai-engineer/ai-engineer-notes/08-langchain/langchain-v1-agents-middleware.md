# LangChain v1 agents, middleware and MCP

**हिंदी में।** LangChain v1 में `create_agent` tool-calling agent बनाने का मुख्य API है। LangGraph उसके execution और state की नींव देता है। Middleware से model और tool calls, approvals, limits और error handling को नियंत्रित कर सकते हैं।

## API generations

| API | Use |
| --- | --- |
| `langchain_classic.agents.AgentExecutor` | Maintain a pinned legacy integration. Migrate imports and compare tool behavior before a release. |
| `langgraph.prebuilt.create_react_agent` | Existing prebuilt graph agents and older examples. The LangChain v1 migration guide recommends the newer factory. |
| `langchain.agents.create_agent` | Build a model-driven tool loop with middleware, structured output, runtime context and optional checkpointing. |
| Custom LangGraph `StateGraph` | Make transitions, approvals, branching and application-specific state explicit. |

[LangChain v1 migration guide](https://docs.langchain.com/oss/python/migrate/langchain-v1)

## A small authenticated-context example

Install compatible versions of `langchain`, the selected model provider package and `langgraph` in a virtual environment. This illustrative snippet expects a configured model identifier and credentials in the server environment. The authenticated identity comes from the application, independent of the model's tool arguments.

```python
import os
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver

@dataclass(frozen=True)
class Caller:
    user_id: str

ORDERS = {"demo-1": ("alice", "shipped")}

@tool
def order_status(order_id: str, runtime: ToolRuntime[Caller]) -> str:
    """Return the status of an order belonging to the authenticated caller."""
    order = ORDERS.get(order_id)
    if order is None or order[0] != runtime.context.user_id:
        return "Order unavailable"
    return order[1]

agent = create_agent(
    model=os.environ["AGENT_MODEL"],
    tools=[order_status],
    context_schema=Caller,
    system_prompt="Answer using authorized order records. Ask for missing details.",
    checkpointer=InMemorySaver(),
    middleware=[
        ModelCallLimitMiddleware(run_limit=5, exit_behavior="error"),
        ToolCallLimitMiddleware(run_limit=8, exit_behavior="error"),
    ],
)

async def ask(question: str, authenticated_user: str, owned_thread: str):
    # The HTTP layer resolves the caller and verifies thread ownership first.
    return await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": owned_thread}, "recursion_limit": 12},
        context=Caller(authenticated_user),
    )
```

The in-memory checkpointer is useful during local development. A multi-worker service needs durable state, a database-backed checkpointer and an ownership check when loading a thread.

## Middleware and execution policy

Use middleware to apply model-call limits, tool-call limits, deterministic validation and tool-specific approvals around the agent loop. Different middleware hooks handle state before or after the model, wrap the model invocation, or wrap a tool call. Choose the hooks that match the policy and test them with deterministic messages. Use deadlines independently of graph recursion limits.

For example, an agent can read an authorized order without interruption. A refund request first produces a proposed operation, then pauses for an authenticated reviewer. At resume, re-read the order, check permissions and eligibility again, and execute with a persistent idempotency key.

**Failure case.** A retry middleware wraps a refund after the payment response is lost. A repeat call can duplicate the external effect. Persist the operation ID and reconcile the provider's outcome before retrying. Use bounded retry for safe read requests.

## Current MCP integration

The existing `MultiServerMCPClient` notes cover the separate adapter package and are useful for pinned installations. LangChain 1.4+ also documents a beta `langchain.mcp.MCPAdapter` integration. Confirm which adapter your application's lockfile contains.

```python
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

async def build_agent(model, url: str, token: str):
    client = MultiServerMCPClient({
        "orders": {
            "transport": "streamable_http",
            "url": url,
            "headers": {"Authorization": f"Bearer {token}"},
        }
    })
    tools = await client.get_tools()
    return create_agent(model, tools)
```

Use a configured trusted endpoint and a token scoped to the intended server. Build per request or use a correctly scoped session strategy. A privileged server must validate the caller at each tool invocation, even when discovery succeeded. Keep credentials out of tool descriptions and logs. See [current MCP adapter documentation](https://docs.langchain.com/oss/python/langchain/mcp) and [middleware guide](https://docs.langchain.com/oss/python/langchain/middleware/built-in).

With the documented beta API from the `langchain[mcp]` extra, the public documentation server is a small read-only example:

```python
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

async def ask_docs(model, question: str):
    async with MCPAdapter("https://docs.langchain.com/mcp") as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(model, tools)
        return await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
```

The code samples require the corresponding packages and configured provider. For a production integration, keep a checked-in lockfile and test the adapter migration against a fixture server.

## Interview questions and answers

**Q. How would you migrate an existing AgentExecutor service?**

**A.** Pin its baseline and collect a reviewed fixture of messages, tool calls and outcomes. Move to `create_agent` with message state, wrap policies in middleware and compare results, latency, side effects and recovery before switching traffic.

**Q. What happens when an agent reaches its recursion limit?**

**A.** Return a bounded incomplete or failed job state, retain its trace and safe checkpoint, and allow a controlled retry when appropriate. Investigate repeated tool calls and missing success criteria.

**Q. Can two users share the same agent instance?**

**A.** Share immutable configuration where supported. Supply caller context for each run, keep thread IDs authorized and isolate credentials, cache keys and request sessions.

**Q. How do you test an MCP-powered agent?**

**A.** Use a fake model for a known tool sequence and a local fixture server for discovery, validation, cancellation and unauthorized access. Exercise actual provider behavior separately, with a graded evaluation set.

**Q. What is the difference between MCP transport failure and a tool execution error?**

**A.** Transport failure concerns reaching or communicating with the server and can leave the outcome uncertain. A tool result can report an application failure. Handle both with a deadline, typed error states and operation-specific retry policy.

**Q. How do you handle a disconnected streaming user?**

**A.** Decide whether the work should stop or continue as a job. Stop cancellable model and tool work when appropriate, record a durable state, and reconcile any external write whose acknowledgement was lost.
