# Testing Q&A

## Important scenario Q&A

**Q. An integration suite passes independently but fails in parallel. What is shared?**

**A.** Look for shared database rows, ports, clocks or globals. Isolate fixture state per worker and rerun with different schedules.

## [208. Testing in Node.js — Why Important](../09-testing/208-testing-in-nodejs-why-important.md)

**Q1. What's the difference between unit tests, integration tests, and end-to-end (e2e) tests?**

**A.** Unit tests** verify a single function/module in isolation, mocking out its dependencies — fast, numerous, precise about WHERE a bug is. **Integration tests** verify multiple modules/components work together correctly (e.g., a route handler + real database) — slower, fewer, catch issues at the boundaries between units. **E2E tests** verify the entire running application behaves correctly from a user's perspective (often via real HTTP requests or browser automation) — slowest, fewest, but give the highest confidence the whole system actually works together.

**Q2. Why is automated testing considered essential for refactoring code safely?**

**A.** Refactoring changes HOW code is structured without changing WHAT it does (its external behavior). A comprehensive test suite verifies that external behavior stays identical before and after the refactor — without tests, you have no fast, reliable way to confirm you didn't accidentally break something, which discourages teams from improving code quality over time (technical debt accumulates because "it's too risky to touch").

**Q3. What is a "regression" and how does testing prevent it?**

**A.** A regression is a bug introduced by a change that breaks previously-working functionality, often in a part of the codebase seemingly unrelated to the change being made. Automated tests catch regressions immediately — if your test suite covers the previously-working behavior and a new change breaks it, the relevant test fails right away (ideally in CI, before the change is even merged), instead of a human discovering it weeks later in production.

**Q4. What's the "test pyramid" and why is it shaped that way?**

**A.** It's a guideline for the RELATIVE proportion of test types: many fast, cheap unit tests at the base; fewer, slower integration tests in the middle; very few, slowest end-to-end tests at the top. The shape reflects a cost/speed/confidence tradeoff — unit tests are cheap and fast to write/run (good for covering many edge cases quickly), while e2e tests are expensive, slow, and brittle (good for a smaller number of critical, full-system confidence checks) — over-investing in e2e tests at the expense of unit tests leads to slow, flaky test suites.

**Q5. Why shouldn't code coverage percentage alone be used to judge test quality?**

**A.** Coverage only measures whether a line of code EXECUTED during some test — it says nothing about whether the test made the RIGHT assertions, covered the RIGHT edge cases, or would actually catch a real bug if one were introduced. A test suite with 100% coverage can still have zero meaningful assertions, while a suite with 70% coverage that deliberately targets the riskiest business logic (like financial calculations) can provide far more real protection against bugs.

**Q. Tricky interview question**

**Question:** Your team has 100% code coverage (every line of code is executed by some test) but a critical bug still reached production. How is that possible?

**A.** Code coverage measures whether a line of code RAN during tests — it says nothing about whether the test actually asserted the CORRECT behavior for every meaningful input.** For example, a test might call `calculateFinalBalance(100, [{type:'debit', amount:200}])` (executing the "throw" line, achieving 100% coverage of that branch) but never actually assert WHAT error message or behavior should occur — or worse, the test might call the function and simply not check the return value at all, trivially achieving coverage with zero real verification. Coverage is a USEFUL signal (it tells you what code is completely UNTESTED) but a poor PROXY for test quality — interviewers use this question to check whether a candidate understands that coverage percentage and actual correctness-testing rigor are two different things.

## [209. Unit Testing (Jest)](../09-testing/209-unit-testing-jest.md)

**Q1. What's the difference between `test()` and `it()` in Jest?**

**A.** They are exact aliases — `it()` is provided for BDD-style readability (`it('should return true', ...)` reads like a sentence). Functionally identical, pick one convention per project for consistency.

**Q2. What is the difference between `toBe()` and `toEqual()`?**

**A.** `toBe()` uses `Object.is()` — strict reference/primitive equality (fails for two different objects with same content). `toEqual()` does deep recursive value equality on objects/arrays, ignoring reference. Use `toBe()` for primitives (numbers, strings), `toEqual()` for objects/arrays.

**Q3. What is a mock function (`jest.fn()`) and why use it?**

**A.** A mock function replaces a real dependency (like a payment gateway or DB call) with a fake, controllable version. It records calls (`toHaveBeenCalledWith`), lets you set return values (`mockResolvedValue`, `mockReturnValue`), and avoids real side effects (no actual payment charged, no real DB write) — making tests fast, deterministic, and isolated.

**Q4. What does code coverage mean and does 100% coverage guarantee no bugs?**

**A.** Coverage measures the percentage of lines/branches/functions executed by tests. No — 100% coverage only means every line RAN during tests, not that every input/edge case or logical combination was correctly asserted. A test can execute a line without actually checking its output, giving false confidence.

**Q5. How do you test a function that depends on `Date.now()` or `Math.random()`?**

**A.** Mock them. `jest.spyOn(Date, 'now').mockReturnValue(1700000000000)` or `jest.useFakeTimers().setSystemTime(new Date('2024-01-01'))`. For randomness: `jest.spyOn(Math, 'random').mockReturnValue(0.5)`. This makes non-deterministic functions produce deterministic, testable output.

**Q. Tricky interview question**

```javascript
test('async test without await', () => {
  setTimeout(() => {
    expect(true).toBe(false); // this never gets checked!
  }, 100);
});
console.log('Does this test fail?');
```

**A.** No, this test passes (incorrectly)!** Jest doesn't know to wait for the `setTimeout` callback — the `test()` function returns synchronously before the callback runs, so Jest marks it as passed. This is a classic Jest trap: you must either `return` a Promise, use `async/await`, or use the `done` callback parameter (`test('name', done => { ...; done(); })`) so Jest knows to wait. Forgetting this gives false-positive passing tests that hide real bugs.

## [210. Integration Testing](../09-testing/210-integration-testing.md)

**Q1. What is the main difference between unit and integration tests?**

**A.** Unit tests isolate ONE function/module and mock all dependencies — fast, no real I/O. Integration tests exercise multiple real components together (route → service → real test DB) with minimal mocking — slower, but catch wiring/contract bugs between modules that unit tests can't see.

**Q2. Why use a separate test database instead of mocking the DB entirely?**

**A.** Mocking the DB only tests "did my code call the DB function with X args" — it can't catch real SQL errors, constraint violations, wrong column names, or transaction behavior. A real (disposable) test DB catches actual persistence bugs, at the cost of being slower than pure mocks.

**Q3. What's a good strategy for test database setup in CI?**

**A.** Use `docker-compose` to spin up a real Postgres/MySQL container in the CI pipeline, run migrations against it, then run integration tests. Alternatively use lightweight in-memory options like `mongodb-memory-server` or SQLite file DB for faster, no-Docker-needed tests, when the production DB behavior differences don't matter much.

**Q4. How do you prevent integration tests from being slow and flaky?**

**A.** (1) Use `beforeEach`/`afterEach` to reset state — never depend on test execution order. (2) Use transactions that are rolled back after each test instead of full table truncation, for speed. (3) Mock only truly external/unreliable systems (3rd-party APIs, email/SMS) — never mock your own DB in an integration test. (4) Run integration tests in parallel-safe isolated schemas/DBs when using CI parallelization.

**Q5. Should integration tests mock external payment gateways like Razorpay?**

**A.** Yes — always mock genuinely external 3rd-party services in integration tests (payment gateways, SMS/email providers, other microservices you don't own). You want to test YOUR system's wiring reliably and fast, without network flakiness, real charges, or rate limits. Use the gateway's official test/sandbox mode if available, or mock the HTTP call with recorded responses (e.g., `nock`).

**Q. Tricky interview question**

```javascript
describe('Suite A', () => {
  test('creates order #1', async () => {
    await createOrder('u1', 100);
    expect((await getOrderCount())).toBe(1);
  });
});
describe('Suite B', () => {
  test('creates order #2', async () => {
    await createOrder('u2', 200);
    expect((await getOrderCount())).toBe(1); // ❓ passes or fails?
  });
});
```

**A.** It depends on test isolation, and usually this FAILS or is flaky.** If both suites share the same underlying test database without `beforeEach`/`afterEach` cleanup, Suite B's assertion of count `1` actually sees `2` orders (the one from Suite A persisted). Jest runs test files in separate processes by default (so separate in-memory state per FILE), but tests WITHIN the same file/describe share database state unless explicitly reset. This is exactly why integration tests must reset DB state between every test — order of execution should never affect the result.

## [211. API Testing (Supertest)](../09-testing/211-api-testing-supertest.md)

**Q1. Does Supertest actually start a real network server?**

**A.** Yes, internally — it calls `app.listen(0)` (port 0 = random free port) under the hood when you call `request(app)`, sends the real HTTP request over localhost, then closes that ephemeral server. This is why it exercises the FULL middleware/routing stack realistically, unlike calling the handler function directly with fake req/res.

**Q2. How do you test file uploads with Supertest?**

**A.** Use `.attach(fieldName, filePathOrBuffer)`: `request(app).post('/upload').attach('file', './test-fixtures/sample.jpg')`. Combine with `.field()` for additional form fields alongside the file in a multipart request.

**Q3. How do you test routes that require authentication in every test without repeating login logic?**

**A.** Extract a helper: `async function authenticatedRequest(method, path) { const token = await getTestToken(); return request(app)[method](path).set('Authorization', \`Bearer ${token}\`); }`. Or use a `beforeAll` to log in once and reuse the token/cookie across tests in that suite.

**Q4. What's the difference between asserting with `.expect()` (Supertest's) vs Jest's `expect()`?**

**A.** Supertest's `.expect(200)` is chained onto the request and throws if the response doesn't match — useful for quick one-liners, and multiple `.expect()` calls can chain. Jest's `expect(res.status).toBe(200)` is more flexible for complex assertions (custom matchers, `toMatchObject`, deep equality) and better error messages. Many projects mix both — use Supertest's `.expect()` for simple status/header checks and Jest's `expect()` on `res.body` for business logic assertions.

**Q5. How should test data/state be isolated between API tests?**

**A.** Reset in-memory state or truncate test DB tables in `beforeEach`. For a real DB, wrap each test in a transaction that's rolled back afterward (`BEGIN` → test → `ROLLBACK`), which is fast and guarantees true isolation without needing to rebuild schema or re-seed every test.

**Q. Tricky interview question**

```javascript
test('two requests in one test', async () => {
  const res1 = await request(app).post('/todos').send({ title: 'A' });
  const res2 = await request(app).post('/todos').send({ title: 'B' });

  const getRes = await request(app).get('/todos');
  console.log(getRes.body.length); // ❓ what does this print if run AFTER the earlier test file's tests?
});
```

**A.** It prints **2** within this test (both POSTs ran before GET, in the same in-memory `todos` array) — BUT if `resetTodos()` isn't called in `beforeEach`, the count would accumulate ACROSS tests in the same file too, since Supertest doesn't reset your app's in-memory state — only HTTP transport is ephemeral, the underlying app module (and any in-memory arrays/singletons) persists across requests within the same test file unless you explicitly reset it. This is why `beforeEach(() => resetTodos())` is essential even with Supertest.

## [212. Mocking in Tests](../09-testing/212-mocking-in-tests.md)

**Q1. What's the difference between `jest.fn()`, `jest.spyOn()`, and `jest.mock()`?**

**A.** `jest.fn()` creates a brand-new standalone mock function. `jest.spyOn(obj, 'method')` wraps an EXISTING method on an object, letting you track calls and optionally override behavior while still being able to `.mockRestore()` the original. `jest.mock('./module')` auto-mocks an entire module at the import level, replacing all its exports with mock functions.

**Q2. What's the difference between `mockReturnValue` and `mockResolvedValue`?**

**A.** `mockReturnValue(x)` makes the mock return `x` synchronously. `mockResolvedValue(x)` makes the mock return a Promise that resolves to `x` — shorthand for `mockReturnValue(Promise.resolve(x))`. Use `mockResolvedValue`/`mockRejectedValue` for mocking async functions.

**Q3. Why should you avoid mocking the function/module you're actually testing?**

**A.** If you mock the exact unit under test, the test only verifies that the mock was called — it exercises zero real logic. The point of mocking is to isolate the unit under test by faking its EXTERNAL dependencies (DB, network, time), not to fake the unit itself.

**Q4. How do you mock a class instance method with Jest?**

**A.** Either `jest.mock('./ClassModule')` and configure `MockedClass.mockImplementation(() => ({ method: jest.fn() }))`, or use `jest.spyOn(ClassModule.prototype, 'method').mockReturnValue(...)` to mock just one method while keeping the rest of the class real.

**Q5. What is "test double" and how many kinds exist?**

**A.** "Test double" is the general term for any fake object used in tests, replacing a real dependency. Common kinds: **Mock** (records calls, allows assertions on interaction), **Stub** (returns canned responses, no call-assertion focus), **Spy** (wraps real implementation, records calls), **Fake** (a working lightweight implementation, e.g. in-memory DB), **Dummy** (placeholder object passed but never actually used).

**Q. Tricky interview question**

```javascript
const mockFn = jest.fn().mockReturnValueOnce('first').mockReturnValueOnce('second');
console.log(mockFn()); // ❓
console.log(mockFn()); // ❓
console.log(mockFn()); // ❓
```

**A.** Prints `"first"`, then `"second"`, then `undefined`. `mockReturnValueOnce()` queues up one-time return values consumed in order on successive calls; once the queue is exhausted, the mock falls back to its default `mockReturnValue()` (if set) or `undefined`. This is extremely useful for testing retry logic — e.g., mock the first two calls to fail and the third to succeed, verifying a retry mechanism works correctly.

## [213. Test Coverage](../09-testing/213-test-coverage.md)

**Q1. What are the 4 coverage metrics Jest reports?**

**A.** Statements** (% of executable statements run), **Branches** (% of if/else, ternary, `&&`/`||` paths taken), **Functions** (% of functions called at least once), **Lines** (% of lines executed — similar to statements but line-based, not statement-based).

**Q2. Does 100% coverage mean the code has no bugs?**

**A.** No. Coverage only measures that code RAN during tests — it says nothing about whether the test actually asserted the CORRECT expected output. A test with no `expect()` or a weak assertion can still count toward 100% coverage while verifying nothing meaningful. Coverage is a floor for "untested code," not a ceiling for "bug-free code."

**Q3. How do you exclude certain files from coverage calculation?**

**A.** Use `collectCoverageFrom` with negation patterns (`!src/config/**`) in Jest config, or inline comments like `/* istanbul ignore next */` to skip a specific block (used sparingly, e.g. for genuinely unreachable defensive code).

**Q4. What coverage threshold is considered "good" in production teams?**

**A.** There's no universal number, but 70-85% for most application code is common and pragmatic; critical paths (payments, auth, security) often target 90%+. Chasing 100% everywhere has diminishing returns and can encourage shallow, assertion-less tests just to hit the number.

**Q5. How does Jest actually measure coverage under the hood?**

**A.** Jest uses Istanbul (via `babel-plugin-istanbul` or native V8 coverage with `--coverage-provider=v8`) to instrument the code — inserting counters at each statement/branch/function during a build step before running tests. As tests execute, these counters increment; after all tests finish, Jest aggregates counter data into the coverage report.

**Q. Tricky interview question**

```javascript
function isEligible(age, hasLicense) {
  return age >= 18 && hasLicense;
}
// Test suite has exactly ONE test:
test('eligible when 18+ and has license', () => {
  expect(isEligible(20, true)).toBe(true);
});
// ❓ What will line coverage show for this function? 100%?
```

**A.** Line coverage shows 100%** (the single `return` statement executed), but **branch coverage is only 50%**. The `&&` operator short-circuits — this test never exercises the case where `age >= 18` is false, or where it's true but `hasLicense` is false. A function can have 100% LINE coverage while still having completely untested logical branches — this is exactly why relying only on line coverage is misleading, and branch coverage is the more meaningful metric for conditional logic.

## [214. TDD — Test Driven Development](../09-testing/214-tdd-test-driven-development.md)

**Q1. What are the three steps of the TDD cycle?**

**A.** Red** (write a failing test for new behavior), **Green** (write the minimum code to make it pass), **Refactor** (clean up code/tests while keeping tests green). Repeat for each small increment of functionality.

**Q2. What's the difference between TDD and just writing tests after the code (test-after)?**

**A.** TDD writes the test BEFORE the implementation, so the test defines the requirement and drives the design (forcing testable, decoupled code). Test-after writes tests for code that already exists, which risks tests that just confirm existing behavior (including bugs) rather than validating intended requirements, and is often skipped under time pressure.

**Q3. Does TDD guarantee bug-free code?**

**A.** No. TDD guarantees that every piece of implemented behavior was driven by an explicit test, improving design and coverage — but it doesn't catch bugs in requirements you didn't think to test, or integration issues between well-tested units. It's a design discipline, not a correctness guarantee.

**Q4. What is the "minimum code to pass" principle, and why does it matter?**

**A.** In the Green step, you write ONLY enough code to make the current failing test pass — not extra features you anticipate needing later. This avoids over-engineering and speculative code that no test demands, keeping the codebase lean and ensuring every line of code is justified by an actual test/requirement.

**Q5. How does TDD influence software design even before considering correctness?**

**A.** Writing the test first forces you to think about the function's interface (what are its inputs/outputs, what does calling it look like) from the CALLER's perspective before worrying about internal implementation. This naturally produces decoupled, testable code — functions with clear single responsibilities and minimal hidden dependencies, since hard-to-test designs become obvious friction immediately during the Red step.

**Q. Tricky interview question**

**Q: In TDD, is it acceptable to write a test that already passes without any new code (i.e., skip the RED step)?**

**A.** No — if a test passes immediately without writing new code, something is wrong.** Either the test isn't actually testing new behavior (it's redundant with existing passing tests), or it has a bug that makes it trivially pass (e.g., `expect(true).toBe(true)`, or asserting something unrelated to the actual logic). The RED step is a sanity check that the test is correctly wired to fail in the absence of the feature — skipping it risks tests that give false confidence (they'd "pass" even if the feature were deleted).

## [215. E2E Testing Basics](../09-testing/215-e2e-testing-basics.md)

**Q1. Where does E2E testing sit in the "test pyramid" and why?**

**A.** At the TOP (fewest tests) — E2E tests are slow (seconds per test, real browser + real network), can be flaky (timing, environment), and expensive to maintain (break when UI changes). The pyramid recommends many fast unit tests, a moderate number of integration tests, and only a FEW E2E tests covering the most critical user journeys.

**Q2. What's the difference between Cypress and Playwright?**

**A.** Both are modern E2E browser automation tools. Playwright (by Microsoft) supports multiple browsers (Chromium, Firefox, WebKit) natively, runs faster, and has better multi-tab/multi-context support — good for cross-browser testing. Cypress has a very developer-friendly debugging UI (time-travel snapshots) but historically had more limitations with multi-tab scenarios and cross-origin testing (improved in recent versions). Both are valid; Playwright is increasingly preferred for backend-heavy Node teams.

**Q3. How do you handle test data for E2E tests (e.g., needing a logged-in user)?**

**A.** Options: (1) Seed a dedicated test user/data via an API call or DB seed script before tests run. (2) Use unique, generated test data per run (e.g., `test-${Date.now()}@example.com`) to avoid collisions in parallel runs. (3) Reset/clean the test environment's data periodically. Never reuse the same static test account across parallel CI runs without isolation — it causes race conditions.

**Q4. Why avoid using `sleep()`/fixed waits in E2E tests?**

**A.** Fixed waits (`await sleep(2000)`) are unreliable — too short causes flaky failures when the real operation takes longer (e.g., slow network), too long wastes CI time on every run. Use dynamic waits tied to actual conditions: `page.waitForSelector()`, `page.waitForURL()`, `page.waitForResponse()` — these wait exactly as long as needed and no longer.

**Q5. Should E2E tests mock the payment gateway?**

**A.** It depends on the goal. For testing the FULL real integration (including the 3rd-party's behavior), use the gateway's official SANDBOX/test mode with documented test card numbers — this is still realistic without real money. For testing YOUR app's handling of edge cases (gateway timeout, specific error codes) that are hard to trigger via sandbox, you may stub the gateway response at the network level. Most E2E suites use sandbox mode for the "happy path" journey and leave deep error-case testing to integration tests with mocks.

**Q. Tricky interview question**

**Q: An E2E test passes locally but fails intermittently in CI. What are the most likely causes?**

**A.** Most common causes: (1) **Timing/race conditions** — the test clicks a button before an async API call finishes; fix with proper `waitFor`/`waitForURL` instead of fixed `sleep()`. (2) **Shared test data collisions** — parallel CI runs or leftover data from a previous run causing unique-constraint failures (e.g., duplicate email). (3) **Environment differences** — CI runs headless with different viewport/timing than local headed browser. (4) **External dependency flakiness** — a 3rd-party sandbox API (payment gateway) being slow/down. The fix is almost always: use explicit waits tied to real conditions (not fixed delays), isolate test data per run (unique emails/IDs), and mock genuinely external dependencies where full E2E realism isn't the point of that specific test.
