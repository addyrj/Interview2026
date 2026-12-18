# React Native Project Interview Coach

Build Android and iOS flows that remain usable through navigation, offline operation and release changes. Choose a practice project below and work through **one part at a time**.

For the React Native plus Python/PostgreSQL JD, open the [complete offline field checklist project](project-a-field-checklist/README.md). It includes 25 sections, a backend and mobile reference implementation, AWS deployment design, and an interview bank. [Last-minute project questions](../../000-last-moment/project-scenarios-question-and-answer.md)

[Last-minute topic revision](../../000-last-moment/) · [Original AI Engineer coaching format](../../../Ai-engineer/project-scenarios/ai-projects-notes/README.md)

## Interview goals and honesty rule

Explain the problem in one minute, draw the architecture from memory, and defend each choice against a credible alternative. For a failure, explain the symptom, diagnosis, fix, verification, and trade-off. End with what you would improve next.

These are **practice scenarios**. Example workloads, targets and before-and-after figures are assumptions or illustrations. Replace them with your own measurements after building. Label a simulated failure as a lab reproduction. In an interview, identify the work you actually completed.

## The three projects

### Project A · Offline field checklist

Store draft device inspections locally, sync with operation IDs and make conflict handling understandable.

**Illustrative numbers.** Example fixture · 10 offline edits and a restart before sync.

**Troubleshooting prompt.** A user edits a draft offline, restarts the app and syncs twice. How would you detect replay and present a conflict when server state has changed?

### Project B · Mobile device alert viewer

Show live readings, status and notification navigation with accessible states and reconnect behavior.

**Illustrative numbers.** Example fixtures · 3 connection transitions and 2 deep-link entry paths.

**Troubleshooting prompt.** A notification opens the wrong page on a cold start. How would you verify the deep link, navigation readiness, account scope and warm-start behavior?

### Project C · Resilient mobile release

Rehearse an app build with local fixtures, symbolicated failure diagnosis, version tracking and a compatible update rollback.

**Illustrative numbers.** Example test matrix · 2 runtime configurations and 1 rejected incompatible update.

**Troubleshooting prompt.** An update works on one installed binary but fails on another. How would you identify the runtime mismatch and verify recovery on both versions?

## 25-part learning path

Use this sequence for each project. Start with Part 01 and continue on `next`. Use `part [N]` to jump to a topic in the selected project.

1. Business problem
2. Requirements, scope and acceptance criteria
3. Scale, capacity and baseline measurements
4. High-level architecture and data flow
5. Technology choices, alternatives and trade-offs
6. Navigation and deep links
7. State ownership
8. Local storage and drafts
9. Permissions and platform behavior
10. Offline operation IDs
11. Conflict and retry rules
12. Notifications and lifecycle
13. Lists and image performance
14. Accessibility and layout
15. Update compatibility
16. Device and release tests
17. Crash and interaction evidence
18. Battery and memory budgets
19. Account isolation and recovery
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
5. **Diagram and build artifact.** Use an ASCII diagram. When the part involves implementation, provide a runnable or testable example in TypeScript or React Native, with checks and relevant error handling. For planning parts, provide a concrete acceptance test or decision artifact.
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
mobile-projects-notes/
├── project-a-field-checklist/
│   ├── README.md
│   └── code/
├── project-b-live-alerts/
│   └── code/
├── project-c-mobile-release/
│   └── code/
└── common/
```

## Start

- Project A · Offline field checklist
- Project B · Mobile device alert viewer
- Project C · Resilient mobile release

Use `start project a` to begin, or choose `start project b` or `start project c`.
