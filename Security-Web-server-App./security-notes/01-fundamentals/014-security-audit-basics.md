# 014. Security Audit Basics

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

A security audit checks whether specified controls are designed and operating, using evidence and sampling.

**हिंदी में** · सुरक्षा ऑडिट सबूत और नमूनों से जाँचता है कि तय नियंत्रण सही काम करते हैं।

## ⚠️ Threat scenario

A policy can exist while its deployed implementation has drifted.

## 🛡️ Prevention checklist

- [ ] Define the control.
- [ ] Collect current representative evidence.
- [ ] Record findings, ownership and retest status.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What is evidence that access reviews operate?**

A sampled history of completed reviews, resulting removals, and approval records can demonstrate operation.

## 🚨 Red flag

The only evidence is an undated policy document.

## ➡️ Next topic

015 · Bug Bounty Programs

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
