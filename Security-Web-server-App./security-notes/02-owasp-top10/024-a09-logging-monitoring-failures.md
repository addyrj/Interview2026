# 024. A09 — Logging + Monitoring Failures

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Security logging and monitoring capture actionable events and route them to people who can investigate or respond.

**हिंदी में** · सुरक्षा लॉग और मॉनिटरिंग उपयोगी घटनाएँ रिकॉर्ड करके सही व्यक्ति तक पहुँचाते हैं।

## ⚠️ Threat scenario

Repeated access denials may be invisible when applications log only successful requests.

## 🛡️ Prevention checklist

- [ ] Record actor, decision and correlation ID with redaction.
- [ ] Define actionable alerts.
- [ ] Rehearse triage.

## 🟠 Implementation in your stack

In Express or NestJS, serialize an allowlist of audit fields. Send the resulting event to an access-controlled sink with a documented retention policy.

## 💻 Secure code

Run this standalone control check as a Node.js ES module.

```javascript
import assert from "node:assert/strict";

function auditDenial({ actorId, decision, requestId }) {
  return { event: "authorization", actorId, decision, requestId };
}

const record = auditDenial({
  actorId: "user-42",
  decision: "denied",
  requestId: "req-7",
  accessToken: "example-sensitive-value",
});
assert.equal(record.decision, "denied");
assert.equal(Object.hasOwn(record, "accessToken"), false);
```

## ⚫ Interview question and answer

**Should raw access tokens appear in audit logs?**

No. Use an opaque correlation ID and the minimum identity needed for investigation.

## 🚨 Red flag

Production cannot attribute sensitive actions to an authenticated actor.

## ➡️ Next topic

025 · A10 — Server-Side Request Forgery

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
