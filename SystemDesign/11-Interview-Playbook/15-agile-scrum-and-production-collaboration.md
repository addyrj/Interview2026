# Agile/Scrum and senior engineering collaboration

**हिंदी में।** Product goal को छोटे testable outcomes में बाँटें। Sprint में planning, implementation, review और retrospective से feedback लेकर अगला काम तय करें। Senior engineer risks और dependencies को जल्दी सामने लाता है।

## Important concepts

| Concept | Interview answer |
| --- | --- |
| Agile | Iterative delivery, feedback, collaboration and adaptation to new evidence. |
| Scrum | Framework consisting of a Scrum Team, Sprints, events and artifacts with commitments. |
| Product Owner | Accountable for product value and effective Product Backlog management. |
| Scrum Master | Accountable for establishing Scrum and improving the team's effectiveness. |
| Developers | Plan and perform the work needed for a usable Increment and adapt their plan toward the Sprint Goal. |
| Sprint Planning / Daily Scrum | Plan toward a Sprint Goal, then inspect progress and adapt the implementation plan. |
| Sprint Review / Retrospective | Inspect product outcomes with stakeholders and improve the team's working practices. |
| Definition of Done | Shared quality criteria required for an Increment. Acceptance criteria describe expected behavior of a particular item. |

[Scrum Guide](https://scrumguides.org/scrum-guide.html)

## Scenario questions

**Q. Product asks for a new AI refund feature halfway through the sprint.**

**A.** Clarify value and risk, discuss impact on the Sprint Goal with the Product Owner, and negotiate scope. Establish acceptance criteria for authorization, approval, auditability and failure behavior. Update the plan transparently.

**Q. A mobile designer and backend engineer disagree about offline edits.**

**A.** Use concrete user flows to agree on contract semantics, version conflicts and visible sync states. Document the API and run a prototype with a network interruption before implementing both sides.

**Q. How do you review a junior engineer's code?**

**A.** Check correctness, existing contracts, tests, error handling and ownership of resources. Separate questions from requested changes, explain consequences and demonstrate a reproducible failing case. Agree on the fix and review the new tests.

**Q. How do you handle a production incident during planned work?**

**A.** Assess severity and coordinate immediate mitigation under the incident process. Communicate impact and changes to the plan. Record evidence, follow up on the root cause and assign recovery or prevention work with measurable acceptance criteria.

**Q. What is your contribution in a retrospective?**

**A.** Describe an observed bottleneck, its impact and a small improvement to try. For example, agree to run a shared mobile/backend contract test earlier in CI and measure how many integration failures it catches.
