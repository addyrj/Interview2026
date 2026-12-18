# Frontend Security Q&A

## Important scenario Q&A

**Q. A server credential was accidentally included in a frontend build. What now?**

**A.** Revoke it and review access, then move privileged operations server-side. Check the published replacement bundle for a dummy server-only value.

## [391. Frontend Security — Overview](../../security-notes/20-frontend-security/391-frontend-security-overview.md)

**Q. What should you remember about Frontend Security — Overview?**

**A.** Frontend security concerns trusted rendering, browser boundaries and minimizing exposed data.

**Q. How would you verify the defense?**

**A.**

- Audit a page's DOM sinks, storage and third-party scripts.

## [392. Sensitive Data in Frontend](../../security-notes/20-frontend-security/392-sensitive-data-in-frontend.md)

**Q. What should you remember about Sensitive Data in Frontend?**

**A.** Data delivered to the browser is readable by its recipient. Enforce selection on the server.

**Q. How would you verify the defense?**

**A.**

- Inspect a fixture API response for fields the UI does not need.

## [393. API Keys in React — Risks](../../security-notes/20-frontend-security/393-api-keys-in-react-risks.md)

**Q. What should you remember about API Keys in React — Risks?**

**A.** Privileged API keys must stay outside browser bundles.

**Q. How would you verify the defense?**

**A.**

- Build a fixture and search published assets for a dummy server credential.

## [394. Environment Variables in Next.js](../../security-notes/20-frontend-security/394-environment-variables-in-next-js.md)

**Q. What should you remember about Environment Variables in Next.js?**

**A.** Public build-time variables are intended to be exposed. Server-only secrets belong in server execution.

**Q. How would you verify the defense?**

**A.**

- Verify a fixture secret cannot appear in static output.

## [395. Next.js API Routes Security](../../security-notes/20-frontend-security/395-next-js-api-routes-security.md)

**Q. What should you remember about Next.js API Routes Security?**

**A.** Next.js server routes need method, input and resource authorization checks.

**Q. How would you verify the defense?**

**A.**

- Test direct API access without using the UI.

## [396. React Security Best Practices](../../security-notes/20-frontend-security/396-react-security-best-practices.md)

**Q. What should you remember about React Security Best Practices?**

**A.** React text rendering is generally safe by default, while raw HTML and URL contexts need policy.

**Q. How would you verify the defense?**

**A.**

- Review user-controlled values in every non-text sink.

## [397. dangerouslySetInnerHTML — Safe Use](../../security-notes/20-frontend-security/397-dangerouslysetinnerhtml-safe-use.md)

**Q. What should you remember about dangerouslySetInnerHTML — Safe Use?**

**A.** Intentionally rich HTML needs a vetted sanitizer and a clear allowlist.

**Q. How would you verify the defense?**

**A.**

- Verify supported formatting survives and unexpected markup is removed.

## [398. href="javascript:" Attack](../../security-notes/20-frontend-security/398-href-javascript-attack.md)

**Q. What should you remember about href="javascript:" Attack?**

**A.** Treat navigation destinations as structured URLs and enforce approved schemes.

**Q. How would you verify the defense?**

**A.**

- Reject an unsupported protocol in a local fixture without navigating.

## [399. Clickjacking Attack](../../security-notes/20-frontend-security/399-clickjacking-attack.md)

**Q. What should you remember about Clickjacking Attack?**

**A.** Clickjacking relies on misleading framing. Restrict who may embed sensitive documents.

**Q. How would you verify the defense?**

**A.**

- Verify a local unrelated origin cannot frame a protected page.

## [400. Clickjacking Prevention](../../security-notes/20-frontend-security/400-clickjacking-prevention.md)

**Q. What should you remember about Clickjacking Prevention?**

**A.** Use CSP frame-ancestors with deliberate compatibility handling.

**Q. How would you verify the defense?**

**A.**

- Exercise approved and denied framing relationships.

## [401. X-Frame-Options + CSP](../../security-notes/20-frontend-security/401-x-frame-options-csp.md)

**Q. What should you remember about X-Frame-Options + CSP?**

**A.** CSP frame-ancestors and X-Frame-Options should express compatible policy.

**Q. How would you verify the defense?**

**A.**

- Confirm actual browser behavior for each required client class.

## [402. Prototype Pollution in Frontend](../../security-notes/20-frontend-security/402-prototype-pollution-in-frontend.md)

**Q. What should you remember about Prototype Pollution in Frontend?**

**A.** Unsafe merges can alter properties inherited by unrelated objects. Validate data before merging.

**Q. How would you verify the defense?**

**A.**

- Reject unexpected keys and verify sensitive defaults remain intact.

## [403. Dependency Security (npm audit)](../../security-notes/20-frontend-security/403-dependency-security-npm-audit.md)

**Q. What should you remember about Dependency Security (npm audit)?**

**A.** Dependency audit findings need applicability review and version-aware remediation.

**Q. How would you verify the defense?**

**A.**

- Upgrade a fixture dependency and rerun the build and reported check.

## [404. Supply Chain Attack](../../security-notes/20-frontend-security/404-supply-chain-attack.md)

**Q. What should you remember about Supply Chain Attack?**

**A.** Frontend supply-chain risk includes build dependencies and remotely loaded scripts.

**Q. How would you verify the defense?**

**A.**

- Trace the source and integrity policy of each script delivered to users.

## [405. Subresource Integrity (SRI)](../../security-notes/20-frontend-security/405-subresource-integrity-sri.md)

**Q. What should you remember about Subresource Integrity (SRI)?**

**A.** SRI checks that an external resource matches an expected digest under suitable fetch conditions.

**Q. How would you verify the defense?**

**A.**

- Change a harmless local asset and check the browser rejects the mismatched resource.

## [406. localStorage Security Risks](../../security-notes/20-frontend-security/406-localstorage-security-risks.md)

**Q. What should you remember about localStorage Security Risks?**

**A.** localStorage is script-readable and persistent for the origin.

**Q. How would you verify the defense?**

**A.**

- Inventory locally stored values and remove unnecessary credentials or personal fields.

## [407. sessionStorage Security](../../security-notes/20-frontend-security/407-sessionstorage-security.md)

**Q. What should you remember about sessionStorage Security?**

**A.** sessionStorage is usually scoped to a browsing context and origin and remains script-readable.

**Q. How would you verify the defense?**

**A.**

- Verify browser storage does not act as the authorization boundary.

## [408. IndexedDB Security](../../security-notes/20-frontend-security/408-indexeddb-security.md)

**Q. What should you remember about IndexedDB Security?**

**A.** IndexedDB stores structured origin-scoped records that scripts can read under origin policy.

**Q. How would you verify the defense?**

**A.**

- Verify logout and deletion remove intended sensitive local records.

## [409. Web Crypto API](../../security-notes/20-frontend-security/409-web-crypto-api.md)

**Q. What should you remember about Web Crypto API?**

**A.** Web Crypto offers browser primitives. Choose algorithms and key policies deliberately.

**Q. How would you verify the defense?**

**A.**

- Use fixture data to verify authenticated ciphertext rejects modification.

## [410. Secure Communication (postMessage)](../../security-notes/20-frontend-security/410-secure-communication-postmessage.md)

**Q. What should you remember about Secure Communication (postMessage)?**

**A.** postMessage receivers must validate the sender and the payload. Send to the expected target origin.

**Q. How would you verify the defense?**

**A.**

- Assert messages from an unexpected fixture origin are ignored.

## [411. iframe Security](../../security-notes/20-frontend-security/411-iframe-security.md)

**Q. What should you remember about iframe Security?**

**A.** Sandbox frames with only needed capabilities and review navigation and messaging.

**Q. How would you verify the defense?**

**A.**

- Test the embedded application's intended functionality with narrow sandbox permissions.

## [412. Reverse Tabnabbing](../../security-notes/20-frontend-security/412-reverse-tabnabbing.md)

**Q. What should you remember about Reverse Tabnabbing?**

**A.** Opener isolation prevents a newly opened document from affecting its opener in applicable flows.

**Q. How would you verify the defense?**

**A.**

- Verify a test popup has no unintended opener access.

## [413. Open Redirect Attack](../../security-notes/20-frontend-security/413-open-redirect-attack.md)

**Q. What should you remember about Open Redirect Attack?**

**A.** An open redirect accepts destinations beyond the application's intended policy.

**Q. How would you verify the defense?**

**A.**

- Test that an unknown fixture destination uses a safe fallback.

## [414. Open Redirect Prevention](../../security-notes/20-frontend-security/414-open-redirect-prevention.md)

**Q. What should you remember about Open Redirect Prevention?**

**A.** Prefer named routes or a tightly reviewed URL allowlist for redirects.

**Q. How would you verify the defense?**

**A.**

- Verify the final parsed origin and route against intended destinations.

## [415. Third Party Script Security](../../security-notes/20-frontend-security/415-third-party-script-security.md)

**Q. What should you remember about Third Party Script Security?**

**A.** Third-party scripts execute with significant application authority unless contained.

**Q. How would you verify the defense?**

**A.**

- Inventory script owners, versions and required data access before enabling them.
