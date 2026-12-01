# 017. A02 — Cryptographic Failures

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Cryptographic failures include inappropriate algorithms, insecure key handling, missed transport protection, and broken verification.

**हिंदी में** · गलत एन्क्रिप्शन, असुरक्षित कुंजी प्रबंधन, या सत्यापन की कमी क्रिप्टोग्राफ़िक विफलता है।

## ⚠️ Threat scenario

Sensitive data can remain exposed if ciphertext and its broad-access decryption key are stored together.

## 🛡️ Prevention checklist

- [ ] Classify data.
- [ ] Encrypt using vetted facilities.
- [ ] Separate, restrict and rotate keys as appropriate.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How does password storage differ from field encryption?**

Passwords use salted, adaptive password verification. Reversible encryption is for fields the application truly needs to recover.

## 🚨 Red flag

Decryption keys appear in application configuration committed to Git.

## ➡️ Next topic

018 · A03 — Injection Attacks

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
