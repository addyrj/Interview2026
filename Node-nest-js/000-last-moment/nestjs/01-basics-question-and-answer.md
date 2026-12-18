# Basics Q&A

## Important scenario Q&A

**Q. A Nest application compiles but fails before listening. What does that suggest?**

**A.** Read the bootstrap error and inspect configuration, provider tokens and initialization. Test that intended invalid settings fail clearly.

## [01. What is NestJS?](../../nestjs/01-basics/01-what-is-nestjs.md)

**Q1. What is NestJS and how is it different from Express?**

**A.** NestJS is a TypeScript framework built on top of Express (or Fastify) that adds: enforced architecture (Module/Controller/Service), built-in Dependency Injection, decorators-based routing, built-in validation/serialization, and Angular-like patterns. Express is a minimal, unopinionated HTTP framework. NestJS solves Express's biggest weakness at scale: no enforced structure leads to inconsistent code across teams. NestJS adds architectural guardrails, making large codebases maintainable. Trade-off: more opinionated, higher learning curve, slight performance overhead from abstractions.

**Q2. What are the 3 core building blocks of NestJS?**

**A.** Modules** (`@Module`): organizational units that group related functionality. Each module declares its controllers, providers, imports, and exports. `AppModule` is the root. **Controllers** (`@Controller`): handle HTTP requests. Decorated with `@Get`, `@Post`, etc. Thin — only handle routing and calling services. **Providers/Services** (`@Injectable`): contain business logic. Injected via constructor. Can be: services, repositories, factories, helpers. The DI container creates and manages their lifecycle.

**Q3. What is the NestJS request lifecycle? (Which things run in order?)**

**A.** Order: (1) **Middleware** — runs first (like Express middleware), before guards. (2) **Guards** — authentication/authorization check (`canActivate()`). (3) **Interceptors** (before) — before handler (logging, transform request). (4) **Pipes** — validate/transform parameters and body. (5) **Controller Handler** — actual route handler method. (6) **Interceptors** (after) — after handler (transform response, logging). (7) **Exception Filters** — catch exceptions thrown anywhere in the chain. Applies to all requests.

**Q4. How do you run NestJS in production?**

**A.** (1) Build: `npm run build` → compiles TypeScript to `dist/`. (2) Start: `node dist/main.js` or `npm run start:prod`. (3) Process manager: `pm2 start dist/main.js --name api` for auto-restart, clustering. (4) Docker: multi-stage build — build stage (tsc) + production stage (copy dist, node_modules prod only). (5) Environment: `ConfigModule.forRoot({ envFilePath: '.env' })` for env vars. (6) Helmet + CORS: `app.use(helmet())` in main.ts. (7) Graceful shutdown: `app.enableShutdownHooks()` for SIGTERM handling.

**Q5. How do you test a NestJS service?**

**A.** Use `@nestjs/testing`'s `Test.createTestingModule()`. Create a testing module with the service and mock its dependencies. Example:
```typescript
const module = await Test.createTestingModule({
  providers: [
    UsersService,
    { provide: getRepositoryToken(User), useValue: mockRepository },
  ],
}).compile();
const service = module.get<UsersService>(UsersService);
```
This replaces real TypeORM repository with a mock, so tests don't hit the database. `mockRepository` is a plain object with jest spy functions. E2E tests use `supertest` with a real HTTP server.

**Q. Tricky interview question**

**Q: What is the difference between `@Module` imports and providers? When do you use each?**

**A.** `providers` — declares services (injectables) that belong to THIS module and can be injected within this module. `imports` — imports other MODULES whose exported providers become available in this module. `exports` — makes this module's providers available to other modules that import this module.

Example: `TypeOrmModule.forFeature([User])` goes in `imports` (it's a module that provides `UserRepository`). `UsersService` goes in `providers` (it's a service defined in this module). If `OrdersModule` needs `UsersService`, `UsersModule` must `exports: [UsersService]` AND `OrdersModule` must `imports: [UsersModule]`.

## [02. NestJS vs Express.js](../../nestjs/01-basics/02-nestjs-vs-express-js.md)

**Q. What is the main interview takeaway from NestJS vs Express.js?**

**A.** Nest adds modules, dependency injection and a structured request pipeline on top of an HTTP adapter. Express exposes routing and middleware primitives directly.

**Q. What scenario can you use to practise this topic?**

**A.** Describe the cost of introducing framework conventions to a small service and their value for a larger team.

[Reference](https://docs.nestjs.com/first-steps)

## [03. NestJS vs Fastify](../../nestjs/01-basics/03-nestjs-vs-fastify.md)

**Q. What is the main interview takeaway from NestJS vs Fastify?**

**A.** Nest is the application framework and Fastify can be its HTTP adapter. The underlying adapter affects compatibility with middleware, plugins and response APIs.

**Q. What scenario can you use to practise this topic?**

**A.** Give one example of a provider that is portable and one Express-specific response helper that is not.

[Reference](https://docs.nestjs.com/first-steps)

## [04. NestJS Architecture Overview](../../nestjs/01-basics/04-nestjs-architecture-overview.md)

**Q. What is the main interview takeaway from NestJS Architecture Overview?**

**A.** Modules define dependency boundaries. Controllers handle transport and providers hold application logic.

**Q. What scenario can you use to practise this topic?**

**A.** Sketch main.ts → AppModule → OrdersController → OrdersService and show where a fake repository would be substituted.

[Reference](https://docs.nestjs.com/first-steps)

## [05. Angular-inspired Architecture in NestJS](../../nestjs/01-basics/05-angular-inspired-architecture-in-nestjs.md)

**Q. What is the main interview takeaway from Angular-inspired Architecture in NestJS?**

**A.** Nest borrows Angular-style decorators, modules and injection. These conventions organize server applications whose lifecycles differ from browser components.

**Q. What scenario can you use to practise this topic?**

**A.** Explain why a controller can share a singleton provider across requests.

[Reference](https://docs.nestjs.com/first-steps)

## [06. TypeScript in NestJS — Why Mandatory](../../nestjs/01-basics/06-typescript-in-nestjs-why-mandatory.md)

**Q. What is the main interview takeaway from TypeScript in NestJS — Why Mandatory?**

**A.** Nest commonly uses TypeScript for decorators, design-time types and developer tooling. TypeScript types alone are erased and cannot validate incoming data.

**Q. What scenario can you use to practise this topic?**

**A.** Distinguish a compile-time DTO type from runtime validation applied at the API boundary.

[Reference](https://docs.nestjs.com/first-steps)

## [07. Decorators — Complete Guide](../../nestjs/01-basics/07-decorators-complete-guide.md)

**Q. What is the main interview takeaway from Decorators — Complete Guide?**

**A.** A decorator attaches framework metadata or wraps a declaration according to its implementation.

**Q. What scenario can you use to practise this topic?**

**A.** Explain how routing metadata on a controller method is read during application initialization.

[Reference](https://docs.nestjs.com/first-steps)

## [08. Decorators — Class, Method, Property, Parameter](../../nestjs/01-basics/08-decorators-class-method-property-parameter.md)

**Q. What is the main interview takeaway from Decorators — Class, Method, Property, Parameter?**

**A.** Classes, methods, properties and parameters serve different metadata targets.

**Q. What scenario can you use to practise this topic?**

**A.** Assign Controller, Get, validation decorators and Param to their appropriate targets in a sample route.

[Reference](https://docs.nestjs.com/first-steps)

## [09. Metadata + Reflect Metadata](../../nestjs/01-basics/09-metadata-reflect-metadata.md)

**Q. What is the main interview takeaway from Metadata + Reflect Metadata?**

**A.** Reflection can expose decorator and design metadata where tooling emits it. Interfaces do not become runtime injection tokens.

**Q. What scenario can you use to practise this topic?**

**A.** Choose an explicit token for a repository interface and explain why the injector needs it.

[Reference](https://docs.nestjs.com/first-steps)

## [10. Installing NestJS CLI](../../nestjs/01-basics/10-installing-nestjs-cli.md)

**Q. What is the main interview takeaway from Installing NestJS CLI?**

**A.** Use the official CLI or existing repository scripts with an explicit project-supported version.

**Q. What scenario can you use to practise this topic?**

**A.** Explain when you would pin a generator version in an automated bootstrap rather than using a global installation.

[Reference](https://docs.nestjs.com/first-steps)

## [11. Creating First NestJS Project](../../nestjs/01-basics/11-creating-first-nestjs-project.md)

**Q. What is the main interview takeaway from Creating First NestJS Project?**

**A.** A new Nest app normally includes an entry point, root module and starter controller or service.

**Q. What scenario can you use to practise this topic?**

**A.** Show how to start an app, call its first route and run its initial test.

[Reference](https://docs.nestjs.com/first-steps)

## [12. NestJS Project Structure](../../nestjs/01-basics/12-nestjs-project-structure.md)

**Q. What is the main interview takeaway from NestJS Project Structure?**

**A.** Group domain features in modules with controllers, providers and tests. Keep infrastructure boundaries visible.

**Q. What scenario can you use to practise this topic?**

**A.** Propose a layout for orders and inventory in which each module owns its interfaces.

[Reference](https://docs.nestjs.com/first-steps)

## [13. main.ts — Entry Point](../../nestjs/01-basics/13-main-ts-entry-point.md)

**Q. What is the main interview takeaway from main.ts — Entry Point?**

**A.** The entry point creates the Nest application, installs process-wide configuration, and starts the listener.

**Q. What scenario can you use to practise this topic?**

**A.** Point to where global validation, shutdown handling and the listen port belong.

[Reference](https://docs.nestjs.com/first-steps)

## [14. AppModule — Root Module](../../nestjs/01-basics/14-appmodule-root-module.md)

**Q. What is the main interview takeaway from AppModule — Root Module?**

**A.** AppModule is the root of the module graph. It wires top-level features and configuration.

**Q. What scenario can you use to practise this topic?**

**A.** Explain what belongs in the root module versus a domain module.

[Reference](https://docs.nestjs.com/first-steps)

## [15. NestJS Bootstrap Process](../../nestjs/01-basics/15-nestjs-bootstrap-process.md)

**Q. What is the main interview takeaway from NestJS Bootstrap Process?**

**A.** Bootstrap builds the container, resolves modules and providers, initializes the application and then listens.

**Q. What scenario can you use to practise this topic?**

**A.** Explain how a missing provider can prevent startup before any request is accepted.

[Reference](https://docs.nestjs.com/first-steps)

## [16. NestJS vs Express — Real Difference](../../nestjs/01-basics/16-nestjs-vs-express-real-difference.md)

**Q. What is the main interview takeaway from NestJS vs Express — Real Difference?**

**A.** Express code often composes functions and middleware directly. Nest makes the application graph and transport boundaries explicit.

**Q. What scenario can you use to practise this topic?**

**A.** Sketch how you would migrate one Express route without moving business logic into the new controller.

[Reference](https://docs.nestjs.com/first-steps)

## [17. platform-express vs platform-fastify](../../nestjs/01-basics/17-platform-express-vs-platform-fastify.md)

**Q. What is the main interview takeaway from platform-express vs platform-fastify?**

**A.** Changing adapters affects platform middleware and raw request or response types.

**Q. What scenario can you use to practise this topic?**

**A.** List integration tests you would run before switching an Express-backed app to Fastify.

[Reference](https://docs.nestjs.com/first-steps)

## [18. Hot Reload in NestJS](../../nestjs/01-basics/18-hot-reload-in-nestjs.md)

**Q. What is the main interview takeaway from Hot Reload in NestJS?**

**A.** Development watch mode restarts or rebuilds the process when source files change. Durable state belongs outside the watched process.

**Q. What scenario can you use to practise this topic?**

**A.** Explain why a local in-memory cache resets after a development restart.

[Reference](https://docs.nestjs.com/first-steps)

## [19. NestJS CLI Commands](../../nestjs/01-basics/19-nestjs-cli-commands.md)

**Q. What is the main interview takeaway from NestJS CLI Commands?**

**A.** CLI commands cover generation, development start and build. Prefer named package scripts so everyone runs the same commands.

**Q. What scenario can you use to practise this topic?**

**A.** Show how a consistent command set reduces CI and onboarding drift.

[Reference](https://docs.nestjs.com/first-steps)

## [20. NestJS Config + .env Setup](../../nestjs/01-basics/20-nestjs-config-env-setup.md)

**Q. What is the main interview takeaway from NestJS Config + .env Setup?**

**A.** Load configuration through a deliberate module and validate required values early. Keep real secrets outside source control.

**Q. What scenario can you use to practise this topic?**

**A.** Fail startup in a test when the database endpoint is missing and keep secret values out of diagnostics.

[Reference](https://docs.nestjs.com/first-steps)
