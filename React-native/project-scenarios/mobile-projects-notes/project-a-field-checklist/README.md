# Complete project · Offline field inspection app

[Mobile project coach](../README.md) · [Offline queue implementation](code/outbox.ts) · [FastAPI reference backend](code/main.py) · [PostgreSQL schema](code/schema.sql)

**Stack.** React Native/TypeScript, Expo, AsyncStorage outbox, REST API, Python/FastAPI, PostgreSQL, JWT authentication in the lab, AWS for the intended deployment.

**हिंदी में।** Field engineer mobile पर inspection draft बनाता है। Network गायब होने पर operation स्थानीय queue में रखा जाता है। Network वापस आने पर FastAPI, PostgreSQL में ownership, operation ID और version check करके sync करता है। Cloud पर monitoring और controlled deployment होता है।

This reference exercise covers creation, listing, offline enqueue, conflict retention and safe replay. It includes a PostgreSQL-backed API and a small mobile screen for an authenticated development session. The production architecture described below adds secure session renewal, device testing, richer edit/conflict UX, and cloud deployment.

## 01 · Business problem

Field technicians record inspections in locations with unreliable connectivity. Losing a draft wastes work, and duplicate submission corrupts the inspection history. The app should make pending and confirmed work understandable. An operator should be able to inspect the latest synchronized records.

**हिंदी में।** Field engineer बिना network के draft save और बाद में sync कर पाए।

## 02 · Requirements

Authenticate the user, create and list authorized inspections, save pending operations durably, and sync on demand or via an appropriate reconnect trigger. Return an explicit conflict when a stale change cannot be applied. Example acceptance targets are zero duplicate operations in replay fixtures, zero cross-account records in tests, and an understandable offline state.

**हिंदी में।** Authorized record, durable queue, duplicate safety और conflict behavior acceptance criteria हैं।

## 03 · Capacity and baseline

Assume 1,000 technicians completing 20 inspections/day, or 20,000 writes/day. A reconnect burst of 50 devices × 10 queued writes is 500 operations. With a 2 KiB operation body, the nominal payload is about 1 MB before transport and response overhead. Measure backend write throughput, p95 sync duration and mobile storage/memory on real fixtures.

**हिंदी में।** Daily writes, reconnect burst और payload size से capacity calculate करें।

## 04 · Architecture

```text
Android/iOS (React Native)
    -> screen state + durable per-account outbox
    -> authenticated HTTPS API
    -> FastAPI auth, validation, service transaction
    -> PostgreSQL inspections + operation ledger
    -> confirmed response / version conflict

 AWS deployment design
    public ALB or API Gateway -> private backend compute -> private RDS
                                  |             |
                           CloudWatch logs     S3 attachments (optional)
                            CI/CD deployment + secrets + monitoring
```

**हिंदी में।** React Native से FastAPI, PostgreSQL और AWS ingress तक flow draw करें।

## 05 · Technology decisions

| Choice | Why it fits | Trade-off / alternative |
| --- | --- | --- |
| React Native | Share field screens and TypeScript logic across Android/iOS | Native Kotlin/Swift useful for hardware-specific paths |
| FastAPI | Typed REST contract, Python ecosystem, simple server-side validation | DRF fits a full Django admin/ORM stack |
| PostgreSQL | Transactional uniqueness, optimistic row version, indexed queries | A different storage model needs equivalent invariants |
| AsyncStorage outbox | Compact local queue for the lab | SQLite gives transactional local updates and indexing for a larger offline product |
| AWS ECS/EC2 or Beanstalk with RDS | Long-lived API deployment and managed PostgreSQL | Lambda/API Gateway can fit short stateless requests after evaluating connection/timeout behavior |

**हिंदी में।** Stack choice को team skill, data consistency और device requirements से justify करें।

## 06 · Navigation and deep links

The app uses authenticated screens and a simple checklist. A production link to an inspection should validate the current session and resource ownership before navigation. Test cold start, logout and account change. Keep identity and navigation transitions consistent.

**हिंदी में।** Deep link खोलने से पहले session और resource ownership verify करें।

## 07 · State ownership

React component state owns the draft form. The server owns confirmed inspection state. Durable local storage owns pending operations. At production scale use a query cache for remote reads and a scoped store for user drafts. On logout, remove displayed server data and switch to the verified user's queue only after authentication.

**हिंदी में।** Form state, pending queue और confirmed server state का ownership define करें।

## 08 · Local storage and drafts

The exercise writes an operation into AsyncStorage before showing it as queued. `/me` supplies the verified account identity used to select the outbox. The reference app holds the lab access token in memory. After a restart, sign in again to inspect or replay the stored queue. Implement secure session renewal and an explicit locally locked offline session for product-grade offline startup.

**हिंदी में।** Draft enqueue durably करें। Login से मिली verified identity से सही queue चुनें।

## 09 · Permissions and platform behavior

For the text-only MVP no camera/location permission is needed. Add attachments only with contextual permission handling; validate ownership and file type server-side. Platform-specific layouts and notification behavior need device tests.

**हिंदी में।** Permission जरूरत के समय माँगें। Denial और OS lifecycle test करें।

## 10 · Operation identity and offline replay

Generate a UUID when the user submits a logical change and preserve it on retry. The server operation ledger is unique by authenticated owner and operation ID, with a hash of the submitted request. In one transaction it locks the operation, applies the write and saves the response. A repeated identical request returns the saved response. A reused ID with different data returns a conflict.

हिंदी में। Submission के समय UUID बनता है। Server उसी transaction में operation और result store करता है। Network response छूट जाए तब भी वही UUID replay करके duplicate से बचते हैं।

## 11 · Conflict and retry rules

The client sends `base_version`. Creation is version 0; the first accepted record has version 1. Edits use the last observed version, with a conditional update that increments it. If another device has edited the record, the API returns 409. Fetch the authoritative record, show the differences, and let the user decide how to merge or discard. A resolved edit has a new operation ID. The exercise preserves the queue on conflict.

**हिंदी में।** Base version mismatch होने पर 409 दें। Updated record देखकर user resolution करे।

## 12 · Notifications and lifecycle

When the app resumes, refresh authorized state and attempt queued work within platform limits. A push notification carries only a resource reference and navigational intent. Fetch the data after ownership is checked. Background execution can be limited by the OS, so keep pending work durable.

**हिंदी में।** Resume पर server data refresh करें। Pending operations durable रखें।

## 13 · Lists and performance

Use FlatList with stable keys and a pagination contract when the history grows. Measure render time and memory using release builds. Reduce unnecessary row subscriptions and avoid parsing huge payloads on the interaction path. The reference list endpoint is intentionally small; add bounded pagination before production use.

**हिंदी में।** FlatList, pagination और release build metrics से performance improve करें।

## 14 · Accessibility and design

Expose readable sync status (pending, retry, conflict, synced), accessible labels and clear field errors. Test keyboard, large fonts, touch targets, screen readers and device safe areas. See [mobile UI/UX notes](../../../03-styling/mobile-ui-ux-design-handoff.md).

**हिंदी में।** Loading, error, offline, keyboard और accessibility states real devices पर verify करें।

## 15 · Update compatibility

Version the API and storage schema. Expand the database before deploying a client that needs a new column, then backfill and contract after the compatibility window. Keep old binaries and outbox records usable. Runtime-matched OTA updates can deliver JS/assets; native capability changes need a new binary.

**हिंदी में।** Older binaries और storage schema के लिए compatible migration बनाएँ।

## 16 · Tests

- Unit · validation, outbox serialization, operation replay, retained conflict and account separation.
- API integration · authenticated create/list, missing/expired token, same operation replay, different payload under same ID, stale version and ownership.
- PostgreSQL integration · commit and rollback of the domain write with the ledger, concurrent requests with the same operation ID.
- Mobile E2E · sign in, queue offline, reconnect, restart after a lost acknowledgement, and sign in as a second account.

The Node exercise verifies the outbox against a simulated idempotent server. The API and device scenarios require PostgreSQL, dependency installation and a mobile runtime to execute.

**हिंदी में।** Unit, API, database concurrency और E2E fixtures तैयार करें।

## 17 · Observability

Log request/operation ID, status, duration, build version and error category. Avoid logging access tokens or inspection bodies unnecessarily. Track API errors, p95, DB pool wait, sync retry counts, conflict rate and app crashes. Correlate a mobile work item with a backend request and database outcome.

**हिंदी में।** Operation ID से mobile, API और database traces correlate करें।

## 18 · Battery and memory

Use bounded queue batches, backoff with jitter for transient failures, and pause on persistent authorization or conflict errors. Schedule sync around connectivity and lifecycle. Measure wakeups, queue age and device performance; for larger queues use indexed local storage.

**हिंदी में।** Bounded batches और backoff से battery और memory का खर्च घटाएँ।

## 19 · Authentication and account isolation

The lab validates a signed JWT with an explicit algorithm, issuer, audience and expiration. The client gets verified ownership from `/me`. The production app would use an OIDC provider with system browser Authorization Code + PKCE, secure refresh token storage, single-flight refresh, and backend resource authorization in every query. Avoid shipping database or service credentials in the mobile binary.

**हिंदी में।** Server JWT verify करे और resource access authenticated caller से scope करे।

## 20 · Failure stories with fixes

| Issue | Diagnosis | Fix and verification |
| --- | --- | --- |
| Record duplicated after network loss | Server commit predates missing mobile response | Replay same ID; check single persisted inspection and ledger record |
| Stale draft overwrites another device | Compare base and current version | Conditional update and 409; require explicit conflict resolution |
| Different user sees cached draft | Inspect session scope and storage keys | Derive queue identity from verified session; test sign-out/sign-in |
| Large history stutters | Profile JS render and payload size | Page data and use virtualized list, then compare release metrics |
| API inaccessible after release | Inspect ALB target check, service logs and DB connection | Fix identified layer and replay health and end-to-end smoke test |
| App update cannot read older draft | Check stored schema and runtime | Version local data, migrate safely and rehearse old/new binary compatibility |

**हिंदी में।** Duplicate, stale edit, wrong account और failed release के root cause test करें।

## 21 · Implementation and build

### Run the dependency-free queue exercise

From the project directory, with Node 24 or later:

```bash
node code/outbox-demo.mjs
```

Expect checks for lost acknowledgement/replay, account separation, serialized enqueue and conflict retention. The demonstration uses a simulated server.

### Start PostgreSQL and FastAPI

Use a disposable local PostgreSQL database. Install packages into a virtual environment and initialize the schema from this project directory. Substitute the URL of that database.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn 'psycopg[binary]' PyJWT
export DATABASE_URL='postgresql://LOCAL_USER:LOCAL_PASSWORD@127.0.0.1:5432/field_lab'
export LAB_JWT_SECRET="$(openssl rand -hex 32)"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f code/schema.sql
cd code
python - <<'PY'
import os, time, jwt
print(jwt.encode(
    {"sub": "alice", "iss": "field-checklist-lab", "aud": "field-checklist-api",
     "exp": int(time.time()) + 3600},
    os.environ["LAB_JWT_SECRET"], algorithm="HS256",
))
PY
uvicorn main:app --host 127.0.0.1 --port 8000
```

Copy the locally generated time-limited token into the lab mobile login field. The signing secret stays in the backend environment. To test tenant separation, generate a separate token with subject `bob` using the same fixture issuer and audience.

### Start a mobile development client

From the project directory, create an Expo app and copy the reference files into it:

```bash
lab_dir="$PWD"
npx create-expo-app@latest field-lab --template blank-typescript
cd field-lab
npx expo install @react-native-async-storage/async-storage expo-crypto
cp "$lab_dir/code/App.tsx" "$lab_dir/code/outbox.ts" .
export EXPO_PUBLIC_API_URL=http://127.0.0.1:8000
npx expo start
```

Use the iOS simulator or an Android emulator with `adb reverse tcp:8000 tcp:8000` for the local API address. Use a trusted HTTPS endpoint for the deployed app. Check the active SDK configuration and network settings for the development device. [Expo development guide](https://docs.expo.dev/get-started/start-developing/)

### API verification sequence

Create a new inspection with base version 0. Repeat the same payload and operation ID and expect the identical result. Send a second payload with that ID and expect 409. Create a new edit with version 1, then attempt a different edit with the stale version and expect 409. List as a second authenticated user and verify isolation. Compare persisted rows to operation records.

**हिंदी में।** Local outbox demo, database-backed API और mobile development build चलाकर integration जाँचें।

## 22 · AWS scaling and operations

Choose a private service deployment with a load balancer and RDS PostgreSQL. Configure IAM roles and secret retrieval, security groups allowing only the required app-to-database path, and S3 presigned URLs for optional attachments. Use a bounded pool per process and measure aggregate connections before increasing replicas. Monitor CloudWatch errors, target health, connection usage and storage. A short serverless task is an alternative for suitable stateless operations. Rehearse backup restore and staged rollback.

**हिंदी में।** Private backend, RDS, monitoring और measured connections के साथ AWS scaling plan बनाएँ।

## 23 · CI/CD and challenges

Pipeline stages include TypeScript checks, outbox demo, backend tests against a disposable database, migration compatibility checks, a versioned container build and a staging smoke test. Mobile builds run separately with the intended runtime version and signing. Record measured outcome for the replay and conflict cases above. In production, add the authenticated PKCE flow, local draft schema migration, bounded pagination and review UI before broader release.

**हिंदी में।** CI में type checks, migration, API और device tests जोड़ें। Rollout और rollback rehearse करें।

## 24 · Interview pitch

“I developed a local offline-first checklist example with React Native and a PostgreSQL-backed FastAPI reference service. The key problem is a mobile network interruption after a successful server commit. I persist each operation ID locally and store its outcome with the domain change in a database transaction. Conditional row versions detect concurrent edits, and every query is scoped to the authenticated user. My queue fixture verifies replay, conflict retention and separate accounts. For deployment I would use private RDS, managed API compute, monitored releases and real device testing.”

**हिंदी में।** React Native app में draft locally save होता है। FastAPI JWT verify करके PostgreSQL में user-scoped write और operation result एक transaction में save करता है। Retry से duplicate नहीं बनता और stale edit पर conflict आता है। Production में AWS, secure session और device tests जोड़कर validate करूँगा।

## 25 · 25 interview cross-questions

1. **Why React Native?** Share normal screens and business logic across platforms, with measured native integration boundaries.
2. **Why FastAPI?** Typed REST contracts and Python service ecosystem suit the proposed backend.
3. **Why PostgreSQL?** Atomic ledger and record writes, uniqueness and conditional updates.
4. **Why UUID operations?** A stable identifier survives network failure and restart.
5. **When acknowledge a write?** After the database commits the record and response together.
6. **What if the server commits but the mobile response is lost?** Replay the same operation and return its persisted result.
7. **How detect mismatched payloads?** Compare a stored request fingerprint under the same scoped operation ID.
8. **How resolve concurrent edits?** Conditional base version, conflict response and explicit merge.
9. **Why avoid deleting queued operations on error?** Retain them for authorized resolution or retry.
10. **How isolate local users?** Derive a verified identity, scope local storage and reset visible state on session switches.
11. **How handle 401?** Single-flight refresh in a production client, then retry safe requests or sign in.
12. **Where store refresh tokens?** Protected platform storage using the chosen session policy.
13. **How verify ownership?** Server query includes authenticated owner or policy-scoped resource grant.
14. **Where enforce validation?** Client aids UX; server validates all accepted input.
15. **What do you return for stale version?** A typed 409 response and a workflow for refreshed data.
16. **How manage mobile background?** Persist queue and schedule limited work; resume reconciliation in foreground.
17. **How optimize long lists?** Server pagination and measured virtualized rendering.
18. **What is your AWS architecture?** HTTPS ingress, private service compute, private RDS, optional S3, logs and alarms.
19. **Why use an RDS pool?** Bound connections across worker processes and reduce connection setup overhead.
20. **What if an AZ or DB instance fails?** Use appropriate RDS HA, health checks, bounded reconnect and restore testing.
21. **How deploy safely?** Compatible migrations, staging, health checks, gradual rollout and verified recovery.
22. **Can OTA add native APIs?** Ship the necessary matching native runtime in a new binary.
23. **What do you measure?** Sync delay, retry/conflict frequency, API p95 and device interaction/crash metrics.
24. **How test a real device?** Exercise permissions, disconnect, restart, accessibility, release build and older client data.
25. **What work did you actually complete?** Describe the measured local queue exercise and any API/device/deployment tests you personally run.
