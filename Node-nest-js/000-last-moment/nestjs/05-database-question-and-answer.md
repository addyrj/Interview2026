# Database Q&A

## Important scenario Q&A

**Q. A Nest transaction commits one update outside its session. What was wrong?**

**A.** A repository accessed a default connection instead of the transaction-bound manager or session. Pass the transaction boundary explicitly and test rollback across both writes.

## [96. TypeORM Basics in NestJS](../../nestjs/05-database/96-typeorm-basics.md)

**Q1. What is an ORM and why use TypeORM over raw SQL?**

**A.** ORM (Object-Relational Mapper) maps database tables to TypeScript classes. TypeORM benefits: (1) Type safety — TypeScript knows entity shape, IDE autocompletion; (2) No SQL string concatenation — eliminates SQL injection risk; (3) Relations — define `@OneToMany`, `@ManyToOne` and TypeORM handles JOINs; (4) Migrations — track schema changes as code, apply/rollback; (5) Database agnostic — switch from MySQL to PostgreSQL by changing `type` config. Trade-off: complex queries may be harder to express than raw SQL, and generated SQL can be suboptimal (use QueryBuilder for control).

**Q2. What is `TypeOrmModule.forFeature()` used for?**

**A.** `TypeOrmModule.forFeature([User, Order])` registers specific entities for the current module and provides their repositories for DI injection. Without `forFeature`, `@InjectRepository(User)` in that module's services would fail. `forRoot()` sets up the global database connection. `forFeature()` scopes specific entity repositories to a module. Each module that needs to work with `User` must import `TypeOrmModule.forFeature([User])` in its imports (unless you use a global repository — less common).

**Q3. How do you handle transactions in NestJS with TypeORM?**

**A.** Inject `DataSource` with `@InjectDataSource()`. Use `dataSource.transaction(async manager => {...})` — all operations inside use the same DB transaction. If any operation throws, the entire transaction rolls back. Inside the callback: use `manager.save()`, `manager.findOne()`, etc. (not the regular repository). For pessimistic locking (prevent race conditions): `manager.findOne(Product, { lock: { mode: 'pessimistic_write' } })` → SELECT FOR UPDATE. Essential for: financial transfers, inventory decrement, order placement.

**Q4. What is the N+1 problem and how do you fix it with TypeORM?**

**A.** N+1 problem: you fetch N records (1 query), then for each record fetch a related entity (N queries) = N+1 total queries. Example: fetch 100 orders (1 query) + fetch user for each order (100 queries) = 101 queries. TypeORM fix: `relations: ['user']` in `find()` options → generates LEFT JOIN → 1 query total. With QueryBuilder: `.leftJoinAndSelect('order.user', 'user')`. Avoid lazy loading relations in TypeORM (deprecated in v0.3+) — it generates a query per access (N+1). Always eager-load what you need.

**Q5. What is the difference between `@Column({ select: false })` and `@Exclude()`?**

**A.** `@Column({ select: false })`: TypeORM-level — column is excluded from all `SELECT *` queries by default. To include it, must explicitly select: `userRepo.findOne({ where: { id }, select: { passwordHash: true, email: true } })`. Good for: sensitive columns you never want accidentally returned. `@Exclude()` from `class-transformer`: serialization-level — the field is in the entity object but excluded when `ClassSerializerInterceptor` serializes the response to JSON. Works for: excluding from API responses while still being able to use the value in business logic. Use both for passwords: `select: false` (no accidental DB fetch) + `@Exclude()` (no accidental JSON response).

**Q. Tricky interview question**

**Q: What is the difference between `save()`, `insert()`, and `update()` in TypeORM?**

**A.**

- `save(entity)`: INSERT if no `id`/primary key, UPDATE if entity has an `id`. Runs entity hooks (`@BeforeInsert`, `@BeforeUpdate`). Loads entity from DB first if updating (to merge). Slower but safe.
- `insert(data)`: Raw INSERT only. No hooks. No load-before-save. Faster for bulk inserts. Throws on duplicate key.
- `update(id, partialEntity)`: Raw UPDATE by id. No hooks. No entity load. Fastest for partial updates. Won't cascade.
- `save()` for most cases (includes hooks, handles upsert). `insert()` + `update()` for performance-critical paths where hooks aren't needed.
