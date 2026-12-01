# 158. AutoGen Tracing

**हिंदी में — Agent calls और messages trace करना**

Trace ID से request, agent, tool और retry को जोड़ें।

## How it works

Instrument message handling and external calls to reconstruct a run. Keep timestamps, durations and outcome fields while redacting sensitive inputs.

## Tariff Agent example

Explain a slow tariff review by finding the model step and evidence lookup in the same trace.

## Interview question

**What should you avoid logging by default?**

Omit credentials, customer documents and raw prompts. Use controlled fixture replay when raw detail is required for diagnosis.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/open-telemetry.html)
