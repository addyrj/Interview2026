# 009. Zero Trust Architecture

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

Zero trust bases access on verified identity and policy for the resource. Network location alone is insufficient.

**हिंदी में** · ज़ीरो ट्रस्ट में नेटवर्क स्थान से अपने आप भरोसा नहीं मिलता, हर संसाधन की अनुमति जाँची जाती है।

## ⚠️ Threat scenario

A service on an internal subnet may be misused when peers accept requests without checking identity.

## 🛡️ Prevention checklist

- [ ] Authenticate workloads.
- [ ] Grant explicit resource access.
- [ ] Log decisions and review them as context changes.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Does mutual TLS alone implement zero trust?**

Mutual TLS can establish identities. The receiving service still needs an authorization policy for the requested action.

## 🚨 Red flag

Any workload in the subnet can access sensitive operations.

## ➡️ Next topic

010 · OWASP — What it is + Why Important

[Reference](https://csrc.nist.gov/pubs/sp/800/207/final)
