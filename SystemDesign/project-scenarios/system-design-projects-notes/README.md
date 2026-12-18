# System Design Project Interview Coach

Turn architecture answers into defensible choices with workload assumptions, failure handling and verification. Choose a practice project below and work through **one part at a time**.

[Last-minute topic revision](../../000-last-moment/) · [Original AI Engineer coaching format](../../../Ai-engineer/project-scenarios/ai-projects-notes/README.md)

## Interview goals and honesty rule

Explain the problem in one minute, draw the architecture from memory, and defend each choice against a credible alternative. For a failure, explain the symptom, diagnosis, fix, verification, and trade-off. End with what you would improve next.

These are **practice scenarios**. Example workloads, targets and before-and-after figures are assumptions or illustrations. Replace them with your own measurements after building. Label a simulated failure as a lab reproduction. In an interview, identify the work you actually completed.

## The three projects

### Project A · Reliable notification platform

Design durable messages and delivery attempts for recipients who may be offline.

**Illustrative numbers.** Example workload · 100 notifications/s and 24 hours of retry retention.

**Troubleshooting prompt.** A delivery worker crashes after sending a notification and before saving its result. How would you handle the ambiguous outcome and measure duplicate sends?

### Project B · Real-time operations dashboard

Design acquisition, event ordering, chart cadence and safe operator commands.

**Illustrative numbers.** Example workload · 200 source events/s and 10 visual updates/s.

**Troubleshooting prompt.** A dashboard is responsive at normal traffic but lags during bursts. Where would you apply buffers, backpressure or downsampling, and how would you preserve important events?

### Project C · Multi-tenant document workflow

Design access-scoped uploads, processing jobs and a recoverable review workflow.

**Illustrative numbers.** Example workload · 10K tenants and up to 5K jobs/day.

**Troubleshooting prompt.** Retries leave a document stuck between review states. How would you enforce valid transitions and verify that replay preserves the tenant and processing history?

## 25-part learning path

Use this sequence for each project. Start with Part 01 and continue on `next`. Use `part [N]` to jump to a topic in the selected project.

1. Business problem
2. Requirements, scope and acceptance criteria
3. Scale, capacity and baseline measurements
4. High-level architecture and data flow
5. Technology choices, alternatives and trade-offs
6. Service boundaries
7. Data model and access patterns
8. Consistency requirements
9. API and event contracts
10. Queues and backpressure
11. Idempotent side effects
12. Caches and invalidation
13. State recovery
14. Authorization and tenant isolation
15. Dependency failure isolation
16. Simulation and load tests
17. SLIs, traces and diagnosis
18. Capacity, cost and bottlenecks
19. Rollout and continuity planning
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
5. **Diagram and build artifact.** Use an ASCII diagram. When the part involves implementation, provide a runnable or testable example in Pseudocode, diagrams, or a focused runnable prototype, with checks and relevant error handling. For planning parts, provide a concrete acceptance test or decision artifact.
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
system-design-projects-notes/
├── project-a-notification-platform/
│   └── code/
├── project-b-realtime-dashboard/
│   └── code/
├── project-c-document-workflow/
│   └── code/
└── common/
```

## Start

- Project A · Reliable notification platform
- Project B · Real-time operations dashboard
- Project C · Multi-tenant document workflow

Use `start project a` to begin, or choose `start project b` or `start project c`.
