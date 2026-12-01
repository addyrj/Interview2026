# Senior full-stack consulting interview practice

Use the fictional client scenarios below for mock interviews. For questions about past experience, use a project you actually worked on and state your own role. [Project story template](12-Tell-Me-About-a-System-You-Designed.md)

| Scenario | Answer to practise | Follow-up |
| --- | --- | --- |
| Two departments ask for incompatible approval workflows. | Interview both teams about frequency, business outcomes and exceptions. Write sample cases and acceptance criteria, identify the decision owner, and ask them to choose a rule or a narrow exception. | What would you do if the owner was unavailable before implementation started? |
| A client asks whether its current platform can support approvals. | Map requirements against current capability. Identify which are supported, configurable or require development, and add evidence and ownership. Agree how to handle the mandatory gaps. | Which gap would justify a POC, and what would pass it? |
| Nobody knows whether partner data can be imported at peak volume. | Timebox the POC. Agree on representative input, a throughput and error-handling threshold, what data is allowed, and the decision the results will inform. Demo a success and a rejected input. | How would you report a result that meets performance goals but fails recovery? |
| A sponsor asks for a date before dependencies are confirmed. | Break the work into discovery, build, integration and rollout. Give a range with assumptions, highlight dependency risk, and set a date to refine the estimate. | What would you cut to meet a fixed date without weakening acceptance criteria? |
| A new reporting feature arrives midway through delivery. | Capture the outcome, estimate the cost, identify schedule and dependency impact, and take two concrete options to the change owner. Update the agreed scope after the decision. | How would you explain deferring the work to the team that requested it? |
| A vendor cutoff puts go-live at risk. | Escalate with the evidence, decision deadline and options. Separate confirmed impact from assumptions. Name an owner for a fallback and a next status check. | What would you tell the client if no fallback can meet the original deadline? |
| The role involves occasional client-site work. | State your real availability. Explain how you plan onsite discovery, demos, handoffs and secure access. Clarify travel frequency and lead time when needed. | How would you maintain decision records across remote and onsite teams? |

## Fit/Gap example

| Requirement | Current capability | Assessment | Evidence or next step |
| --- | --- | --- | --- |
| Managers can approve requests for their team | Existing workflow can select an approver by department | Configurable fit | Demo two departments and a denied request from the wrong department |
| High-value requests need independent second approval | Workflow offers one approval step | Gap | Confirm the threshold and audit requirement, then compare a configured extension with a custom workflow |
| Finance can export completed approvals | A scheduled export exists but its field list is unconfirmed | Open | Ask finance to validate a synthetic file against its import layout |

## A 20-minute mock

Spend five minutes clarifying the client need, eight minutes explaining your decision and evidence, five minutes handling follow-ups, and two minutes naming the trade-off you would revisit. Score yourself on clarity of ownership, testable acceptance criteria, and whether the stakeholder could make a decision from your explanation.

## Build your own stories

Prepare one example each for ownership, a disagreement, mentoring, a missed commitment, and a production incident. Write four lines per story for the situation, your responsibility, the action you personally took, and the result. Use a metric only if you can explain its source. End with what you changed afterward.
