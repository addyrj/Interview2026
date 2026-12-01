# 349. Log Injection Prevention

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Use structured events and keep user-controlled values inside encoded fields.

**हिंदी में · इस सेक्शन का लक्ष्य** · जाँच के लिए उपयोगी लॉग रखें और गुप्त मान हटाएँ।

## 🛡️ Defensive check

- [ ] Verify text containing line breaks still produces one event.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 044](../03-injection/044-log-injection.md) · [Next topic 350](350-centralized-logging-security.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Node.js control check

The serialized event contains one physical log line while preserving the message as data.

```javascript
import assert from "node:assert/strict";

const message = "line one\nline two";
const record = JSON.stringify({ event: "validation", message });
assert.equal(record.includes("\n"), false);
assert.equal(JSON.parse(record).message, message);
```
