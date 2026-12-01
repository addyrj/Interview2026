# 128. Field Level Authorization

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Field authorization determines which properties can be read or changed.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर कार्रवाई और संसाधन पर सर्वर अनुमति जाँचे।

## 🛡️ Defensive check

- [ ] Verify public responses exclude private fields and writes reject protected fields.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 129](129-row-level-security-database.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Node.js control check

An ordinary viewer should never receive an internal note through this projection.

```javascript
import assert from "node:assert/strict";

function serializeInvoice(invoice, canReadInternalNote) {
  const summary = { id: invoice.id, total: invoice.total };
  if (canReadInternalNote) summary.internalNote = invoice.internalNote;
  return summary;
}

const invoice = { id: "demo", total: 15, internalNote: "fixture" };
assert.deepEqual(serializeInvoice(invoice, false), { id: "demo", total: 15 });
assert.equal(serializeInvoice(invoice, true).internalNote, "fixture");
```
