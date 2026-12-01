# 096. CrewOutput object

**हिंदी में — CrewOutput object**

CrewOutput में final result और run metadata को अलग पढ़ें।

## How it works

Use CrewOutput to inspect the final result and the task outputs from a run. Select the structured representation appropriate to the final task configuration.

## Tariff Agent example

Return the validated classification to the UI and retain a redacted trace of the evidence-collection task for diagnosis.

## Interview question

**What happens when the final task has no output schema?**

The caller can read raw text. Structured fields can be absent, so validate the configuration and handle that condition explicitly.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)
