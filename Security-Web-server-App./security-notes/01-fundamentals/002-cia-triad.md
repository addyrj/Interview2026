# 002. CIA Triad

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

Confidentiality limits disclosure, integrity protects correctness, and availability keeps service usable within agreed bounds.

**हिंदी में** · गोपनीयता डेटा छिपाती है, अखंडता सही स्थिति बनाए रखती है, और उपलब्धता सेवा को चालू रखती है।

## ⚠️ Threat scenario

Customer records can be disclosed, modified without approval, or made unavailable when recovery is untested.

## 💀 Real-world incident

The Equifax breach involved personal information and illustrates the confidentiality part of the triad. [FTC Equifax settlement](https://www.ftc.gov/enforcement/refunds/equifax-data-breach-settlement)

## 🛡️ Prevention checklist

- [ ] Restrict export access.
- [ ] Validate changes and audit them.
- [ ] Restore a representative backup in a safe environment.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Can encryption by itself protect all three properties?**

Encryption helps confidentiality. Integrity also needs authenticated data and controlled writes, and availability needs capacity and recovery.

## 🚨 Red flag

Backups exist but no one has tested restoring them.

## ➡️ Next topic

003 · Authentication vs Authorization

[Reference](https://cheatsheetseries.owasp.org/)
