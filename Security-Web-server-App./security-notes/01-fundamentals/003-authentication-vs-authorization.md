# 003. Authentication vs Authorization

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

Authentication verifies the principal. Authorization decides whether that principal may perform an action on a specific resource.

**हिंदी में** · प्रमाणीकरण पहचान जाँचता है और प्राधिकरण किसी संसाधन पर काम करने की अनुमति जाँचता है।

## ⚠️ Threat scenario

A verified session may still belong to a user outside the resource's tenant.

## 🛡️ Prevention checklist

- [ ] Resolve identity from the verified session.
- [ ] Bind the tenant on the server.
- [ ] Deny access unless the policy permits the requested resource and action.

## 🟠 Implementation in your stack

In Express, authenticate before the route, then look up the invoice only within the tenant obtained from the verified principal. Use the same authorization decision in NestJS guards and service methods where appropriate.

## 💻 Secure code

Run this standalone control check as a Node.js ES module.

```javascript
import assert from "node:assert/strict";

function access(session, invoice) {
  if (!session) return 401;
  if (session.tenantId !== invoice.tenantId) return 403;
  return 200;
}

const invoice = { tenantId: "alpha" };
assert.equal(access(null, invoice), 401);
assert.equal(access({ tenantId: "alpha" }, invoice), 200);
assert.equal(access({ tenantId: "beta" }, invoice), 403);
```

## ⚫ Interview question and answer

**How would you test the difference?**

Test an unauthenticated request, an authenticated owner, and an authenticated user from a different tenant.

## 🚨 Red flag

Routes check login and skip resource ownership.

## ➡️ Next topic

004 · Threat vs Vulnerability vs Risk

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
