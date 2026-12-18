# Mock interview Q&A

## Cyient interview follow-ups

**Q. What is the difference between a high-level and a low-level software requirement?**

**A.** A high-level requirement describes required behavior. A low-level requirement refines it into implementable, testable rules. Link both to their source and verification. For stale measurements, trace operator-visible status to timing and valid-sample rules. [Worked requirements and test cases](../07-mock-interview/cyient-interview.md#q-how-do-you-turn-a-product-need-into-high-level-and-low-level-software-requirements)

**Q. What goes in a software development process document?**

**A.** Document who owns requirements, code review, build and integration, tests, release approval, and change control. State which records prove each step was completed. [Process example](../07-mock-interview/cyient-interview.md#q-what-goes-in-a-software-development-process-document)

**Q. How do you integrate firmware or a service on a new target board?**

**A.** Record board revision and expected software baseline. Build using the approved target toolchain, deploy an identified artifact, capture boot and service logs, and verify real device interfaces before running qualification procedures. [Target board walkthrough](../07-mock-interview/cyient-interview.md#q-how-do-you-build-and-integrate-software-on-a-target-board)

**Q. What do you put in a compliance matrix?**

**A.** Record the clause or requirement, applicability, verification method, test ID, target build, status, and evidence or deviation. Check traceability from requirements to tests and back. [Worked matrix](../07-mock-interview/cyient-interview.md#q-what-is-a-compliance-matrix-and-how-do-you-use-it)

**Q. How do you handle a failed qualification test before release?**

**A.** Save the result and baseline, identify affected requirements and impact, and follow the project's correction or deviation review. Re-test against an identified build and preserve the original evidence. [Worked matrix](../07-mock-interview/cyient-interview.md#q-what-is-a-compliance-matrix-and-how-do-you-use-it)

**Q. How do you mentor a junior engineer preparing an embedded change?**

**A.** Agree on the requirement, interface, and acceptance test, then pair on a small initial change. Give specific review feedback and delegate a bounded follow-up so the engineer can demonstrate independent ownership. [Leadership answer](../07-mock-interview/cyient-interview.md#q-how-do-you-lead-requirements-analysis-and-mentor-junior-engineers)

**Q. How do you ensure the software work follows the applicable safety process?**

**A.** Confirm the actual standard, approved plan, classification and review authority. Tie your component's behavior and tests to applicable requirements, document deviations, and explain the evidence you personally produced. [Safety and quality answer](../07-mock-interview/cyient-interview.md#q-how-would-you-work-on-a-safety-sensitive-or-regulated-product)

**Q. What is the difference between RFI and RFQ?**

**A.** An RFI typically asks about capabilities or fit. An RFQ requests a quote for a defined scope. Provide a technical fit-and-gap assessment, assumptions, verification needs, and unresolved risks to the accountable owner. [RFI and RFQ example](../07-mock-interview/cyient-interview.md#q-how-would-you-support-an-rfi-or-rfq)

## Important scenario Q&A

**Q. How would you wireframe a disconnected instrument with cached readings?**

**A.** Label readings stale and show last sample age. Keep recovery visible and disable unavailable actions. Test the disconnected flow with keyboard input.

**Q. How do you start a measurement dashboard system design?**

**A.** Ask about sample rate, precision, supported devices, offline operation, latency, alarm handling and operator permissions. Then draw acquisition, edge service and browser boundaries.

**Q. How do you defend same-origin deployment?**

**A.** Serving the dashboard and API from one origin simplifies browser integration and session handling. Consider whether UI and firmware release cycles need to be independent before coupling their deployment.

**Q. What scenario demonstrates senior frontend ownership?**

**A.** Explain a measurable UI or reliability issue you personally diagnosed. Walk through evidence, decision, trade-off, rollout and verified result.

**Q. How do you discuss limited Yocto experience?**

**A.** State what you have actually built or tested. Explain the package-to-image flow and how you would verify service startup and target compatibility. Ask which team owns the native service and board metadata.
