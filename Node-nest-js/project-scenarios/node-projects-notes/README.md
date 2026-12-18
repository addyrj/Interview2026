# Node.js and NestJS Project Interview Coach

Defend service contracts, async work and safe rollout with concrete runtime evidence. Choose a practice project below and work through **one part at a time**.

[Last-minute topic revision](../../000-last-moment/) · [Original AI Engineer coaching format](../../../Ai-engineer/project-scenarios/ai-projects-notes/README.md)

## Interview goals and honesty rule

Explain the problem in one minute, draw the architecture from memory, and defend each choice against a credible alternative. For a failure, explain the symptom, diagnosis, fix, verification, and trade-off. End with what you would improve next.

These are **practice scenarios**. Example workloads, targets and before-and-after figures are assumptions or illustrations. Replace them with your own measurements after building. Label a simulated failure as a lab reproduction. In an interview, identify the work you actually completed.

## The three projects

### Project A · Order and inventory API

Build a validated API with scoped access, atomic reservations and predictable error contracts.

**Illustrative numbers.** Example targets · 50 requests/s and zero duplicated reservations in a retry test.

**Troubleshooting prompt.** A client retries an order after a gateway timeout. How would you map the request to its original outcome and verify that stock was reserved once?

### Project B · Streaming export service

Export authorized reports with backpressure, cancellation and resource cleanup.

**Illustrative numbers.** Example fixture · 100K rows and a 64 MB memory budget for the exercise.

**Troubleshooting prompt.** Memory rises when report downloads are slow or clients disconnect. How would you verify backpressure and cursor cleanup under both conditions?

### Project C · NestJS jobs and notification service

Separate HTTP, business and worker lifecycles, then test retries and graceful termination.

**Illustrative numbers.** Example targets · bounded 10 workers and 30-second drain deadline.

**Troubleshooting prompt.** A worker shuts down during a notification attempt. How would you reconcile acknowledgment, retry and idempotency using the job history?

## 25-part learning path

Use this sequence for each project. Start with Part 01 and continue on `next`. Use `part [N]` to jump to a topic in the selected project.

1. Business problem
2. Requirements, scope and acceptance criteria
3. Scale, capacity and baseline measurements
4. High-level architecture and data flow
5. Technology choices, alternatives and trade-offs
6. Module and dependency boundaries
7. HTTP and response contracts
8. Validation and authorization
9. Database and transaction wiring
10. Events and idempotency
11. Streams and backpressure
12. Queue retries and scheduling
13. Error mapping and timeouts
14. Worker lifecycles
15. Cache and invalidation
16. Unit and integration tests
17. Tracing and heap diagnostics
18. Throughput and memory planning
19. Least privilege and release controls
20. Failure scenarios and recovery
21. Build, integration and delivery
22. Scaling or growing the project
23. Challenges, debugging stories and lessons
24. Two-minute interview pitch and five-minute architecture talk
25. 25-question cross-question bank and next improvements

## Format for each part

1. **Project and part.** Name the project, show the part number, and give the title in English and Hindi.
2. **Interview goal.** State what the answer should demonstrate.
3. **Explanation in English and Hindi.** Cover the same technical idea in plain language and explain why the choice fits the project.
4. **Decision table.** Compare the choice, advantage, alternative, and trade-off.
5. **Diagram and build artifact.** Use an ASCII diagram. When the part involves implementation, provide a runnable or testable example in JavaScript or TypeScript, with checks and relevant error handling. For planning parts, provide a concrete acceptance test or decision artifact.
6. **Numbers to mention.** Use clearly labeled sample measurements and state how to measure real results.
7. **Failure story.** Describe one credible issue, the evidence, the fix, how you verified it, and the cost or trade-off of that fix.
8. **Interview script.** Give a 30-second answer in English and Hindi.
9. **Five cross-questions with model answers.** Include an easy, two intermediate, one hard and one trap question.
10. **Checklist, bilingual three-line summary, and next part.** Check whether you can draw it, justify a choice, give two numbers, and explain one failure.

Use this table during the decision discussion:

| Decision | Why it fits | Advantage | Alternative | Trade-off and when to switch |
| --- | --- | --- | --- | --- |
| [Choice] | [Constraint or evidence] | [Benefit] | [Credible option] | [Cost or limitation] |

## Coaching commands

```text
"start project a"      → Begin Project A Part 01
"start project b"      → Begin Project B Part 01
"start project c"      → Begin Project C Part 01
"next"                 → Next part
"part [N]"             → Jump to part
"mock interview"       → The coach asks and grades your answers
"cross questions"      → Only cross-questions
"2 minute pitch"       → Project intro script
"architecture talk"    → 5-minute architecture
"draw it"              → ASCII architecture
"why this tool"        → Decision table only
"failure stories"      → Challenges + fixes
"numbers"              → Metrics to mention
"hindi only"           → Full Hindi
"build it"             → Step-by-step build guide
"compare projects"     → A vs B vs C
"improve it"           → What I'd improve next
"where am i"           → Progress check
```

Run these commands in the context of this track. `mock interview project a` and `build it project a` select the project explicitly.

## Mock interview mode

Ask one question at a time and wait for the answer. Score correctness, depth and clarity from 1 to 10, then show a model answer and ask one follow-up. After ten questions, summarize strengths, gaps and what to revise. Probe claims about experience and measured outcomes against the evidence supplied.

## Build mode

When asked to `build it`, adapt this seven-day outline to the selected project. Provide the implementation and verification steps for each day, including code where applicable and exact run instructions for the chosen environment.

1. **Day 1.** Define the use case and set up fixtures. Apply the learning-path topics in Part 06.
2. **Day 2.** Build the core path. Apply the learning-path topics in Part 07 and Part 08.
3. **Day 3.** Complete and verify the main workflow. Apply the learning-path topics in Part 09 and Part 10.
4. **Day 4.** Add failure and edge cases, then connect the components under a repeatable integration test.
5. **Day 5.** Measure a baseline and record what changes when you fix one issue.
6. **Day 6.** Check access, compatibility and recovery. Run a representative capacity or stress case where relevant.
7. **Day 7.** Make the project reproducible, document results and rehearse the pitch and one failure story.

## Folder structure

Save each lesson in its project folder as `NN-topic.md` when the lesson is requested. Keep related code in that project's `code/` and reusable decision tables, metrics, and failure examples in `common/`.

```text
node-projects-notes/
├── project-a-order-api/
│   └── code/
├── project-b-stream-export/
│   └── code/
├── project-c-nest-jobs/
│   └── code/
└── common/
```

## Start

- Project A · Order and inventory API
- Project B · Streaming export service
- Project C · NestJS jobs and notification service

Use `start project a` to begin, or choose `start project b` or `start project c`.
