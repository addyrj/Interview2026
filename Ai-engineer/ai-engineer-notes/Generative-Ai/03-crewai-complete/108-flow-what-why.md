# 108. Flow — What + Why

**हिंदी में — Flow का उद्देश्य**

Flow पूरे काम का क्रम संभालता है और agent विश्लेषण करता है।

## How it works

Use a Flow to coordinate multiple steps with explicit inputs and state. Choose a smaller direct function when you only need a single deterministic lookup.

## Tariff Agent example

A tariff review runs validation, enrichment and evidence checks. An existing rule lookup can be a direct service call.

## Interview question

**What does a Flow improve in an interview design?**

It makes each transition, failure path and dependency visible. You can test the workflow without calling a real model.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)
