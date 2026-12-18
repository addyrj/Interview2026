# Https Tls Q&A

## Important scenario Q&A

**Q. A certificate renews successfully but browsers report the old expiry. What do you inspect?**

**A.** Verify the certificate actually served by each proxy or endpoint and check reload behavior. Monitor from the client-facing hostname.

## [131. HTTP vs HTTPS — Security Difference](../../security-notes/08-https-tls/131-http-vs-https-security-difference.md)

**Q. What should you remember about HTTP vs HTTPS — Security Difference?**

**A.** HTTPS adds transport encryption, integrity and peer authentication when properly verified.

**Q. How would you verify the defense?**

**A.**

- Check direct HTTP behavior and certificate validation on the actual service hostname.

## [132. TLS — How it Works](../../security-notes/08-https-tls/132-tls-how-it-works.md)

**Q. What should you remember about TLS — How it Works?**

**A.** TLS negotiates cryptographic parameters, authenticates peers according to configuration, and establishes session keys.

**Q. How would you verify the defense?**

**A.**

- Explain what certificate validation checks before application data is trusted.

## [133. TLS 1.2 vs TLS 1.3](../../security-notes/08-https-tls/133-tls-1-2-vs-tls-1-3.md)

**Q. What should you remember about TLS 1.2 vs TLS 1.3?**

**A.** TLS 1.3 simplifies negotiation and removes legacy choices. TLS 1.2 can be retained for validated compatibility.

**Q. How would you verify the defense?**

**A.**

- Test supported client connections and the rejection of intentionally disabled protocol versions.

## [134. SSL Certificate Types](../../security-notes/08-https-tls/134-ssl-certificate-types.md)

**Q. What should you remember about SSL Certificate Types?**

**A.** Certificates bind public keys to named identities. SAN coverage and validity matter to client verification.

**Q. How would you verify the defense?**

**A.**

- Check each deployed hostname and expiration in the served chain.

## [135. Certificate Authority (CA)](../../security-notes/08-https-tls/135-certificate-authority-ca.md)

**Q. What should you remember about Certificate Authority (CA)?**

**A.** A client validates a certificate chain against trust anchors and tests the endpoint identity.

**Q. How would you verify the defense?**

**A.**

- Verify a staging service presents the intended chain to a normal trust store.

## [136. Self-Signed Certificates — Risks](../../security-notes/08-https-tls/136-self-signed-certificates-risks.md)

**Q. What should you remember about Self-Signed Certificates — Risks?**

**A.** A self-signed certificate requires explicit trust distribution. Keep client verification enabled.

**Q. How would you verify the defense?**

**A.**

- Use an isolated test CA and verify the client refuses an unrelated certificate.

## [137. Let's Encrypt Setup](../../security-notes/08-https-tls/137-let-s-encrypt-setup.md)

**Q. What should you remember about Let's Encrypt Setup?**

**A.** Automate ACME renewal with controlled validation and renewal credentials.

**Q. How would you verify the defense?**

**A.**

- Rehearse renewal and verify the proxy serves the replacement chain afterward.

## [138. HSTS — HTTP Strict Transport Security](../../security-notes/08-https-tls/138-hsts-http-strict-transport-security.md)

**Q. What should you remember about HSTS — HTTP Strict Transport Security?**

**A.** HSTS tells supporting browsers to use HTTPS for subsequent requests.

**Q. How would you verify the defense?**

**A.**

- Verify the HTTPS response sends the intended age and validate subdomains before broadening scope.

## [139. HSTS Preloading](../../security-notes/08-https-tls/139-hsts-preloading.md)

**Q. What should you remember about HSTS Preloading?**

**A.** Preloading can make HTTPS mandatory before first contact and has rollout and removal consequences.

**Q. How would you verify the defense?**

**A.**

- Inventory subdomains and review preload requirements before committing.

## [140. Certificate Pinning](../../security-notes/08-https-tls/140-certificate-pinning.md)

**Q. What should you remember about Certificate Pinning?**

**A.** Pinning limits accepted keys or certificates and can complicate recovery.

**Q. How would you verify the defense?**

**A.**

- For a managed client, rehearse rotation and backup pins before enforcement.

## [141. Certificate Transparency](../../security-notes/08-https-tls/141-certificate-transparency.md)

**Q. What should you remember about Certificate Transparency?**

**A.** Certificate Transparency provides public evidence of certificate issuance.

**Q. How would you verify the defense?**

**A.**

- Monitor expected hostnames and investigate unexpected certificate issuers.

## [142. Man in The Middle Attack (MITM)](../../security-notes/08-https-tls/142-man-in-the-middle-attack-mitm.md)

**Q. What should you remember about Man in The Middle Attack (MITM)?**

**A.** Network interception risk increases when clients fail to verify endpoint identities.

**Q. How would you verify the defense?**

**A.**

- Use a trusted test environment to show that an invalid test certificate is rejected.

## [143. MITM Prevention](../../security-notes/08-https-tls/143-mitm-prevention.md)

**Q. What should you remember about MITM Prevention?**

**A.** Enforce verified TLS to relevant hops, use sane trust stores and protect credentials from plaintext fallback.

**Q. How would you verify the defense?**

**A.**

- Confirm client verification remains enabled behind the proxy.

## [144. Mixed Content Issues](../../security-notes/08-https-tls/144-mixed-content-issues.md)

**Q. What should you remember about Mixed Content Issues?**

**A.** An HTTPS document can lose protections when it references insecure resources.

**Q. How would you verify the defense?**

**A.**

- Inspect a staging browser console and migrate dependencies to verified HTTPS.

## [145. TLS Configuration Best Practices](../../security-notes/08-https-tls/145-tls-configuration-best-practices.md)

**Q. What should you remember about TLS Configuration Best Practices?**

**A.** Use maintained TLS implementations and test protocol policy, chains and renewal.

**Q. How would you verify the defense?**

**A.**

- Check certificates and negotiation from an external staging vantage point.

## [146. Cipher Suites — What to Allow](../../security-notes/08-https-tls/146-cipher-suites-what-to-allow.md)

**Q. What should you remember about Cipher Suites — What to Allow?**

**A.** Cipher policies should follow maintained guidance and supported-client requirements.

**Q. How would you verify the defense?**

**A.**

- Review the serving configuration separately for TLS 1.2 and TLS 1.3.

## [147. Forward Secrecy](../../security-notes/08-https-tls/147-forward-secrecy.md)

**Q. What should you remember about Forward Secrecy?**

**A.** Forward secrecy limits the effect of later compromise of a long-term key on previously captured traffic.

**Q. How would you verify the defense?**

**A.**

- Explain the role of ephemeral key exchange and distinguish it from certificate renewal.

## [148. OCSP Stapling](../../security-notes/08-https-tls/148-ocsp-stapling.md)

**Q. What should you remember about OCSP Stapling?**

**A.** OCSP stapling can supply a signed status response with the handshake. Client behavior depends on policy.

**Q. How would you verify the defense?**

**A.**

- Check whether the server presents status information and how monitoring handles expiry.

## [149. SSL Labs Testing](../../security-notes/08-https-tls/149-ssl-labs-testing.md)

**Q. What should you remember about SSL Labs Testing?**

**A.** A hosted TLS scanner reports externally visible settings. Combine it with ownership and configuration review.

**Q. How would you verify the defense?**

**A.**

- Run a permitted assessment of a staging endpoint and verify remediation in a second report.

## [150. TLS in Node.js](../../security-notes/08-https-tls/150-tls-in-node-js.md)

**Q. What should you remember about TLS in Node.js?**

**A.** In Node.js keep hostname and chain verification enabled, and configure custom trust only for intended peers.

**Q. How would you verify the defense?**

**A.**

- Verify a local client accepts its designated test CA and rejects an unrelated one.
