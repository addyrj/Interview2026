# Cyient interview preparation

Use these questions to rehearse for the embedded development, testing, and technical leadership responsibilities in the material you shared. The reported questions are practice prompts. The board, product, qualification criteria, and applicable standards depend on the actual project.

## Five reported interview questions

| Question | Where to study it | What to include in your answer |
| --- | --- | --- |
| Can you describe projects or experiences you have had working with Linux? | [Linux experience and worked example](../01-embedded-linux/notes.md#describe-your-linux-project-experience) | Your actual role, the environment, one decision or failure you owned, and evidence of the result |
| What is Android? | [Android platform and debugging](../../React-native/01-basics/android-platform.md) | AOSP, kernel, HAL, Android Runtime, framework, apps, and the difference between an APK and an AAB |
| What is testing? | [Testing and validation](../06-debugging-and-release/notes.md#testing-and-validation-on-the-target) | Expected behavior, repeatable cases, failure evidence, and unit, integration, system, and qualification scope |
| What is an interface? | [Interface contracts and test doubles](../03-native-integration/notes.md#what-is-an-interface) | Inputs, outputs, errors, timing, ownership, and how to prove two implementations meet the same contract |
| How do you debug an OData service? | [OData debugging walkthrough](../../Node-nest-js/07-api-design/odata-debugging.md) | Reproduce the request, check metadata, isolate query options, correlate server logs, and add a regression test |

## Q. How do you turn a product need into high-level and low-level software requirements?

**Answer.** A high-level requirement states the behavior the software must provide. A low-level requirement refines it into implementable, testable rules. Write one observable behavior per requirement and specify triggers, constraints, limits, expected results, and verification. Link both levels back to the product need. When a design changes, review the effect on its requirements, interfaces, and tests. [NASA Software Engineering Handbook on bidirectional traceability](https://swehb.nasa.gov/spaces/SWEHBVC/pages/50888903/SWE-052%2B-%2BBidirectional%2BTraceability)

**Illustrative measurement example.** The operator needs to tell whether a pressure reading is current. The times below are exercise assumptions for a connected system under agreed load. The product team should define them for the real target, along with separate behavior for a disconnected stream.

| ID | Parent | Requirement | Verification |
| --- | --- | --- | --- |
| HLR-01 | Operator freshness need | The dashboard shall show a stale status within 500 ms after the age of the last accepted reading reaches 2 s. | TC-01 · Withhold samples and observe the dashboard on the intended target |
| LLR-01 | HLR-01 | The service shall calculate freshness from the monotonic time at which it last accepted a valid sample. Invalid frames shall leave that time unchanged. | TC-02 · Inject a valid frame followed by invalid frames using a fixture clock |
| LLR-02 | HLR-01 | While no new valid sample arrives, the service shall publish stale status within 200 ms of reaching the 2 s threshold. | TC-03 · Advance fixture time through the threshold and measure the status event |
| LLR-03 | HLR-01 | The streaming path shall deliver the published stale status to the connected dashboard within 100 ms under the agreed test conditions. | TC-04 · Compare service publish time and browser receipt time using a synchronized test clock or shared harness |
| LLR-04 | HLR-01 | On receiving stale status, the dashboard shall label the last reading as stale within 200 ms under the agreed test conditions. | TC-05 · Inject stale status and measure the rendered result on the target |

**Follow-up.** What happens before the first valid sample? Define that state explicitly, for example *waiting for data*. A genuine zero, a stale value, and an unavailable reading each have distinct meaning.

## Q. What goes in a software development process document?

**Answer.** Describe how the team takes a change from requirement through release. Define responsibilities, required inputs and outputs, and approval or evidence expectations at each step.

- **Plan:** name the source of truth for requirements, traceability, risk decisions, and issue tracking.
- **Implement:** define branching, reviews, coding rules, and where board-specific configuration lives.
- **Build and integrate:** pin the toolchain and dependency revisions, identify target board revisions, and record artifact IDs and hashes where required.
- **Test and release:** define entry and exit criteria, test evidence, defect and deviation handling, reviewers, and released baselines.
- **Maintain:** define ownership for changes to the process and record approved exceptions with scope and expiry.

**What to say in an interview.** Explain which process documents you actually wrote or maintained. Use a real example such as a board bring-up checklist, a CI release runbook, or a review checklist, and describe how it prevented a problem.

## Q. How do you build and integrate software on a target board?

**Answer.** Identify board revision, processor, bootloader and software baseline. Build with the approved compiler or SDK and save the configuration and artifact identifier. Deploy to a designated test board, capture boot and service or firmware logs, and smoke-test real interfaces before running broader integration cases. Compare the running build identifier with the expected artifact. If a failure is specific to the board, record the revisions, connected peripherals, power state, configuration, and reproducible steps.

**Worked scenario.** A measurement decoder passes host tests and the device shows an incorrect negative value. Capture a known fixture at the device boundary. Compare raw bytes, byte order, signed interpretation, scaling and units from device to API to UI. Add the exact frame to host regression tests and confirm it on the target.

## Q. What is a compliance matrix, and how do you use it?

**Answer.** It records which project requirements or applicable clauses are satisfied, how they are verified, and where the evidence lives. Keep the requirement-to-test links bidirectional so reviewers can find missing coverage and orphaned tests. For each row, record source or clause, applicability, requirement ID, verification method, procedure ID, target build, result, and evidence or open deviation. Projects may use separate traceability and compliance matrices. The table below is a combined practice example and its results are illustrative.

| Source | Requirement | Method and case | Evidence to keep | Example status |
| --- | --- | --- | --- | --- |
| Product freshness need | HLR-01 | Target integration test TC-01 | Timestamped input events, rendered stale time, build and board revision | Pending |
| HLR-01 | LLR-01 | Unit test TC-02 | Fixture clock, invalid-frame input, test log | Pass on host fixture |
| HLR-01 | LLR-02 | Integration test TC-03 | Service event log, timing observations and configuration | Pending target run |
| HLR-01 | LLR-03 | Streaming integration test TC-04 | Correlated publish and receipt timestamps | Pending target run |
| HLR-01 | LLR-04 | UI test TC-05 | Captured event and render timing, browser and build | Pending |

**Follow-up.** A required test failed the day before release. Record the failure with reproducible evidence, identify affected requirements and the risk, and follow the project's approval path. Re-run the affected and related tests after correction. Record any authorized deviation explicitly and keep the failing evidence available.

## Q. How do you lead requirements analysis and mentor junior engineers?

**Answer.** Ask product and systems teams to define the operator outcome and acceptance conditions. Work with hardware on electrical and timing assumptions, with software on interface and error contracts, and with test on observable evidence. Document unresolved decisions with an owner and due date. Break work into deliverables with clear review points. Pair with junior engineers on an initial vertical slice, review their reasoning and tests, then give them ownership of a bounded follow-up.

**Interview answer pattern.** Name the disagreement, your responsibility, the decision you helped reach, and the evidence that showed the teams could proceed. If you coordinated peers or mentored colleagues, describe that scope accurately.

## Q. How would you work on a safety-sensitive or regulated product?

**Answer.** Confirm the applicable standard, approved development plan, safety classification, and review authority with systems, safety, and quality. Identify the requirements and evidence that apply to your component. Follow the required review and change-control process, define fault and safe-state behavior with the responsible engineers, and keep the released baseline traceable to evidence. Explain the role you actually performed, such as implementing a fault response or executing a test procedure.

## Q. How would you support an RFI or RFQ?

**Answer.** An RFI typically gathers information about capability and fit. An RFQ requests a quote for a defined scope. For technical input, map each requested feature to existing capability, a proposed change, or an open question. Record assumptions, interfaces, target variants, expected deliverables, and verification obligations. Escalate uncertain effort, standards, or schedule commitments to the accountable owner before responding.

**Example.** If the customer requests a measurement refresh rate without defining network conditions or client count, ask for those details and propose a representative load test. Record the gap alongside any impact on estimates and acceptance criteria.

## Q. What should a requirement handoff include?

**Answer.** Share the approved requirement IDs and revision, interface contract and sample data, acceptance cases, owners, and known open issues. Walk through the effect of change requests across firmware, service, UI, and QA. Close the loop with the updated baseline and verification evidence so teams are building and testing the same behavior.
