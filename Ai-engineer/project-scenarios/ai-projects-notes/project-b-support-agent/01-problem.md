# Project B · Customer Support AI Agent · Part 01

**हिंदी में · ग्राहक सहायता एजेंट की व्यावसायिक समस्या**

[All projects](../README.md) · [Python demo](code/support_baseline.py) · [Practice scorecard](../common/part-01-scorecard.md)

## Interview goal

Explain where a support assistant creates value, when it should use a deterministic workflow, and where human approval or escalation belongs.

## Explanation in English

Customers ask about order status, support policies and refunds in the same channel. An operator often has to identify the task, look up the order and repeat routine instructions. The practice project handles common questions and routes sensitive or ambiguous requests to support with context.

Order status comes from the order service. Policies come from approved FAQ documents. A refund flow uses authoritative order data, eligibility rules and a separate approval path. The assistant can interpret language or ask for missing information. The application supplies authenticated identity and enforces access and business rules at the operation boundary.

Measure correct task completion by intent, appropriate escalation, and time to resolution. Treat unauthorized disclosures and duplicate refund actions as separate safety outcomes.

## हिंदी में समझें

ग्राहक एक ही चैट में order status, return policy और refund पूछ सकते हैं। Support टीम को बार-बार order ढूँढकर वही जानकारी देनी पड़ती है। यह प्रोजेक्ट सामान्य सवालों का जवाब देता है और अस्पष्ट या संवेदनशील अनुरोध सही टीम को भेजता है।

Order status सीधे order service से आएगा और policy का जवाब approved FAQ से। Refund के लिए backend ग्राहक की पहचान, order ownership, रकम और eligibility की जाँच करेगा। Assistant ग्राहक की भाषा समझने और missing details माँगने में मदद करता है। Approval का नियम application संभालता है।

## Decision table

| Choice | When it fits | Advantage | Trade-off |
| --- | --- | --- | --- |
| Rules and fixed intents | Stable tasks such as order status | Predictable and simple to verify | Users may phrase requests outside the supported intent set |
| Language model with allowed tools | Requests vary in wording or combine tasks | Natural interaction and clarification | Adds latency and requires tool contract, output and routing checks |
| Human approval or handoff | Financial decisions, policy exceptions and ambiguous requests | Review by a responsible operator | Adds a queue and requires enough context to continue the case |

## Data flow

```text
Customer message -> Classify intent or ask for clarification
    -> Application identity + validated request
    -> FAQ / authorized order lookup / refund review
    -> Response or support handoff
```

## Run the baseline

From the Interview repository root, run the Python 3.10+ fixture. The inputs already contain intent labels to isolate routing. Both refund branches return a decision for a simulated order.

```bash
python3 Ai-engineer/project-scenarios/ai-projects-notes/project-b-support-agent/code/support_baseline.py
```

Expect `status_shipped`, `order_unavailable`, `refund_preview`, `refund_requires_review`, `show_support_faq`, and `human_support` in that order. The lab threshold for manual review is a refund amount above ₹5,000.

## Numbers to mention

| Metric | Practice result or target |
| --- | --- |
| Fixture routing | **6 of 6** expected routes. The fixture starts with known intents. |
| Order ownership | **1 of 1** cross-account lookup denied in the fixture |
| Agent task completion | Example pilot target **at least 90%** on a reviewed set of permitted, answerable tasks. Track unsafe success and justified handoff separately. |

## Failure story to practice

**Simulated failure.** A future refund tool times out after submitting a refund. A retry can create a second refund if the action is identified only by its individual request.

**Diagnosis and fix.** Check the operation record against the payment provider result. Model a stable refund operation ID, persist its state, and reconcile an ambiguous result before retrying. In a later build, simulate a lost response and confirm that repeated requests finish with one effective refund. The Part 01 fixture exercises routing and approval decisions.

## 30-second interview answer

**English.** “I’d automate routine support work such as authorized order lookups and FAQ answers. A model can interpret requests, while the backend controls access and approval. Refunds use stored order details and route for review based on policy. I’d measure correct resolution, appropriate escalation, and operation safety separately.”

**हिंदी।** “मैं order status और FAQ जैसे सामान्य support काम automate करूँगा। Model ग्राहक का intent समझ सकता है। Backend identity, order ownership और approval verify करेगा। Refund में सही eligibility और सुरक्षित retry ज़रूरी हैं। मैं सही resolution और सही escalation दोनों मापूँगा।”

## Five follow-up questions

1. **Easy · Where does the order status come from?** The authorized order service. The assistant can explain the returned state in plain language.
2. **Medium · When does a refund go to human review?** In this lab, when the stored amount exceeds ₹5,000. A product version would use the support team's policy and eligibility outcomes.
3. **Medium · How do you start an evaluation before integrating a model?** Replay intent labels and expected routes against the same workflow the model would call. Add separate transcripts to evaluate intent recognition.
4. **Hard · How do you handle a refund timeout?** Persist a stable operation ID, check the current outcome, and reconcile before potentially retrying with the same identity.
5. **Trap · If the customer says the order belongs to them, can the tool show it?** The tool should verify ownership using the authenticated application identity and stored order data.

## Checklist

- [ ] Identify which steps interpret language and which enforce policy.
- [ ] Explain both refund branches and the cross-account test.
- [ ] Explain how you would verify one effective refund after a retry.

## Three-line recap

- **User need ·** Resolve everyday support requests faster. **ज़रूरत ·** सामान्य support अनुरोध जल्दी हल करना।
- **Decision ·** Put identity and approval in the application. **फ़ैसला ·** Identity और approval का नियम application में रखें।
- **Evidence ·** Test routing, handoff and ownership. **जाँच ·** Routing, handoff और ownership verify करें।

**Next lesson · Part 02, Requirements.** Specify supported intents, access checks, refund approval, and escalation.
