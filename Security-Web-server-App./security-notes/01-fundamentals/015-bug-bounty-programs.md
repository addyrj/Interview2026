# 015. Bug Bounty Programs

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

A bug bounty program accepts vulnerability reports under published scope, rules and handling terms.

**हिंदी में** · बग बाउंटी में तय नियमों और सीमा में सुरक्षा समस्याओं की रिपोर्ट ली जाती है।

## ⚠️ Threat scenario

Missing reporting and handling procedures can delay fixes or lead to unnecessary exposure of user data.

## 🛡️ Prevention checklist

- [ ] Publish scope and a reporting channel.
- [ ] Protect evidence.
- [ ] Triage and coordinate fixes before disclosure.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How does a bounty differ from a contracted audit?**

A bounty usually accepts eligible reports under program rules. An audit assesses agreed controls and evidence on a defined schedule.

## 🚨 Red flag

Researchers have no way to report a problem privately.

## ➡️ Next topic

016 · A01 — Broken Access Control

[Reference](https://cheatsheetseries.owasp.org/)
