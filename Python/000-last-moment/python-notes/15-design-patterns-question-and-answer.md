# Design Patterns Q&A

## Important scenario Q&A

**Q. A service needs a new shipping provider with different error codes. How do you avoid branching everywhere?**

**A.** Use adapters behind a stable contract and map provider errors to typed outcomes. Run the same fixtures against each adapter.

## [421. Design Patterns in Python — Complete Guide](../../python-notes/15-design-patterns/421-design-patterns-python.md)

**Q1. What is the Singleton pattern and when should you avoid it?**

**A.** Singleton ensures only one instance of a class. In Python: module-level objects ARE singletons (`import config; config.db_url` — same object everywhere). Avoid Singletons when: (1) Testing is hard — global state makes tests depend on each other. (2) Concurrency — shared mutable state needs locking. (3) Violates single responsibility — Singleton is both "create me once" AND the actual class logic. Prefer DI: inject the single instance as a dependency rather than accessing it globally.

**Q2. How does Python simplify the Strategy pattern vs Java?**

**A.** Java requires: Strategy interface + concrete classes. Python: just pass a function (functions are first-class). Instead of `classifier.set_strategy(new GPT4Strategy())`, Python: `classify_fn = gpt4_classify; result = await classify_fn(product)`. Even simpler: `classifier = TariffClassifier(strategy=gpt4_classify)` where `strategy` is just a callable. Type hint: `strategy: Callable[[str], Awaitable[dict]]`. Eliminates the class overhead for simple strategies — use classes when strategies have state.

**Q3. What is Dependency Injection and how does FastAPI implement it?**

**A.** DI means: instead of a class creating its own dependencies, they're provided from outside. FastAPI uses `Depends()`: `def endpoint(service: Service = Depends(get_service))` — FastAPI calls `get_service()` and injects the result. Benefits: (1) Testability — override with `app.dependency_overrides[get_service] = lambda: fake_service`. (2) Lifecycle management — `yield`-based dependencies auto-cleanup. (3) Scoping — `Depends(get_db)` creates one DB session per request automatically. (4) Composability — dependencies can have their own dependencies.

**Q4. Explain the Observer pattern and give a FastAPI example.**

**A.** Observer: subject maintains list of observers; notifies all on state change. FastAPI example: BackgroundTasks is a lightweight observer. Full implementation: `EventBus` class with `subscribe/publish` — user registration publishes `"user.registered"`, email service and analytics service subscribed. More formal: use domain events (`@dataclass UserRegistered(domain_event: True)`), collect events in service layer, dispatch after transaction commits. Libraries: `fastapi-events`, `pydantic-events`, or just a simple dict-based event bus.

**Q5. What is the difference between Factory Method and Abstract Factory?**

**A.** Factory Method**: one method that creates one product. Override in subclass to change what product is created. `create_storage("s3")` → returns S3Storage. **Abstract Factory**: creates a **family of related products**. Example: `CloudFactory` that creates `S3Storage + CloudQueue + CloudCache` together — all for AWS or all for GCP. Python implementation: `factory = AWSFactory(); storage = factory.create_storage(); queue = factory.create_queue()`. In Python, often a class with multiple factory methods or a module with related creation functions — no need for formal Abstract Factory class hierarchy.

**Q. Tricky interview question**

**Q**: Why is the Repository pattern valuable in FastAPI apps?

**A.** Three reasons: (1) **Testability** — swap `PostgresTariffRepository` with `InMemoryTariffRepository` in tests, no DB setup needed. (2) **Separation of concerns** — endpoint code doesn't know HOW data is fetched (SQL, NoSQL, cache) — just calls `repo.get_by_code()`. (3) **Flexibility** — switch from PostgreSQL to MongoDB by implementing the same interface. With FastAPI's `dependency_overrides`, swapping repos for tests is one line of code.

## [422. Factory Pattern](../../python-notes/15-design-patterns/422-factory-pattern.md)

**Q1. What is the difference between Simple Factory, Factory Method and Abstract Factory?**

**A.** Simple factory is one function with a switch. Factory Method lets subclasses decide which product to create (`create()` overridden). Abstract Factory creates whole families of related objects (see topic 423).

**Q2. Why use a factory instead of calling constructors directly?**

**A.** It centralizes creation logic and configuration, hides concrete classes, and lets you swap implementations (including fakes in tests) without editing callers (Open/Closed principle).

**Q3. Is `@classmethod` constructor like `datetime.fromisoformat` a factory?**

**A.** Yes. Alternative constructors implemented as classmethods are the Pythonic factory methods.

**Q4. How do you add a new product without changing factory code?**

**A.** Use a registry plus a decorator (or entry points / plugin discovery), as in the advanced example. Products register themselves on import.

**Q5. Do you need factories in Python as much as in Java?**

**A.** Less. Classes are first-class values and functions are flexible, so a dict of classes or a plain function is often enough. Use a formal factory only when creation logic is non-trivial.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __init__(self, v):
        self.v = v

def make(cls=A, items=[]):
    items.append(cls(len(items)))
    return items

print(len(make()))
print(len(make()))
print([o.v for o in make()])
```

**A.** `1`, `2`, `[0, 1, 2]`. The default `items=[]` is created once when the function is defined (mutable default argument), so all calls share the same list. A factory must never use a mutable default; use `items: list | None = None` and create a new list inside.

## [423. Abstract Factory](../../python-notes/15-design-patterns/423-abstract-factory.md)

**Q1. What is the difference between Factory and Abstract Factory?**

**A.** A Factory creates ONE kind of product. An Abstract Factory creates a FAMILY of related products and guarantees they are compatible. Abstract Factory is often implemented with several factory methods.

**Q2. When do you need Abstract Factory in Python?**

**A.** When two or more related objects must vary together: payment client + verifier, DB connection + query builder, UI widgets per theme. If only one object varies, a function or dict registry is enough.

**Q3. How does it support testing?**

**A.** You pass a fake factory (FakeGateway) that returns in-memory products. Production code stays the same, tests run without network. In FastAPI use `dependency_overrides`.

**Q4. What is the drawback?**

**A.** Many classes: every new product type must be added to the abstract factory and to every concrete factory. Adding a new family is easy; adding a new product kind is hard.

**Q5. Can Python do this without classes?**

**A.** Yes. A dict of callables or a module per family works. `Protocol` gives type checking without inheritance. Use classes only when the structure helps readers.

**Q. Tricky interview question**

```python
# What will this output?
from abc import ABC, abstractmethod
class Factory(ABC):
    @abstractmethod
    def make(self) -> str: ...
class Half(Factory):
    pass                                      # forgot make()
try:
    Half()
except TypeError as e:
    print(e)
print(Factory.__abstractmethods__)
```

**A.** Instantiating `Half()` raises `TypeError: Can't instantiate abstract class Half without an implementation for abstract method 'make'` (Python 3.12+ wording; older versions say 'with abstract method make'). The error appears at instantiation, not at class definition. The second print shows `frozenset({'make'})`: Python tracks unimplemented abstract names in `__abstractmethods__`.

## [424. Builder Pattern](../../python-notes/15-design-patterns/424-builder-pattern.md)

**Q1. When should you use Builder instead of keyword arguments?**

**A.** When construction has several steps, validation across fields, or optional parts that depend on each other (queries, prompts, HTTP requests). For plain optional values, dataclass defaults and keyword arguments are simpler.

**Q2. Why return `self` from each method?**

**A.** It enables fluent chaining: `b.a().b().c().build()`. It is only a convenience; the pattern still works with separate statements.

**Q3. Why should the product be immutable?**

**A.** After `build()` nobody should change it by accident, and the builder can be reused. A frozen dataclass or tuple prevents shared-state bugs.

**Q4. What is a Director?**

**A.** In the classic GoF version, a Director class knows the recipe (which steps to call). In Python we usually skip it and write a plain function such as `make_standard_query(builder)`.

**Q5. How does Builder differ from Factory?**

**A.** A Factory returns a finished object in one call. A Builder constructs it over many calls and returns it at the end. Factory answers 'which class?'; Builder answers 'how to assemble?'.

**Q. Tricky interview question**

```python
# What will this output?
class B:
    def __init__(self): self.items = []
    def add(self, x): self.items.append(x); return self
    def build(self): return self.items        # returns internal list
b = B()
first = b.add("a").build()
second = b.add("b").build()
print(first, first is second)
```

**A.** Output: `['a', 'b'] True`. `build()` returns the builder's own internal list, not a copy. `first` and `second` are the same list object, so after the second `add('b')` the 'earlier product' also contains `'b'`. Fix: return `list(self.items)` or a tuple/frozen dataclass.

## [425. Observer Pattern](../../python-notes/15-design-patterns/425-observer-pattern.md)

**Q1. What problem does Observer solve?**

**A.** It decouples the code that produces an event from the code that reacts to it. New reactions are added without changing the producer.

**Q2. Observer vs Pub/Sub?**

**A.** Observer: subject holds the observers directly (same process). Pub/Sub: a broker sits between publishers and subscribers using topics, often across processes (Redis, Kafka).

**Q3. What happens if a handler raises?**

**A.** In a naive loop the remaining handlers never run. Production buses wrap each call in try/except, log, and optionally retry or send to a dead-letter queue.

**Q4. How do you avoid memory leaks?**

**A.** A bus that stores bound methods keeps those objects alive. Return an unsubscribe function, or store `weakref.WeakMethod` references.

**Q5. Are observers called synchronously?**

**A.** In the simple version yes, so a slow observer slows the publisher. Use async handlers, threads, `BackgroundTasks` or a queue for slow work.

**Q. Tricky interview question**

```python
# What will this output?
subs = []
def a(): print("a"); subs.remove(a)           # unsubscribes itself
def b(): print("b")
def c(): print("c")
subs += [a, b, c]
for f in subs: f()
print(len(subs))
```

**A.** Output: `a`, `c`, `2`. Handler `a` removes itself from the list while the `for` loop is iterating it. The list shifts left, the iterator's index moves to position 1 which is now `c`, so `b` is silently skipped. Looping over `list(subs)` fixes it.

## [426. Strategy Pattern](../../python-notes/15-design-patterns/426-strategy-pattern.md)

**Q1. What is Strategy in one line?**

**A.** Different algorithms behind one interface, selectable at runtime.

**Q2. Strategy vs if/else?**

**A.** if/else is fine for 2 stable cases. Strategy wins when cases grow, change independently, or need separate tests and configuration.

**Q3. Do I need classes for Strategy in Python?**

**A.** No. A function is a strategy. Use classes (with `Protocol`) when a strategy has state or configuration like `Standard(per_km=0.5)`.

**Q4. Strategy vs State pattern?**

**A.** Strategy: the caller chooses the algorithm, which rarely changes during the object's life. State: the object changes its own behaviour as its internal state changes.

**Q5. Where does Python already use Strategy?**

**A.** `sorted(key=...)`, `max(key=...)`, `json.dumps(default=...)`, logging handlers/formatters, and `asyncio` event loop policies.

**Q. Tricky interview question**

```python
# What will this output?
strategies = {}
for rate in (10, 20):
    strategies[rate] = lambda p: p - p * rate / 100   # late binding
print(strategies[10](100), strategies[20](100))
```

**A.** Output: `80.0 80.0`. Both lambdas look up the variable `rate` when they are CALLED, not when they are created. After the loop `rate` is 20, so both subtract 20%. Fix with `lambda p, r=rate: ...` or `functools.partial`, or create the lambda inside a helper function.

## [427. Decorator Pattern](../../python-notes/15-design-patterns/427-decorator-pattern.md)

**Q1. What is the Decorator pattern?**

**A.** A wrapper with the same interface as the wrapped object that adds behaviour before or after delegating. Wrappers can be stacked in any order.

**Q2. Decorator pattern vs Python `@decorator`?**

**A.** `@` is syntax for applying a function that takes a function and returns a function. It is one implementation of the pattern. The pattern also covers wrapping objects (`SmsDecorator(inner)`).

**Q3. Why use `functools.wraps`?**

**A.** It copies `__name__`, `__doc__`, `__module__` and sets `__wrapped__`, so debugging, logging, introspection, and FastAPI signature detection still work.

**Q4. How do you write a decorator with arguments?**

**A.** Three layers: `retry(times)` returns `deco(fn)` which returns `wrapper(*args)`. `@retry(3)` calls the outer function first.

**Q5. In what order do stacked decorators execute?**

**A.** Applied bottom-up (closest to the function first); at call time the top (outermost) wrapper runs first and calls inward.

**Q. Tricky interview question**

```python
# What will this output?
def deco(f):
    def wrapper(*a, **k):
        return f(*a, **k)
    return wrapper
def tag(name):
    def d(f):
        print("applying", name)
        return f
    return d
@deco
def hello():
    "doc"
@tag("outer")
@tag("inner")
def x(): pass
print(hello.__name__, hello.__doc__)
```

**A.** Output: `applying inner`, `applying outer`, then `wrapper None`. Decorators are applied bottom-up, so `inner` runs first at definition time. Because `deco` did not use `functools.wraps`, `hello.__name__` is `'wrapper'` and the docstring is `None` (`wrapper` has none). At call time the order reverses: the outermost wrapper runs first.

## [428. Command Pattern](../../python-notes/15-design-patterns/428-command-pattern.md)

**Q1. What are the parts of the Command pattern?**

**A.** Command (execute/undo), Receiver (does the real work, e.g. Wallet), Invoker (runs commands and keeps history), and Client (creates commands).

**Q2. How do you implement undo/redo?**

**A.** Keep two stacks. On run: execute, push to `done`, clear `redo`. On undo: pop from `done`, call `undo()`, push to `redo`. On redo: pop from `redo`, call `execute()`, push to `done`.

**Q3. Command vs Strategy?**

**A.** Strategy swaps HOW something is done (an algorithm). Command packages WHAT to do (an action with arguments) so it can be delayed, queued, or reversed.

**Q4. Why is Command useful for task queues?**

**A.** A command is serializable data (name + arguments). Celery stores it in Redis/RabbitMQ and a worker runs it later, possibly with retries.

**Q5. What about operations that cannot be undone?**

**A.** Sending an email cannot be un-sent. Either mark the command non-undoable, or make `undo()` do a compensating action (send a correction, issue a refund).

**Q. Tricky interview question**

```python
# What will this output?
text = "Hello"
s = ""                                        # command appended empty string
print(repr(text[: -len(s)]))
```

**A.** Output: `''` (empty string). `-len(s)` with `s = ''` is `-0`, which is `0`, so `text[:0]` is an empty slice. An `undo()` written as `text[:-len(s)]` therefore wipes the whole document when the appended string was empty. Use `text[: len(text) - len(s)]` or store the previous text in the command (a memento).

## [429. Repository Pattern](../../python-notes/15-design-patterns/429-repository-pattern.md)

**Q1. What is the Repository pattern?**

**A.** A class that acts like an in-memory collection of domain objects but persists them in a database. It isolates storage code from business logic.

**Q2. Repository vs DAO?**

**A.** DAO mirrors tables/operations on one table. Repository speaks the domain language (`by_email`, `active_users`) and may combine several tables to return one aggregate.

**Q3. Is Repository needed with an ORM like SQLAlchemy?**

**A.** Not always. A session is already a unit of work. Add repositories when you want to test without a DB, hide queries, or may switch storage. For small CRUD apps it is extra code.

**Q4. Where do transactions live?**

**A.** Not inside each repository method. Use a Unit of Work or the request-scoped session: commit once at the end of the use case so several repository calls succeed or fail together.

**Q5. How do you test with it?**

**A.** Unit tests use `FakeRepo`; a few integration tests run `SqlRepo` against SQLite or a Postgres container to prove the real queries work.

**Q. Tricky interview question**

```python
# What will this output?
class Repo:
    def __init__(self): self.d = {1: {"name": "Asha"}}
    def get(self, i): return self.d[i]        # returns the stored object itself
r = Repo()
u = r.get(1)
u["name"] = "HACKED"                          # no save() call
print(r.get(1))
```

**A.** Output: `{'name': 'HACKED'}`. The repository handed out a reference to its internal dict, not a copy. The caller changed it without calling any save method, so the 'database' was modified silently. A real database would not behave this way, so tests using such a fake can pass while production fails. Return copies or immutable objects.

## [430. Dependency Injection Pattern](../../python-notes/15-design-patterns/430-dependency-injection-pattern.md)

**Q1. What is Dependency Injection?**

**A.** Giving an object its collaborators from outside (constructor, parameter, or framework) instead of letting it create or look them up itself.

**Q2. Dependency Injection vs Dependency Inversion?**

**A.** Inversion is the principle: depend on abstractions, not concrete classes (the D in SOLID). Injection is the technique that supplies the concrete object at runtime.

**Q3. Types of injection?**

**A.** Constructor injection (most common, makes requirements explicit), setter/attribute injection, and parameter/method injection (FastAPI `Depends`).

**Q4. What is a composition root?**

**A.** The one place near program start (`main`, FastAPI `lifespan`, a `build_checkout()` function) where real objects are created and connected. Business code never builds dependencies.

**Q5. Do you need a DI container in Python?**

**A.** Rarely. Manual wiring plus FastAPI `Depends` handle most apps. Containers help when the object graph is large; they add magic and indirection.

**Q. Tricky interview question**

```python
# What will this output?
import itertools
tick = itertools.count()
def now() -> int: return next(tick)
class Service:
    def __init__(self, stamp: int = now()):   # default evaluated once, at definition
        self.stamp = stamp
print(Service().stamp, Service().stamp, Service(now()).stamp)
```

**A.** Output: `0 0 1`. The default `stamp=now()` is evaluated once, when `def __init__` runs at class creation (counter is 0). Both `Service()` calls reuse that same 0. `Service(now())` evaluates `now()` at the call site and gets 1. Default arguments are evaluated at definition time, so never put `datetime.now()` or other runtime values there.

## [431. MVC Pattern](../../python-notes/15-design-patterns/431-mvc-pattern.md)

**Q1. What does each letter in MVC mean?**

**A.** Model: data and business rules. View: presentation (HTML, JSON, text). Controller: handles input, calls the model, picks the view.

**Q2. MVC vs MVT in Django?**

**A.** Django calls the Model 'Model', the View-as-presentation 'Template', and the Controller 'View'. The framework itself acts as the controller by routing URLs. Same idea, different names.

**Q3. Is FastAPI MVC?**

**A.** Not by design, but you can structure it that way: routers (controller), services/repositories (model layer), Pydantic response models and templates (view).

**Q4. What is a fat controller and why is it bad?**

**A.** A controller containing business logic or SQL. It is hard to test and reuse (a CLI cannot call it). Move logic to services/models.

**Q5. MVC vs MVP vs MVVM?**

**A.** MVC: controller picks the view. MVP: a presenter updates a passive view. MVVM: a view-model exposes bindable state that the view observes (used in frontend frameworks).

**Q. Tricky interview question**

```python
# What will this output?
class Controller:
    db = {}                                   # class-level: shared!
    def add(self, k, v): self.db[k] = v
a, b = Controller(), Controller()
a.add(1, "x")
print(b.db)
```

**A.** Output: `{1: 'x'}`. `db = {}` is a class attribute, so `a` and `b` share one dict. `a.add(1, 'x')` mutates that shared dict, and `b.db` sees it. Create mutable state in `__init__` (or inject it). This is the same shared-state trap as mutable default arguments.

## [432. CQRS in Python](../../python-notes/15-design-patterns/432-cqrs-in-python.md)

**Q1. What is CQRS?**

**A.** Separating commands (change state, return nothing or an id) from queries (return data, change nothing). In full CQRS the write and read models are different and the read model is built from events.

**Q2. CQRS vs CRUD?**

**A.** CRUD uses one model for create/read/update/delete. CQRS uses different models and paths for writes and reads, which helps when read and write needs differ greatly.

**Q3. What is eventual consistency?**

**A.** The read model is updated after the write completes, so for a short time a query can return old data. Design the UI for it (show 'processing', or read-your-writes from the write side).

**Q4. CQRS vs Event Sourcing?**

**A.** Independent ideas often used together. Event sourcing stores state as a sequence of events; CQRS separates read and write models. You can do CQRS with a normal write database.

**Q5. When is CQRS a bad idea?**

**A.** Simple CRUD apps, small teams, and cases needing strict immediate consistency. The extra moving parts (projections, brokers, replay) cost more than they save.

**Q. Tricky interview question**

```python
# What will this output?
from functools import lru_cache
db = {1: "Asha"}
@lru_cache
def get_name(i): return db[i]
def rename(i, n): db[i] = n
print(get_name(1)); rename(1, "Ravi"); print(get_name(1), db[1])
```

**A.** Output: `Asha` then `Asha Ravi`. The first query is cached by `lru_cache`. After the command `rename`, the database holds `'Ravi'` but the cached query still returns `'Asha'`, so the read side is stale. In CQRS the read model must be updated or invalidated whenever a command changes the write model.

## [433. Event-Driven in Python](../../python-notes/15-design-patterns/433-event-driven-in-python.md)

**Q1. What is event-driven architecture?**

**A.** Components communicate through events (immutable facts that something happened) rather than direct calls. Producers do not know consumers, which gives loose coupling and independent scaling.

**Q2. Event vs Command?**

**A.** A command is a request ('PlaceOrder') sent to one handler and may be rejected. An event is a fact in the past ('OrderPlaced') that any number of consumers may react to.

**Q3. What does idempotent mean here?**

**A.** Processing the same event twice has the same effect as processing it once. Needed because brokers deliver at-least-once and retries duplicate work.

**Q4. What is a dead-letter queue?**

**A.** A holding place for events that failed after the maximum retries, kept for inspection and manual or automatic replay instead of blocking the main queue.

**Q5. Which Python tools exist?**

**A.** `asyncio.Queue` (in-process), Celery/RQ/arq (background jobs), `aiokafka`/`confluent-kafka`, `aio-pika` (RabbitMQ), Redis Streams, and `blinker` for simple in-process signals.

**Q. Tricky interview question**

```python
# What will this output?
handlers = [lambda d: print("mail"), lambda d: 1 / 0, lambda d: print("crm")]
try:
    for h in handlers: h({})
except ZeroDivisionError as e:
    print("stopped:", e)
```

**A.** Output: `mail`, then `stopped: division by zero`. The second handler raises, the exception leaves the `for` loop, and the third handler (`crm`) never runs. In an event-driven system each handler must be isolated with try/except (or run as its own task) so one bad consumer cannot block the others.

## [434. Clean Architecture Python](../../python-notes/15-design-patterns/434-clean-architecture-python.md)

**Q1. What is the Dependency Rule in Clean Architecture?**

**A.** Source-code dependencies must point inward only. Inner layers (entities, use cases) know nothing about outer layers (web, DB). Data crosses the boundary through interfaces (ports) that the inner layer defines and the outer layer implements; this is Dependency Inversion.

**Q2. Clean Architecture vs Hexagonal vs Onion?**

**A.** They are the same idea with different names: protect the domain core, talk to the world through ports and adapters. Hexagonal says "ports and adapters", Onion draws rings, Clean adds the named layers (entities, use cases, interface adapters, frameworks).

**Q3. Where do FastAPI's Pydantic models belong?**

**A.** In the outer interface layer as request/response DTOs. Entities stay plain dataclasses. Mapping between them is small but deliberate, so a change to the API does not force a change to domain rules.

**Q4. How do you test a use case?**

**A.** Pass a fake or in-memory repository to the constructor and assert on the result. No database, no TestClient. Then add a few integration tests for the real adapter and the HTTP route.

**Q5. What are the costs?**

**A.** More files, mapping code, and indirection. For simple CRUD it is overkill. It pays off when rules are complex, several delivery channels exist (REST, queue, CLI), or the infrastructure may change.

**Q. Tricky interview question**

```python
# What will this output?
from typing import Protocol

class Repo(Protocol):
    def get(self, i: int) -> str: ...

class Fake:
    def get(self, i: int) -> str:
        return f"item{i}"

def use(r: Repo) -> str:
    return r.get(1)

print(use(Fake()))
print(isinstance(Fake(), Repo))
```

**A.** The first line prints `item1`: `Fake` never inherits from `Repo`, but it has the right method, so it satisfies the Protocol structurally and runs fine. The second line raises `TypeError: Instance and class checks can only be used with @runtime_checkable protocols`, because a plain `Protocol` cannot be used with `isinstance`. Add `@runtime_checkable` if you need that, but note it only checks that the method names exist, not their signatures.

## [435. Domain Driven Design Python](../../python-notes/15-design-patterns/435-domain-driven-design-python.md)

**Q1. Entity vs Value Object?**

**A.** An entity has identity: two orders with the same data but different ids are different, and an order stays the same order when its status changes. A value object has no identity and is equal when its values are equal (`Money(10, "INR")`); it is immutable, so you replace it instead of changing it.

**Q2. What is an aggregate and why only one root?**

**A.** A cluster of objects treated as one consistency unit. Outside code may hold a reference only to the root, and all changes go through it, so invariants are always checked. One transaction should change one aggregate; use events for cross-aggregate work (eventual consistency).

**Q3. What is a bounded context?**

**A.** A boundary inside which one model and one vocabulary is valid. "Customer" in Billing (tax id, invoices) is a different model from "Customer" in Support (tickets). Contexts talk through APIs or events, not shared tables.

**Q4. What is a domain event and how is it published reliably?**

**A.** A fact in the past tense, immutable (`OrderPlaced`). Reliable publishing uses the Outbox pattern: save the event in the same DB transaction as the aggregate, and a background relay sends it to the broker, so you never lose or invent events.

**Q5. DDD vs Clean Architecture?**

**A.** DDD is about modelling the business core (language, aggregates, contexts). Clean/Hexagonal is about layering the application so that core does not depend on tools. They work well together: the DDD model lives in Clean Architecture's innermost layers.

**Q. Tricky interview question**

```python
# What will this output?
from dataclasses import dataclass

@dataclass(frozen=True)
class Tag:
    names: list[str]

t = Tag(["a"])
t.names.append("b")
print(t.names)
print(hash(t))
```

**A.** `['a', 'b']` is printed: `frozen=True` only blocks re-assigning the attribute (`t.names = ...`); it does not make the list inside immutable, so `append` works. Then `hash(t)` raises `TypeError: unhashable type: 'list'` because a frozen dataclass builds `__hash__` from its fields and a list is not hashable. For a real value object use immutable field types such as `tuple[str, ...]` or `frozenset`.
