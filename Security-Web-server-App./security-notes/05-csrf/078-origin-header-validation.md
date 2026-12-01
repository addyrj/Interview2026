# 078. Origin Header Validation

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Compare Origin to an exact allowlist of scheme, hostname and port. Define behavior for absent Origin.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Test permitted, unrelated and null origins without carrying real credentials.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 069](069-csrf-tokens-how-they-work.md) · [Next topic 079](079-referer-header-validation.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## Node.js control check

This isolated policy accepts the one approved origin and rejects absent or opaque values. Apply it only where rejecting absent Origin is consistent with the client contract.

```javascript
import assert from "node:assert/strict";

function allowsBrowserWrite(origin) {
  return origin === "https://app.example.test";
}

assert.equal(allowsBrowserWrite("https://app.example.test"), true);
assert.equal(allowsBrowserWrite("https://other.example.test"), false);
assert.equal(allowsBrowserWrite("null"), false);
assert.equal(allowsBrowserWrite(undefined), false);
```
