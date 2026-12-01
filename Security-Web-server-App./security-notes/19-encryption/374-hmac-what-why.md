# 374. HMAC — What + Why

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

HMAC authenticates a message using a shared key. It does not encrypt the message.

**हिंदी में · इस सेक्शन का लक्ष्य** · सही क्रिप्टोग्राफ़िक तरीका और कुंजी नीति चुनें।

## 🛡️ Defensive check

- [ ] Verify a fixture's signature fails after modifying the message.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 375](375-bcrypt-internals.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)

## Node.js control check

This local fixture demonstrates HMAC verification. Supply a secret from approved key storage in an application and define message and replay rules for the protocol.

```javascript
import assert from "node:assert/strict";
import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

const key = randomBytes(32);
const mac = (message) => createHmac("sha256", key).update(message).digest();
const expected = mac("demo");
assert.equal(timingSafeEqual(expected, mac("demo")), true);
assert.equal(timingSafeEqual(expected, mac("edited")), false);
```
