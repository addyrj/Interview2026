# Middleware Pipes Guards Q&A

## Important scenario Q&A

**Q. Authentication succeeds but an endpoint accepts a malformed object. Which layer handles it?**

**A.** Guards decide access and validation pipes enforce shape. Apply both at an appropriate boundary and verify malformed input never reaches the repository.

**Q. A controller's global validation pipe works in production but its isolated test bypasses it. Where should the contract test run?**

**A.** Bootstrap a test application with equivalent global configuration and send malformed requests through HTTP. Keep controller unit tests for delegation.

## [51. Pipes — Validation & Transformation](../../nestjs/03-middleware-pipes-guards/51-pipes.md)

**Q1. What are pipes in NestJS and what are their two main uses?**

**A.** Pipes implement `PipeTransform` and run between request parameters and the route handler. Two uses: (1) **Transformation**: convert input data type (string to number via `ParseIntPipe`, plain object to class instance via `ValidationPipe` with `transform: true`, trim whitespace via `Transform` decorator). (2) **Validation**: verify data meets requirements — if not, throw `BadRequestException` (returns 400). Built-in pipes: `ValidationPipe`, `ParseIntPipe`, `ParseUUIDPipe`, `ParseBoolPipe`, `ParseArrayPipe`, `DefaultValuePipe`, `ParseEnumPipe`, `ParseFloatPipe`.

**Q2. How do you set up global validation in NestJS?**

**A.** In `main.ts`, call `app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }))` before `app.listen()`. This applies validation to ALL routes. Requires: (1) `class-validator` and `class-transformer` packages installed. (2) DTOs with class-validator decorators (`@IsString()`, `@IsEmail()`, etc.). (3) `@Body() createDto: CreateUserDto` in controller — body is transformed to class instance and all decorators are evaluated. Without global pipe, use `@UsePipes()` per route or bind pipe to specific parameter: `@Body(new ValidationPipe()) dto`.

**Q3. What is `class-transformer` and how does it work with `class-validator`?**

**A.** `class-transformer` converts plain JavaScript objects to class instances (`plainToInstance`) and vice versa. `class-validator` then validates the class instance using decorator metadata. When `ValidationPipe` receives `{ name: 'Rahul', age: '25' }` (from JSON body), it: (1) Uses `class-transformer` to convert plain object to `CreateUserDto` instance (applying `@Transform`, `@Type` conversions). (2) Uses `class-validator` to check all decorator constraints (`@IsString`, `@IsNumber`, etc.). Both packages work together — `class-validator` validates, `class-transformer` transforms.

**Q4. What is the execution order of pipes relative to guards and interceptors?**

**A.** Order: Middleware → Guards → Interceptors (before handler) → **Pipes** → Route Handler → Interceptors (after handler) → Exception Filters. Pipes run AFTER guards (auth check) because there's no point validating body if the request isn't authorized. Pipes run BEFORE the route handler because handler should receive clean, validated data. If pipe throws `BadRequestException`, route handler never runs, and the exception propagates to exception filters.

**Q5. How do you create a custom pipe?**

**A.** Implement `PipeTransform` interface with a `transform(value, metadata)` method. Return the transformed value or throw `BadRequestException`. Example:
```typescript
@Injectable()
class TrimStringPipe implements PipeTransform {
  transform(value: any) {
    if (typeof value === 'string') return value.trim();
    return value;
  }
}
```
Use with `@Body('name', TrimStringPipe) name: string` or `@UsePipes(TrimStringPipe)`. The `metadata` parameter has `type` ('body'/'query'/'param') and `data` (parameter name).

**Q. Tricky interview question**

**Q: What is the difference between `whitelist: true` and `forbidNonWhitelisted: true` in ValidationPipe?**

**A.** `whitelist: true` — strips any property from the request body that is NOT decorated with a class-validator decorator in the DTO. Silently removes extra fields. `{ name: 'Rahul', isAdmin: true }` with `name` in DTO → `isAdmin` is removed, no error. `forbidNonWhitelisted: true` (requires `whitelist: true`) — instead of silently removing extra fields, it THROWS a `BadRequestException` listing the unknown properties. Use `whitelist` alone when you want to be lenient (ignore extra fields); use `forbidNonWhitelisted` when extra fields should be an error (strict API contracts).

## [59. Guards — Authentication & Authorization](../../nestjs/03-middleware-pipes-guards/59-guards.md)

**Q1. What are guards in NestJS and how do they differ from middleware?**

**A.** Both intercept requests, but: **Middleware** runs before guards, has no access to execution context (can't know which handler will be called, which decorators are on it). **Guards** run after middleware, have access to `ExecutionContext` (can read decorator metadata with `Reflector`, know which controller/method will handle the request). This is why RBAC with custom decorators (`@Roles('admin')`) works in guards but not middleware. Middleware is for: CORS, logging, body parsing. Guards are for: authentication, authorization, feature flags.

**Q2. What is the `ExecutionContext` in NestJS guards?**

**A.** `ExecutionContext` is an abstraction that wraps the underlying request/response, supporting multiple transport types. `context.switchToHttp()` for HTTP (Express/Fastify), `context.switchToWs()` for WebSockets, `context.switchToRpc()` for microservices. `.getRequest()` returns the typed request object. `.getHandler()` returns the method being called. `.getClass()` returns the controller class. Guards using `Reflector` read metadata from `getHandler()` and `getClass()` to check decorators like `@Roles()` or `@Public()`.

**Q3. What is the difference between `UnauthorizedException` and `ForbiddenException`?**

**A.** `UnauthorizedException` (401 Unauthorized)**: user is NOT authenticated — no token, invalid token, expired token. User needs to log in. HTTP standard: 401 requires `WWW-Authenticate` header. **`ForbiddenException` (403 Forbidden)**: user IS authenticated but does NOT have permission for this resource. Token is valid but role is wrong. "You are logged in but not allowed here." Always throw 401 for auth failures (use JwtAuthGuard) and 403 for authorization failures (use RolesGuard) — confusing them is a common mistake.

**Q4. How do you test a NestJS guard?**

**A.** Create a `TestingModule` with the guard and its dependencies mocked. Test `canActivate()` directly with a mock `ExecutionContext`. Example:
```typescript
const mockContext = {
  switchToHttp: () => ({
    getRequest: () => ({ headers: { authorization: 'Bearer validtoken' } }),
  }),
  getHandler: () => ({}),
  getClass: () => ({}),
};
const result = await guard.canActivate(mockContext as any);
expect(result).toBe(true);
```
For integration tests, use Supertest with `app.useGlobalGuards()` and pass JWT token in headers.

**Q5. What is the `Reflector` and how is it used in guards?**

**A.** `Reflector` is a NestJS utility to read metadata set by decorators. When you use `@Roles('admin')` (which calls `SetMetadata('roles', ['admin'])`), the metadata is attached to the route handler. In the guard, `reflector.getAllAndOverride<string[]>('roles', [context.getHandler(), context.getClass()])` reads the `roles` metadata — first from the method (handler), then from the class (controller). `getAllAndOverride` returns the method-level value if present, otherwise the class-level value. Use `getAllAndMerge` to combine both arrays (method + class roles).

**Q. Tricky interview question**

**Q: How do you make some routes in a globally-guarded controller public?**

**A.** Use the `@Public()` custom decorator pattern:
1. Create `@Public()` decorator: `export const Public = () => SetMetadata('isPublic', true)`
2. In global guard's `canActivate`, use `Reflector.getAllAndOverride('isPublic', [...])` to check if the route is marked public
3. If `isPublic === true`, return `true` immediately (skip JWT check)
4. Otherwise, proceed with normal JWT verification

This is cleaner than removing the global guard and manually adding `@UseGuards(JwtAuthGuard)` to every protected route (which is error-prone — you might forget one).
