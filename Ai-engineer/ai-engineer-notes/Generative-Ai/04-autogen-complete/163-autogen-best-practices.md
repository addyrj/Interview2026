# 163. AutoGen Best Practices

**हिंदी में — AutoGen के production अभ्यास**

Turns, tools और timeouts सीमित करें और failure output साफ़ रखें।

## How it works

Define termination and resource budgets, validate tool parameters and persist only intended conversation state. Keep outputs attributable to source evidence.

## Tariff Agent example

Use an explicit maximum turn count and a review-required result when analyst and reviewer cannot agree.

## Interview question

**What do you test when the turn budget is reached?**

Assert that the workflow returns a typed incomplete outcome and leaves downstream writes untouched.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)
