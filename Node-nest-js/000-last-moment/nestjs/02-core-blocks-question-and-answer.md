# Core Blocks Q&A

## Important scenario Q&A

**Q. A Nest feature cannot inject a service from another module. What do you verify?**

**A.** Check token registration, exports and imports, and avoid redeclaring the provider in two places. Boot a small module test to verify wiring.

## [21. Modules — Complete Guide](../../nestjs/02-core-blocks/21-modules-complete-guide.md)

**Q. What is the main interview takeaway from Modules — Complete Guide?**

**A.** A module declares controllers, providers, imports and exports. Providers are private to their module unless exported or otherwise visible.

**Q. What scenario can you use to practise this topic?**

**A.** Trace how OrdersModule obtains an exported inventory service.

[Reference](https://docs.nestjs.com/modules)

## [22. Feature Modules](../../nestjs/02-core-blocks/22-feature-modules.md)

**Q. What is the main interview takeaway from Feature Modules?**

**A.** A feature module collects one business capability, its transport and providers.

**Q. What scenario can you use to practise this topic?**

**A.** Decide which behavior belongs to OrdersModule versus InventoryModule and keep their import graph directed.

[Reference](https://docs.nestjs.com/modules)

## [23. Shared Modules](../../nestjs/02-core-blocks/23-shared-modules.md)

**Q. What is the main interview takeaway from Shared Modules?**

**A.** Share a provider by exporting it from its owning module and importing that module.

**Q. What scenario can you use to practise this topic?**

**A.** Check two consumers resolve the intended shared provider rather than separately redeclaring it.

[Reference](https://docs.nestjs.com/modules)

## [24. Global Modules](../../nestjs/02-core-blocks/24-global-modules.md)

**Q. What is the main interview takeaway from Global Modules?**

**A.** Global modules make exported providers broadly visible after registration. Use them sparingly to keep dependencies discoverable.

**Q. What scenario can you use to practise this topic?**

**A.** Compare an explicit feature import with a narrowly global application configuration module.

[Reference](https://docs.nestjs.com/modules)

## [25. Dynamic Modules](../../nestjs/02-core-blocks/25-dynamic-modules.md)

**Q. What is the main interview takeaway from Dynamic Modules?**

**A.** A dynamic module returns metadata tailored to configuration, often through register or forRoot-style entry points.

**Q. What scenario can you use to practise this topic?**

**A.** Design a configurable client module and explain how two registrations should differ.

[Reference](https://docs.nestjs.com/modules)

## [26. Module Imports + Exports](../../nestjs/02-core-blocks/26-module-imports-exports.md)

**Q. What is the main interview takeaway from Module Imports + Exports?**

**A.** Imports expose a module's exported providers to the importer. Exports declare the interface available to other modules.

**Q. What scenario can you use to practise this topic?**

**A.** Diagnose a resolution error when the provider exists but its owner never exports it.

[Reference](https://docs.nestjs.com/modules)

## [27. Controllers — Complete Guide](../../nestjs/02-core-blocks/27-controllers-complete-guide.md)

**Q. What is the main interview takeaway from Controllers — Complete Guide?**

**A.** Controllers map transport details to provider calls. Keep business invariants and data operations outside the handler.

**Q. What scenario can you use to practise this topic?**

**A.** Sketch a thin GET handler and test its delegate using a fake service.

[Reference](https://docs.nestjs.com/controllers)

## [28. Controller Decorators (@Controller, @Get, @Post etc)](../../nestjs/02-core-blocks/28-controller-decorators-controller-get-post-etc.md)

**Q. What is the main interview takeaway from Controller Decorators (@Controller, @Get, @Post etc)?**

**A.** Controller establishes a route prefix and method decorators attach HTTP methods and subpaths.

**Q. What scenario can you use to practise this topic?**

**A.** Write down the effective method and path for Controller orders plus Get :id.

[Reference](https://docs.nestjs.com/controllers)

## [29. Route Parameters (@Param)](../../nestjs/02-core-blocks/29-route-parameters-param.md)

**Q. What is the main interview takeaway from Route Parameters (@Param)?**

**A.** Param reads a named path value. Apply a parsing pipe or validated DTO when a typed format is required.

**Q. What scenario can you use to practise this topic?**

**A.** Verify a malformed identifier is rejected before accessing the repository.

[Reference](https://docs.nestjs.com/controllers)

## [30. Query Parameters (@Query)](../../nestjs/02-core-blocks/30-query-parameters-query.md)

**Q. What is the main interview takeaway from Query Parameters (@Query)?**

**A.** Query reads URL query values, which require explicit parsing and bounds.

**Q. What scenario can you use to practise this topic?**

**A.** Check missing, repeated and invalid page-size values in a pagination fixture.

[Reference](https://docs.nestjs.com/controllers)

## [31. Request Body (@Body)](../../nestjs/02-core-blocks/31-request-body-body.md)

**Q. What is the main interview takeaway from Request Body (@Body)?**

**A.** Body provides parsed input, not proof of a valid DTO. Validate at runtime and separately authorize affected fields.

**Q. What scenario can you use to practise this topic?**

**A.** Reject an unknown protected field and show the handler receives only approved values.

[Reference](https://docs.nestjs.com/controllers)

## [32. Request + Response Objects (@Req, @Res)](../../nestjs/02-core-blocks/32-request-response-objects-req-res.md)

**Q. What is the main interview takeaway from Request + Response Objects (@Req, @Res)?**

**A.** Raw request and response objects expose adapter APIs. Manual response handling can change framework behavior.

**Q. What scenario can you use to practise this topic?**

**A.** Explain why returning a normal value usually keeps an endpoint more portable between adapters.

[Reference](https://docs.nestjs.com/controllers)

## [33. Headers (@Headers)](../../nestjs/02-core-blocks/33-headers-headers.md)

**Q. What is the main interview takeaway from Headers (@Headers)?**

**A.** Headers gives access to request headers. Treat values as untrusted unless established by trusted infrastructure.

**Q. What scenario can you use to practise this topic?**

**A.** Use a correlation ID without treating a caller-supplied internal identity header as authentication.

[Reference](https://docs.nestjs.com/controllers)

## [34. HTTP Methods (GET, POST, PUT, PATCH, DELETE)](../../nestjs/02-core-blocks/34-http-methods-get-post-put-patch-delete.md)

**Q. What is the main interview takeaway from HTTP Methods (GET, POST, PUT, PATCH, DELETE)?**

**A.** Choose HTTP methods according to semantics, including safety and idempotency.

**Q. What scenario can you use to practise this topic?**

**A.** Explain the replay behavior of PUT, POST and PATCH for a fixture order.

[Reference](https://docs.nestjs.com/controllers)

## [35. HTTP Status Codes in NestJS](../../nestjs/02-core-blocks/35-http-status-codes-in-nestjs.md)

**Q. What is the main interview takeaway from HTTP Status Codes in NestJS?**

**A.** Use intentional status codes to describe the result and keep the error contract consistent.

**Q. What scenario can you use to practise this topic?**

**A.** Distinguish 201 resource creation, 204 without a response body and validation failure.

[Reference](https://docs.nestjs.com/controllers)

## [36. Providers — Complete Guide](../../nestjs/02-core-blocks/36-providers-complete-guide.md)

**Q. What is the main interview takeaway from Providers — Complete Guide?**

**A.** Providers are objects or computed values that the dependency container resolves from tokens.

**Q. What scenario can you use to practise this topic?**

**A.** Register an interface-backed repository with an explicit token and override it in a test.

[Reference](https://docs.nestjs.com/providers)

## [37. Services — Complete Guide](../../nestjs/02-core-blocks/37-services-complete-guide.md)

**Q. What is the main interview takeaway from Services — Complete Guide?**

**A.** Services are providers that hold business logic and can compose repositories or infrastructure clients.

**Q. What scenario can you use to practise this topic?**

**A.** Test a service rule without sending HTTP requests.

[Reference](https://docs.nestjs.com/providers)

## [38. Dependency Injection (DI)](../../nestjs/02-core-blocks/38-dependency-injection.md)

**Q1. What is Dependency Injection and why does NestJS use it?**

**A.** DI is a pattern where a class declares what it needs (dependencies) in its constructor, and an external container provides those instances. NestJS uses it because: (1) Loose coupling — classes don't create their own dependencies, so implementations can be swapped. (2) Testability — inject mocks in tests without changing class code. (3) Singleton management — container ensures one instance (singleton scope default), preventing multiple DB connections. (4) Circular dependency resolution — container can handle some circular deps via `forwardRef()`. It requires TypeScript (for metadata reflection to know what types to inject) and the `reflect-metadata` package.

**Q2. What is provider scope in NestJS? What are the 3 scopes?**

**A.** DEFAULT (Singleton)**: one instance per module, shared across all requests. Created once, garbage collected when module is destroyed. Best for: stateless services (most services). **REQUEST**: new instance created for each incoming request. Useful for: request-specific logging, audit trails, current-user context. Caveat: any singleton that injects a request-scoped provider also becomes request-scoped. **TRANSIENT**: new instance every time it's injected. Useful for: stateful helpers where each consumer needs its own instance. Avoid unless needed — most expensive scope.

**Q3. How does NestJS know what to inject into a constructor?**

**A.** NestJS uses TypeScript's `emitDecoratorMetadata` (enabled in `tsconfig.json`) + `reflect-metadata` library. When you write `constructor(private userService: UserService)`, TypeScript emits metadata about the parameter types. NestJS reads this metadata at runtime: "first param type is UserService." Then looks up `UserService` in the DI container, finds the registered provider, and injects it. For non-class tokens (strings, symbols), use `@Inject(TOKEN)` decorator since TypeScript can't emit metadata for non-class types.

**Q4. What is `forwardRef()` and when do you use it?**

**A.** Circular dependencies (A depends on B, B depends on A) can cause `undefined` at module load time since one must be defined first. `forwardRef()` is a lazy reference that defers resolution: `constructor(@Inject(forwardRef(() => BService)) private bService: BService)`. Also used in modules: `imports: [forwardRef(() => BModule)]`. Best practice: avoid circular dependencies by extracting shared functionality to a third module. `forwardRef()` is a workaround, not a design goal.

**Q5. How do you share a service between two different modules?**

**A.** Three steps: (1) Make the service `@Injectable()`. (2) In the MODULE that owns the service, add it to `providers` AND `exports`: `@Module({ providers: [UsersService], exports: [UsersService] })`. (3) In the MODULE that needs it, add the owning module to `imports`: `@Module({ imports: [UsersModule], providers: [OrdersService] })`. Now `OrdersService` can inject `UsersService` via constructor. If you want a service available everywhere without repeating imports, use `@Global()` on the module + export the service — then importing it once in `AppModule` makes it available everywhere.

**Q. Tricky interview question**

**Q: What is the difference between `useClass`, `useValue`, `useFactory`, and `useExisting` in custom providers?**

**A.**

- `useClass`: provide an alternative class. `{ provide: EmailService, useClass: MockEmailService }` — when `EmailService` is injected, `MockEmailService` is instantiated.
- `useValue`: provide a static value/object. `{ provide: CONFIG, useValue: { timeout: 5000 } }` — injects the exact value as-is. Good for config objects, mock objects in tests.
- `useFactory`: use a factory function (sync or async) to create the value. `{ provide: DB_CONNECTION, useFactory: async () => await db.connect() }` — good for async initialization.
- `useExisting`: alias one token to another. `{ provide: NewService, useExisting: OldService }` — both tokens inject the same instance. Good for backwards compatibility.

## [39. DI Container — How it Works](../../nestjs/02-core-blocks/39-di-container-how-it-works.md)

**Q. What is the main interview takeaway from DI Container — How it Works?**

**A.** The container resolves the injection graph from module visibility and tokens and instantiates providers according to scope.

**Q. What scenario can you use to practise this topic?**

**A.** Diagnose why an exported class provider to which two modules refer needs a consistent token.

[Reference](https://docs.nestjs.com/providers)

## [40. Injectable Decorator](../../nestjs/02-core-blocks/40-injectable-decorator.md)

**Q. What is the main interview takeaway from Injectable Decorator?**

**A.** Injectable declares a Nest provider class and supports metadata used by dependency resolution. It still must be registered or imported appropriately.

**Q. What scenario can you use to practise this topic?**

**A.** Show how an explicitly injected token differs from a constructor class dependency.

[Reference](https://docs.nestjs.com/providers)

## [41. Custom Providers](../../nestjs/02-core-blocks/41-custom-providers.md)

**Q. What is the main interview takeaway from Custom Providers?**

**A.** Custom providers associate a token with a value, a class, a factory or an existing provider.

**Q. What scenario can you use to practise this topic?**

**A.** Choose the right form for test configuration, computed resources and an alias.

[Reference](https://docs.nestjs.com/providers)

## [42. Value Providers](../../nestjs/02-core-blocks/42-value-providers.md)

**Q. What is the main interview takeaway from Value Providers?**

**A.** useValue supplies a specific object or primitive for a token.

**Q. What scenario can you use to practise this topic?**

**A.** Inject a fake clock and check a service expiry calculation deterministically.

[Reference](https://docs.nestjs.com/providers)

## [43. Factory Providers](../../nestjs/02-core-blocks/43-factory-providers.md)

**Q. What is the main interview takeaway from Factory Providers?**

**A.** useFactory builds a provider value from declared inject dependencies. A factory may resolve asynchronously.

**Q. What scenario can you use to practise this topic?**

**A.** Construct a scoped client from validated configuration and test a rejected factory initialization.

[Reference](https://docs.nestjs.com/providers)

## [44. Class Providers](../../nestjs/02-core-blocks/44-class-providers.md)

**Q. What is the main interview takeaway from Class Providers?**

**A.** useClass maps a token to the class Nest should instantiate.

**Q. What scenario can you use to practise this topic?**

**A.** Select an in-memory repository in tests and a persistent implementation for integration.

[Reference](https://docs.nestjs.com/providers)

## [45. Existing Providers (Alias)](../../nestjs/02-core-blocks/45-existing-providers-alias.md)

**Q. What is the main interview takeaway from Existing Providers (Alias)?**

**A.** useExisting aliases a token to an already registered provider.

**Q. What scenario can you use to practise this topic?**

**A.** Assert the original token and alias resolve to the same instance when both are singleton scoped.

[Reference](https://docs.nestjs.com/providers)

## [46. Provider Scope (Default, Request, Transient)](../../nestjs/02-core-blocks/46-provider-scope-default-request-transient.md)

**Q. What is the main interview takeaway from Provider Scope (Default, Request, Transient)?**

**A.** Default scope generally shares an instance. Request scope follows a request context, while transient scope can create separate consumer instances.

**Q. What scenario can you use to practise this topic?**

**A.** Explain the cost of introducing a request-scoped dependency and where a stateless singleton is simpler.

[Reference](https://docs.nestjs.com/providers)
