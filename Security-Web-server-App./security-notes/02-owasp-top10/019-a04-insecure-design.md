# 019. A04 — Insecure Design

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Insecure design comes from missing or ineffective controls in the system's design and assumptions.

**हिंदी में** · डिज़ाइन में ही ज़रूरी सुरक्षा नियंत्रण न हों तो सही कोड भी जोखिम छोड़ सकता है।

## ⚠️ Threat scenario

A refund feature with no amount constraint or approval policy can behave dangerously while running precisely as implemented.

## 🛡️ Prevention checklist

- [ ] Define financial invariants.
- [ ] Design independent review for high-impact operations.
- [ ] Test ambiguous and rejected cases.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How does insecure design differ from a coding mistake?**

A coding mistake violates a requirement. Insecure design can leave the necessary requirement absent or insufficient.

## 🚨 Red flag

No one can state the maximum permitted scope of a sensitive operation.

## ➡️ Next topic

020 · A05 — Security Misconfiguration

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
