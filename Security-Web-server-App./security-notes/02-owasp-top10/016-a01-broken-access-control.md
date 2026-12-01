# 016. A01 — Broken Access Control

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Broken access control occurs when a principal can act outside its intended permissions.

**हिंदी में** · एक उपयोगकर्ता अपनी तय अनुमति से बाहर काम कर पाए तो एक्सेस कंट्रोल टूटा है।

## ⚠️ Threat scenario

An authenticated user could retrieve an invoice if lookup checks the invoice ID without binding it to the authorized tenant.

## 🛡️ Prevention checklist

- [ ] Use server-derived tenant identity.
- [ ] Authorize the action on that resource.
- [ ] Test a same-tenant success and cross-tenant denial.

## 🟠 Implementation in your stack

In an Express or NestJS handler, use the authorization service and pass the verified tenant into the repository query. A tenant-filtered in-memory lookup below illustrates the invariant.

## 💻 Secure code

Run this standalone control check as a Node.js ES module.

```javascript
import assert from "node:assert/strict";

function findInvoice(rows, principal, invoiceId) {
  return rows.find(
    (row) => row.tenantId === principal.tenantId && row.id === invoiceId,
  );
}

const rows = [{ id: "INV-1", tenantId: "alpha" }];
assert.equal(findInvoice(rows, { tenantId: "alpha" }, "INV-1"), rows[0]);
assert.equal(findInvoice(rows, { tenantId: "beta" }, "INV-1"), undefined);
```

## ⚫ Interview question and answer

**Why do opaque IDs fail as an authorization control?**

They reduce guessing but do not establish the requester's entitlement to a record.

## 🚨 Red flag

An object lookup is scoped only by a user-provided ID.

## ➡️ Next topic

017 · A02 — Cryptographic Failures

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
