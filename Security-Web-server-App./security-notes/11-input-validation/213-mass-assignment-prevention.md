# 213. Mass Assignment Prevention

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Map approved input fields explicitly to write operations.

**हिंदी में · इस सेक्शन का लक्ष्य** · सर्वर पर इनपुट का आकार, प्रकार और अनुमत फ़ील्ड जाँचें।

## 🛡️ Defensive check

- [ ] Assert an unexpected role or owner field cannot affect storage.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 214](214-input-encoding.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## Node.js control check

This fixture shows explicit write-field mapping after validation. The authorization layer supplies the existing owner.

```javascript
import assert from "node:assert/strict";

function applyProfileEdit(profile, validated) {
  return { ...profile, displayName: validated.displayName };
}

const before = { displayName: "Alex", ownerId: "me" };
const after = applyProfileEdit(before, { displayName: "Sam", ownerId: "other" });
assert.deepEqual(after, { displayName: "Sam", ownerId: "me" });
```
