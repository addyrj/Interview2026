# 414. Open Redirect Prevention

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Prefer named routes or a tightly reviewed URL allowlist for redirects.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Verify the final parsed origin and route against intended destinations.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 415](415-third-party-script-security.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)

## Node.js control check

Allowlisted names map to fixed same-origin paths. Arbitrary user input is never used as a location.

```javascript
import assert from "node:assert/strict";

const destinations = new Map([["account", "/account"], ["help", "/help"]]);
const redirect = (choice) => destinations.get(choice) ?? "/";
assert.equal(redirect("account"), "/account");
assert.equal(redirect("https://other.example.test/"), "/");
```
