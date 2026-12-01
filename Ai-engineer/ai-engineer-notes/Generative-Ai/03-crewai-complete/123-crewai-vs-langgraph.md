# 123. CrewAI vs LangGraph

**हिंदी में — CrewAI और LangGraph का चुनाव**

Team roles और graph transitions की ज़रूरत के आधार पर framework चुनें।

## How it works

CrewAI emphasizes roles, tasks, crews and Python flows. LangGraph gives a state graph as the main workflow abstraction. Compare the shape of state transitions, replay, and team maintenance.

## Tariff Agent example

Choose a role-based crew for evidence gathering and review. Consider a graph when detailed checkpointed transitions across branches dominate the design.

## Interview question

**Can the two approaches solve the same problem?**

Yes. Prototype the most failure-prone path in each and compare testability, persistence, operational visibility and team familiarity.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)
