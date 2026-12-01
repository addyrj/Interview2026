# 110. @listen decorator

**हिंदी में — Flow का dependent step**

Listener को वही input दें जिस पर उसका काम depend करता है।

## How it works

A listener runs after its configured trigger. Put shared data in explicit state and use the trigger relationship to express dependencies.

## Tariff Agent example

Start the evidence lookup after normalized shipment details are available. If independent lookups run in parallel, merge them in a later step.

## Interview question

**What can go wrong with shared state?**

Concurrent listeners can overwrite one another. Give branches distinct outputs and merge with an explicit deterministic rule.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)
