# 093. Crew tools

**हिंदी में — Crew-level tools**

एक काम के लिए ज़रूरी tools ही उस task या agent को दें।

## How it works

In a Crew, tools can be supplied to agents or tasks. Treat that configuration as a capability boundary. Use task-specific lists when different steps require different data or permissions.

## Tariff Agent example

Give the analyst a read-only tariff lookup. Keep requests for a human review in the Flow so the analyst cannot trigger one directly.

## Interview question

**How do you verify least privilege?**

Capture calls in a fake tool and assert the analyst can perform lookups only. Test a denied operation as well as the intended path.

[CrewAI documentation](https://docs.crewai.com/en/concepts/agents)
