# 007. Principle of Least Privilege

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

Least privilege grants only the actions, resources, and duration a principal needs.

**हिंदी में** · हर उपयोगकर्ता या सेवा को केवल ज़रूरी काम और समय के लिए अनुमति दें।

## ⚠️ Threat scenario

A read-only job with a database administrator role can expose or modify unrelated data if compromised.

## 🛡️ Prevention checklist

- [ ] Identify required operations.
- [ ] Assign a narrow runtime identity.
- [ ] Test both included and excluded permissions.

## 🟠 Implementation in your stack

In a Node.js backend, enforce the application policy with a server-bound role and configure a separately scoped database identity.

## 💻 Secure code

Run this standalone control check as a Node.js ES module.

```javascript
import assert from "node:assert/strict";

const grants = new Map([["report-worker", new Set(["report:read"])]]);

function canPerform(role, action) {
  return grants.get(role)?.has(action) === true;
}

assert.equal(canPerform("report-worker", "report:read"), true);
assert.equal(canPerform("report-worker", "report:delete"), false);
assert.equal(canPerform("unknown", "report:read"), false);
```

## ⚫ Interview question and answer

**Where should migration permissions live?**

Use a distinct migration identity with controlled execution. The normal application identity should have only runtime grants.

## 🚨 Red flag

Deployment and runtime share an administrator credential.

## ➡️ Next topic

008 · Security by Design

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
