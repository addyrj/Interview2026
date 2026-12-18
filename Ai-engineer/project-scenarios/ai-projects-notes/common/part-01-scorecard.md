# Part 01 Practice Scorecard

Use this scorecard after running a project demo. Record the case count and expected outcome before comparing results. Add new cases when a baseline appears to handle nearly everything in its starting fixture.

| Project | First baseline | Fixture outcomes to verify | Useful additional case |
| --- | --- | --- | --- |
| [A · Knowledge chatbot](../project-a-knowledge-bot/01-problem.md) | Exact FAQ lookup | Two cited answers, one missed paraphrase, one supported abstention | Add a question that another policy covers and confirm that the fixture abstains until the relevant evidence is included. |
| [B · Support agent](../project-b-support-agent/01-problem.md) | Rule-based routing with labeled intents | Six routes, including denial of a cross-account lookup and two distinct refund decisions | Check that an unknown order and an order owned by another account produce the same response. |
| [C · Classification assistant](../project-c-tariff-system/01-problem.md) | Exact label to fictional reference | Two single candidates and two clarification paths | Reorder the reference entries and confirm that the ambiguous case still asks for detail. |

## Record your result

| Field | What to write |
| --- | --- |
| Case | The input and the behavior you expected |
| Observation | The actual output, elapsed time if measured, and fixture version |
| Diagnosis | The input, decision rule or component that explains the output |
| Change | One change you made or would try next, with its trade-off |
| Verification | The original case, an ordinary success case, and a nearby edge case |

**Interview phrasing.** “I replayed [number] local fixture cases. [Outcome] showed a gap in [component]. I would try [change] and verify both the failed case and [nearby case].”

**हिंदी में।** “[संख्या] local cases चलाए। [नतीजे] से पता चला कि [component] में सुधार चाहिए। [बदलाव] के बाद पुराना failure और उससे मिलता-जुलता case फिर से चलाऊँगा।”
