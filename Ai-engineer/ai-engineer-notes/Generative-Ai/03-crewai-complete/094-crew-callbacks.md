# 094. Crew callbacks

**हिंदी में — Crew callbacks**

Callback से progress record करें और business state अलग संभालें।

## How it works

Use step or task callbacks for observations such as run IDs, duration and outcome. Keep callbacks quick and make downstream accounting safe if an event is delivered again.

## Tariff Agent example

Record which shipment task completed and how long it took. Use a separate, explicit workflow step to submit anything externally.

## Interview question

**Where should error reporting run?**

Send a small, redacted event from the callback. Keep a trace ID and test that one reporting failure cannot duplicate a business action.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)
