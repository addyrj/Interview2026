# 018. A03 — Injection Attacks

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Injection risk appears when a system mixes untrusted data into instructions for an interpreter.

**हिंदी में** · इनपुट को डेटा की जगह निर्देश माना जाए तो इंजेक्शन का जोखिम होता है।

## ⚠️ Threat scenario

A query assembled from untrusted strings can allow requests to influence query structure.

## 🛡️ Prevention checklist

- [ ] Bind values as parameters.
- [ ] Allowlist structural choices when they cannot be bound.
- [ ] Restrict the execution account.

## 🟠 Implementation in your stack

With the PostgreSQL Node client, pass the query object to the driver so values are bound separately. The authenticated tenant supplies the second argument.

## 💻 Secure code

Run this standalone control check as a Node.js ES module.

```javascript
import assert from "node:assert/strict";

function invoiceQuery(invoiceId, tenantId) {
  return {
    text: "SELECT id FROM invoices WHERE id = $1 AND tenant_id = $2",
    values: [invoiceId, tenantId],
  };
}

const query = invoiceQuery("INV-7", "tenant-a");
assert.match(query.text, /id = \$1 AND tenant_id = \$2$/);
assert.deepEqual(query.values, ["INV-7", "tenant-a"]);
```

## ⚫ Interview question and answer

**Does input validation replace parameterization?**

Validation enforces the data contract. Parameterization preserves the boundary between SQL instructions and values.

## 🚨 Red flag

Database operations concatenate request fields into query strings.

## ➡️ Next topic

019 · A04 — Insecure Design

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
