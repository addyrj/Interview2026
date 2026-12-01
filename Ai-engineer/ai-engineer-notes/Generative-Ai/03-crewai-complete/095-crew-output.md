# 095. Crew output

**हिंदी में — Crew output**

Final response को validate करके अगली service को दें।

## How it works

Crew output is the result returned at kickoff. Decide the application contract before generating prose. Configure a structured final task when the caller expects fields.

## Tariff Agent example

Return a classification candidate with evidence and a review flag. If evidence is absent, route to a human review queue.

## Interview question

**Should the service serialize the text directly?**

Parse and validate the structured payload first. Keep human-readable text for display and return a stable schema to callers.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)
