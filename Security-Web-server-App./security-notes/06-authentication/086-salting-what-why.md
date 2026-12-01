# 086. Salting — What + Why

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Salts are public per-record values that prevent shared precomputation across equal passwords.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Generate two verifiers through the library and compare the stored salts.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 087](087-rainbow-table-attack.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
