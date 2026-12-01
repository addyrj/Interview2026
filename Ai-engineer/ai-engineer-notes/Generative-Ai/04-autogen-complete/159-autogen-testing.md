# 159. AutoGen Testing

**हिंदी में — AgentChat और Core की testing**

Fixture messages और fake clients से workflow के rules test करें।

## How it works

Test deterministic pieces with fixed agent and tool inputs. Contract-test message schemas and use separate model evaluations for variable outputs.

## Tariff Agent example

Return conflicting tariff rules from a stub and assert the run emits a review-required outcome and stops within its turn limit.

## Interview question

**What is a useful test invariant?**

Every recommendation marked ready has cited evidence, and every unresolved recommendation stops with an explicit review status.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)
