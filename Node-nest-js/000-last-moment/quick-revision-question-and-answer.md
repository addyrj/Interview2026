# Quick Revision Q&A

## Important scenario Q&A

**Q. The interviewer asks for a Node performance story. Which evidence makes it credible?**

**A.** Show the workload, a latency or resource signal, the profile or trace locating the issue and a comparison after the fix.

## [NestJS Quick Revision — Top Concepts Cheatsheet](../quick-revision/nestjs-cheatsheet.md)

**Q. Predict the outcomes and explain the behavior shown below.**

```typescript
// Q1: What is the difference between @Module imports and providers?
// providers: classes that live IN this module (injectable within module)
// imports: other modules whose exports become available in this module
// exports: make this module's providers available to importers

// Q2: What causes "Nest can't resolve dependencies" error?
// 1. Missing @Injectable() on the class
// 2. Not listed in module's providers
// 3. Not exported from the module that owns it
// 4. Circular dependency (use forwardRef())

// Q3: What is the ExecutionContext?
// Wraps request context, supports multiple transports:
// context.switchToHttp().getRequest()  → Express request
// context.switchToWs().getData()       → WebSocket data
// context.switchToRpc().getData()      → Microservice data
// context.getHandler()                 → decorated method
// context.getClass()                   → controller class

// Q4: Exception response codes:
// NotFoundException (404), BadRequestException (400)
// UnauthorizedException (401), ForbiddenException (403)
// ConflictException (409), InternalServerErrorException (500)

// Q5: Test a NestJS service:
const module = await Test.createTestingModule({
  providers: [
    UsersService,
    { provide: getRepositoryToken(User), useValue: { findOne: jest.fn() } },
  ],
}).compile();
const service = module.get<UsersService>(UsersService);
```

## [Node.js Quick Revision — Top Concepts Cheatsheet](../quick-revision/nodejs-cheatsheet.md)

**Q. Predict the outcomes and explain the behavior shown below.**

```javascript
// Q1: Output of this code?
setTimeout(() => console.log(1), 0);
Promise.resolve().then(() => console.log(2));
process.nextTick(() => console.log(3));
console.log(4);
// Answer: 4 → 3 → 2 → 1

// Q2: Why does Node.js scale better than traditional servers?
// Traditional: 1 thread per request × 1MB = 1GB RAM for 1000 requests
// Node.js: Event Loop handles 1000 concurrent requests on 1 thread + libuv pool
// Key: I/O delegated to libuv thread pool → JS thread never blocks

// Q3: What blocks the Event Loop?
// ❌ fs.readFileSync, JSON.parse(hugeString), bcrypt.hashSync
// ❌ long for loops, regex on huge strings, crypto without async
// ✅ Fix: async APIs, Worker Threads for CPU work, streaming for large data

// Q4: Difference between process.nextTick and setImmediate?
// nextTick: runs before current phase ends (microtask)
// setImmediate: runs in CHECK phase (after POLL)
// nextTick → higher priority → runs first

// Q5: What is the libuv thread pool?
// Default 4 threads, handles: fs I/O, DNS, crypto, zlib
// Your JS runs on 1 thread; blocking I/O delegated to pool
// Increase: UV_THREADPOOL_SIZE=16 node app.js (max useful = CPU cores)
```
