# Api Security Q&A

## Start here for a five-year interview

**Q. How do you verify tenant isolation for a resource detail endpoint?**

**A.** Derive tenant identity from verified server-side context and bind it in the resource query. Test an owner, a same-tenant user with no permission, a different tenant and an unauthenticated caller. Apply compatible checks to list, update and export paths. [OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

**Q. Can a model or UI decide whether a sensitive tool call is authorized?**

**A.** Treat the proposed action as input. At the tool boundary, verify the caller, action, resource and applicable approval using server-side policy. Bind approvals to the exact operation and verify repeated submissions cannot duplicate effects.

## Important scenario Q&A

**Q. An internal API's listing is tenant-scoped but its export is not. What is the repair?**

**A.** Use the same server-derived tenant and action policy at the export boundary. Verify list, detail and export against separate tenant fixtures.

**Q. A denied action returns a cached success from an earlier request. Where did authorization get bypassed?**

**A.** Recheck policy before returning protected cached results and scope cached data to the authorized actor and operation. Test access revoked between two requests.

## [261. API Security — Complete Guide](../../security-notes/14-api-security/261-api-security-complete-guide.md)

**Q. What should you remember about API Security — Complete Guide?**

**A.** API security requires explicit policy around identity, input, access, limits and output.

**Q. How would you verify the defense?**

**A.**

- Create a route matrix with expected permission and rejection behavior.

## [262. API Authentication Methods](../../security-notes/14-api-security/262-api-authentication-methods.md)

**Q. What should you remember about API Authentication Methods?**

**A.** Choose credentials according to the caller and action, and validate them at the trust boundary.

**Q. How would you verify the defense?**

**A.**

- Compare browser sessions, service credentials and delegated access.

## [263. API Key Management](../../security-notes/14-api-security/263-api-key-management.md)

**Q. What should you remember about API Key Management?**

**A.** Issue narrowly scoped API keys, store them securely and record revocation events.

**Q. How would you verify the defense?**

**A.**

- Test inactive keys and redact raw values in request history.

## [264. JWT in APIs — Security](../../security-notes/14-api-security/264-jwt-in-apis-security.md)

**Q. What should you remember about JWT in APIs — Security?**

**A.** Verify JWT signatures and claims before passing identity into API policy.

**Q. How would you verify the defense?**

**A.**

- Reject a correctly signed fixture for a different audience.

## [265. OAuth in APIs](../../security-notes/14-api-security/265-oauth-in-apis.md)

**Q. What should you remember about OAuth in APIs?**

**A.** OAuth access tokens convey delegated access. Resource servers enforce scope and audience.

**Q. How would you verify the defense?**

**A.**

- Verify a read scope cannot call a fixture write route.

## [266. API Rate Limiting](../../security-notes/14-api-security/266-api-rate-limiting.md)

**Q. What should you remember about API Rate Limiting?**

**A.** API quotas should reflect caller identity and operation cost.

**Q. How would you verify the defense?**

**A.**

- Measure how a single noisy client affects remaining capacity.

## [267. API Versioning Security](../../security-notes/14-api-security/267-api-versioning-security.md)

**Q. What should you remember about API Versioning Security?**

**A.** Inventory supported API versions and apply consistent access rules until retirement.

**Q. How would you verify the defense?**

**A.**

- Check a legacy fixture route still enforces ownership.

## [268. GraphQL Security](../../security-notes/14-api-security/268-graphql-security.md)

**Q. What should you remember about GraphQL Security?**

**A.** GraphQL authorization belongs at resource and field boundaries. Complexity controls limit resource use.

**Q. How would you verify the defense?**

**A.**

- Test direct field access and an oversized approved fixture query.

## [269. GraphQL Introspection — Risks](../../security-notes/14-api-security/269-graphql-introspection-risks.md)

**Q. What should you remember about GraphQL Introspection — Risks?**

**A.** Introspection reveals schema details and can be limited where appropriate. Resolver authorization remains essential.

**Q. How would you verify the defense?**

**A.**

- Verify an unprivileged fixture cannot read restricted fields.

## [270. GraphQL Depth Limiting](../../security-notes/14-api-security/270-graphql-depth-limiting.md)

**Q. What should you remember about GraphQL Depth Limiting?**

**A.** Depth bounds nesting, while complexity and operation limits address different workload costs.

**Q. How would you verify the defense?**

**A.**

- Check a benign nested query below and above the configured threshold.

## [271. GraphQL Rate Limiting](../../security-notes/14-api-security/271-graphql-rate-limiting.md)

**Q. What should you remember about GraphQL Rate Limiting?**

**A.** Rate-limit GraphQL by actor and operation cost, including batches when enabled.

**Q. How would you verify the defense?**

**A.**

- Confirm a batch does not receive unlimited work for one request quota unit.

## [272. REST API Security Checklist](../../security-notes/14-api-security/272-rest-api-security-checklist.md)

**Q. What should you remember about REST API Security Checklist?**

**A.** A REST API checklist should test identity, authorization, schema, limits and error disclosure.

**Q. How would you verify the defense?**

**A.**

- Exercise a representative read, write and denied resource request.

## [273. API Documentation Security](../../security-notes/14-api-security/273-api-documentation-security.md)

**Q. What should you remember about API Documentation Security?**

**A.** API docs can disclose endpoints and examples. Publish only the intended audience's documentation.

**Q. How would you verify the defense?**

**A.**

- Check staging docs contain no live credentials or private sample records.

## [274. Swagger Security](../../security-notes/14-api-security/274-swagger-security.md)

**Q. What should you remember about Swagger Security?**

**A.** Swagger UI should have the intended exposure and controlled access to interactive calls.

**Q. How would you verify the defense?**

**A.**

- Verify protected docs require sign-in and sample values are synthetic.

## [275. API Gateway Security](../../security-notes/14-api-security/275-api-gateway-security.md)

**Q. What should you remember about API Gateway Security?**

**A.** An API gateway can authenticate, limit and route traffic. Backend resource rules still apply.

**Q. How would you verify the defense?**

**A.**

- Verify direct backend access is restricted and gateway context is trustworthy.

## [276. SSRF — Server Side Request Forgery](../../security-notes/14-api-security/276-ssrf-server-side-request-forgery.md)

**Q. What should you remember about SSRF — Server Side Request Forgery?**

**A.** Server-side fetches cross an application network boundary and need controlled destinations.

**Q. How would you verify the defense?**

**A.**

- Use a local stub endpoint to confirm only declared providers are reachable.

## [277. SSRF Prevention](../../security-notes/14-api-security/277-ssrf-prevention.md)

**Q. What should you remember about SSRF Prevention?**

**A.** Prefer predefined destinations and enforce address, redirect and egress policy where needed.

**Q. How would you verify the defense?**

**A.**

- Check approved and disallowed fixture destinations without connecting to live targets.

## [278. Mass Assignment in APIs](../../security-notes/14-api-security/278-mass-assignment-in-apis.md)

**Q. What should you remember about Mass Assignment in APIs?**

**A.** API write schemas should expose only intended properties.

**Q. How would you verify the defense?**

**A.**

- Check that a fixture client cannot change the record owner through an extra field.

## [279. API Error Messages — What to Hide](../../security-notes/14-api-security/279-api-error-messages-what-to-hide.md)

**Q. What should you remember about API Error Messages — What to Hide?**

**A.** Return actionable public errors while protecting internal details.

**Q. How would you verify the defense?**

**A.**

- Verify an internal failure yields a correlation ID without stack traces or secrets.

## [280. API Logging Security](../../security-notes/14-api-security/280-api-logging-security.md)

**Q. What should you remember about API Logging Security?**

**A.** Capture API security events using structured allowlisted fields.

**Q. How would you verify the defense?**

**A.**

- Check deny events are attributable without raw credentials or private payloads.
