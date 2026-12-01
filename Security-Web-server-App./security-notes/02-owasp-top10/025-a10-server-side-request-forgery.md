# 025. A10 — Server-Side Request Forgery

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Server-side request forgery risk arises when a service can be induced to reach a destination outside its intended request policy.

**हिंदी में** · जब सर्वर अपनी तय नीति से बाहर किसी गंतव्य पर अनुरोध भेज सकता है, तब SSRF का जोखिम है।

## ⚠️ Threat scenario

A remote fetch feature that accepts open-ended destinations can cross network boundaries unavailable to normal users.

## 💀 Real-world incident

The Justice Department reported that a misconfigured web application firewall was involved in the Capital One intrusion. Use the case to discuss restricting outbound access and limiting what a workload identity can reach. [Justice Department case summary](https://www.justice.gov/usao-wdwa/pr/former-seattle-tech-worker-convicted-wire-fraud-and-computer-intrusions)

## 🛡️ Prevention checklist

- [ ] Prefer predefined destinations.
- [ ] Enforce outbound network policy.
- [ ] Validate resolved addresses and redirects wherever dynamic fetch is required.

## 🟠 Implementation in your stack

Pass a provider ID in the Express request body and resolve it against server-owned configuration. Apply the egress policy in the running service and test redirect handling separately.

## 💻 Secure code

Run this standalone control check as a Node.js ES module.

```javascript
import assert from "node:assert/strict";

const providers = new Map([["catalog", "https://catalog.example.test/feed"]]);

function getProviderUrl(providerId) {
  const endpoint = providers.get(providerId);
  if (!endpoint) throw new Error("Unknown provider");
  return new URL(endpoint);
}

assert.equal(getProviderUrl("catalog").hostname, "catalog.example.test");
assert.throws(() => getProviderUrl("unconfigured"), /Unknown provider/);
```

## ⚫ Interview question and answer

**Is checking the initial URL sufficient?**

Apply destination policy throughout the request lifecycle, including DNS resolution, redirect handling and network egress.

## 🚨 Red flag

The product requirement permits arbitrary outbound destinations without a network policy.

## ➡️ Next topic

026 · SQL Injection — Complete Guide

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
