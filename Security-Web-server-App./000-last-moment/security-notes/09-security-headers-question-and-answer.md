# Security Headers Q&A

## Important scenario Q&A

**Q. Security headers are correct on normal responses but absent on errors. What changes?**

**A.** Identify which layer generates errors and owns headers. Test document, redirect and error responses across the actual serving path.

## [151. Security Headers — Why Important](../../security-notes/09-security-headers/151-security-headers-why-important.md)

**Q. What should you remember about Security Headers — Why Important?**

**A.** Response headers tell browsers how to handle content, framing and cross-origin behavior.

**Q. How would you verify the defense?**

**A.**

- Check headers on documents, assets and errors separately.

## [152. Content-Security-Policy (CSP)](../../security-notes/09-security-headers/152-content-security-policy-csp.md)

**Q. What should you remember about Content-Security-Policy (CSP)?**

**A.** CSP restricts what a document may load or execute.

**Q. How would you verify the defense?**

**A.**

- Verify intended scripts load and that the staged policy reports violations.

## [153. X-Content-Type-Options](../../security-notes/09-security-headers/153-x-content-type-options.md)

**Q. What should you remember about X-Content-Type-Options?**

**A.** nosniff helps prevent inappropriate MIME reinterpretation in supported contexts.

**Q. How would you verify the defense?**

**A.**

- Serve scripts and styles with their correct Content-Type.

## [154. X-Frame-Options](../../security-notes/09-security-headers/154-x-frame-options.md)

**Q. What should you remember about X-Frame-Options?**

**A.** X-Frame-Options provides limited legacy framing control. CSP frame-ancestors supports a richer policy.

**Q. How would you verify the defense?**

**A.**

- Verify the intended framing behavior from a local test origin.

## [155. X-XSS-Protection (deprecated)](../../security-notes/09-security-headers/155-x-xss-protection-deprecated.md)

**Q. What should you remember about X-XSS-Protection (deprecated)?**

**A.** X-XSS-Protection is a legacy browser feature. Modern defenses use safe rendering and CSP.

**Q. How would you verify the defense?**

**A.**

- Review whether to explicitly disable obsolete filtering on supported browsers.

## [156. Referrer-Policy](../../security-notes/09-security-headers/156-referrer-policy.md)

**Q. What should you remember about Referrer-Policy?**

**A.** Referrer-Policy controls how much URL data is sent as referral information.

**Q. How would you verify the defense?**

**A.**

- Test a cross-origin navigation and verify sensitive paths are not exposed.

## [157. Permissions-Policy](../../security-notes/09-security-headers/157-permissions-policy.md)

**Q. What should you remember about Permissions-Policy?**

**A.** Permissions-Policy governs selected browser features for documents and frames.

**Q. How would you verify the defense?**

**A.**

- Confirm an embedded page lacks unintended camera access.

## [158. HSTS Header](../../security-notes/09-security-headers/158-hsts-header.md)

**Q. What should you remember about HSTS Header?**

**A.** HSTS is honored over authenticated HTTPS connections.

**Q. How would you verify the defense?**

**A.**

- Verify the deployed hostname sends the intended max-age.

## [159. Cross-Origin-Opener-Policy (COOP)](../../security-notes/09-security-headers/159-cross-origin-opener-policy-coop.md)

**Q. What should you remember about Cross-Origin-Opener-Policy (COOP)?**

**A.** COOP controls how documents share a browsing context group.

**Q. How would you verify the defense?**

**A.**

- Test legitimate popup flows before applying opener isolation.

## [160. Cross-Origin-Embedder-Policy (COEP)](../../security-notes/09-security-headers/160-cross-origin-embedder-policy-coep.md)

**Q. What should you remember about Cross-Origin-Embedder-Policy (COEP)?**

**A.** COEP restricts cross-origin embedding under an isolation policy.

**Q. How would you verify the defense?**

**A.**

- Inventory external assets and check their required response permissions.

## [161. Cross-Origin-Resource-Policy (CORP)](../../security-notes/09-security-headers/161-cross-origin-resource-policy-corp.md)

**Q. What should you remember about Cross-Origin-Resource-Policy (CORP)?**

**A.** CORP tells browsers which origins may embed certain resources in no-CORS contexts.

**Q. How would you verify the defense?**

**A.**

- Verify an approved same-site consumer and a separate test origin.

## [162. Cache-Control for Security](../../security-notes/09-security-headers/162-cache-control-for-security.md)

**Q. What should you remember about Cache-Control for Security?**

**A.** Sensitive responses need deliberate browser and intermediary cache policy.

**Q. How would you verify the defense?**

**A.**

- Check that private account details are never served from another user's cache entry.

## [163. Helmet.js — Security Headers Complete Guide](../../security-notes/09-security-headers/163-helmet-js.md)

**Q. What should you remember about Helmet.js — Security Headers Complete Guide?**

**A.** Use Helmet to apply browser security headers, then inspect the final response through the proxy and customize policies for the actual application.

## [164. Helmet.js in Express/NestJS](../../security-notes/09-security-headers/164-helmet-js-in-express-nestjs.md)

**Q. What should you remember about Helmet.js in Express/NestJS?**

**A.** Apply Helmet near the start of Express middleware registration and configure policies for the deployed routes.

**Q. How would you verify the defense?**

**A.**

- Inspect the effective headers and test documentation and static pages.

## [165. Security Headers in Nginx](../../security-notes/09-security-headers/165-security-headers-in-nginx.md)

**Q. What should you remember about Security Headers in Nginx?**

**A.** Review Nginx header inheritance and response coverage.

**Q. How would you verify the defense?**

**A.**

- Verify the final upstream response after config reload, including errors.

## [166. Security Headers in Next.js](../../security-notes/09-security-headers/166-security-headers-in-next-js.md)

**Q. What should you remember about Security Headers in Next.js?**

**A.** Configure Next.js headers by route or at the serving edge with clear ownership.

**Q. How would you verify the defense?**

**A.**

- Test built output, document responses and deployed redirects.

## [167. Testing Security Headers](../../security-notes/09-security-headers/167-testing-security-headers.md)

**Q. What should you remember about Testing Security Headers?**

**A.** Header scanners indicate externally visible configuration and require context for interpretation.

**Q. How would you verify the defense?**

**A.**

- Check an authorized staging URL and validate the results manually.

## [168. Content-Type Header Security](../../security-notes/09-security-headers/168-content-type-header-security.md)

**Q. What should you remember about Content-Type Header Security?**

**A.** Correct Content-Type separates data formats and browser interpretation.

**Q. How would you verify the defense?**

**A.**

- Send JSON with the intended MIME type and serve user files as appropriate attachments.

## [169. Accept Header Security](../../security-notes/09-security-headers/169-accept-header-security.md)

**Q. What should you remember about Accept Header Security?**

**A.** Negotiate supported Accept values deliberately and avoid echoing them as response metadata.

**Q. How would you verify the defense?**

**A.**

- Return an explicit outcome for an unsupported media type.

## [170. Custom Headers Security](../../security-notes/09-security-headers/170-custom-headers-security.md)

**Q. What should you remember about Custom Headers Security?**

**A.** Custom headers need an owner, limited semantics and safe redaction.

**Q. How would you verify the defense?**

**A.**

- Check that an application never trusts client-supplied internal identity headers.
