# Design Patterns Q&A

## Important scenario Q&A

**Q. A test cannot run without a real email provider. What pattern helps?**

**A.** Pass a sender interface into the service and use a recording fake. Verify message contract and retry policy without network effects.

## [Q261. Singleton Pattern](../../py-practice/10-design-patterns/261-singleton-pattern.md)

**Q.**

Implement a Singleton in Python: a class that always returns the same instance, no matter how many times it is created. Show the `__new__` way and a thread-safe version.

```python
# NOT RUN (question stub; Config is defined in the solution)
a = Config()
b = Config()
print(a is b)   # True
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import threading                                 # lock for thread safety
from typing import Self                          # 3.11+ return type

class Config:
    _instance: "Config | None" = None            # class-level cache of the one instance
    _lock = threading.Lock()                     # protects instance creation

    def __new__(cls) -> Self:
        if cls._instance is None:                # fast path: no lock once created
            with cls._lock:                      # only one thread may create
                if cls._instance is None:        # double-checked: another thread may have won
                    cls._instance = super().__new__(cls)  # create the single object
                    cls._instance.settings = {}  # one-time initialisation
        return cls._instance                     # always return the same object

# ============================================
# TEST CASES
# ============================================
a = Config()                                     # first creation
b = Config()                                     # returns the cached one
a.settings["debug"] = True                       # mutate via a
print(a is b)                                    # same object?
print(b.settings)                                # change visible through b

results: list[int] = []                          # collect ids from threads
def make() -> None:
    results.append(id(Config()))                 # record identity
threads = [threading.Thread(target=make) for _ in range(20)]  # 20 racing threads
for t in threads: t.start()                      # start all
for t in threads: t.join()                       # wait for all
print(len(set(results)))                         # distinct instances

# Output:
# True
# {'debug': True}
# 1
```

`__new__` runs before `__init__` and decides which object is returned; we return the cached one every time. Double-checked locking avoids taking the lock on every call while staying safe under threads. Put one-time setup in `__new__`, because `__init__` would re-run on every `Config()` call.
हिंदी: `__init__` हर बार चलता है, इसलिए one-time setup `__new__` में रखो।

## [Q262. Factory Pattern](../../py-practice/10-design-patterns/262-factory-pattern.md)

**Q.**

Implement a Factory that creates the right notification object (`Email`, `SMS`, `Push`) from a string, without the caller using `if/elif` or knowing concrete classes.

```python
# NOT RUN (question stub; create_notifier is defined in the solution)
n = create_notifier("sms")
n.send("hello")   # SMS: hello
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from abc import ABC, abstractmethod              # interface support

class Notifier(ABC):                             # common interface
    @abstractmethod
    def send(self, msg: str) -> str: ...         # every notifier must implement

class Email(Notifier):
    def send(self, msg: str) -> str:
        return f"Email: {msg}"                   # email behaviour

class SMS(Notifier):
    def send(self, msg: str) -> str:
        return f"SMS: {msg}"                     # sms behaviour

class Push(Notifier):
    def send(self, msg: str) -> str:
        return f"Push: {msg}"                    # push behaviour

_REGISTRY: dict[str, type[Notifier]] = {         # name -> class (no if/elif)
    "email": Email,
    "sms": SMS,
    "push": Push,
}

def create_notifier(kind: str) -> Notifier:
    try:
        return _REGISTRY[kind.lower()]()         # look up and instantiate
    except KeyError:
        raise ValueError(f"unknown notifier: {kind!r}") from None  # clean error

# ============================================
# TEST CASES
# ============================================
print(create_notifier("sms").send("hello"))      # SMS
print(create_notifier("EMAIL").send("hi"))       # case-insensitive
try:
    create_notifier("fax")                       # unknown type
except ValueError as e:
    print(e)

# Output:
# SMS: hello
# Email: hi
# unknown notifier: 'fax'
```

The registry maps names to classes, and classes are first-class objects, so `_REGISTRY[kind]()` instantiates without branching. Adding a new notifier = one new class + one registry line (open/closed principle). Callers only know the `Notifier` interface.
हिंदी: Classes भी objects हैं, इसलिए dict में रखकर `dict[key]()` से सीधे instance बन जाता है।

## [Q263. Observer Pattern](../../py-practice/10-design-patterns/263-observer-pattern.md)

**Q.**

Implement the Observer pattern: a `Subject` (e.g. a stock price) that notifies all subscribed observers when its state changes. Support subscribe and unsubscribe.

```python
stock = Stock("AAPL")
stock.subscribe(lambda price: print("got", price))
stock.price = 150      # observers are notified
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Callable             # observer type

Observer = Callable[[float], None]               # an observer takes the new price

class Stock:
    def __init__(self, symbol: str) -> None:
        self.symbol = symbol                     # stock name
        self._price = 0.0                        # current price
        self._observers: list[Observer] = []     # subscribers

    def subscribe(self, fn: Observer) -> Callable[[], None]:
        self._observers.append(fn)               # register
        return lambda: self._observers.remove(fn)  # handy unsubscribe function

    @property
    def price(self) -> float:
        return self._price                       # read access

    @price.setter
    def price(self, value: float) -> None:
        if value != self._price:                 # notify only on real change
            self._price = value                  # update state
            for fn in list(self._observers):     # copy: observers may unsubscribe while notified
                fn(value)                        # push the new value

# ============================================
# TEST CASES
# ============================================
stock = Stock("AAPL")                            # subject
unsub = stock.subscribe(lambda p: print("A got", p))   # observer A
stock.subscribe(lambda p: print("B got", p))     # observer B
stock.price = 150                                # both notified
unsub()                                          # A unsubscribes
stock.price = 155                                # only B notified
stock.price = 155                                # unchanged -> nobody notified

# Output:
# A got 150
# B got 150
# B got 155
```

The subject keeps a list of callables and invokes each on change, so it knows nothing about who listens (loose coupling). The property setter hooks notification into plain attribute assignment. Iterating over a copy (`list(...)`) makes unsubscribing during a notification safe.
हिंदी: Subject को observers के बारे में सिर्फ इतना पता है कि वे callable हैं — यही loose coupling है।

## [Q264. Strategy Pattern](../../py-practice/10-design-patterns/264-strategy-pattern.md)

**Q.**

Implement the Strategy pattern: a `Cart` that can apply different discount algorithms (none, percentage, flat) which can be swapped at runtime, without `if/elif` inside `Cart`.

```python
cart = Cart([100, 50], discount=percent(10))
print(cart.total())   # 135.0
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Callable             # strategy type

Discount = Callable[[float], float]              # takes subtotal, returns discounted total

def no_discount(subtotal: float) -> float:
    return subtotal                              # strategy 1: nothing

def percent(p: float) -> Discount:
    def apply(subtotal: float) -> float:
        return subtotal * (1 - p / 100)          # strategy 2: p% off
    return apply                                 # closure remembers p

def flat(amount: float) -> Discount:
    def apply(subtotal: float) -> float:
        return max(subtotal - amount, 0.0)       # strategy 3: fixed amount, never negative
    return apply

class Cart:
    def __init__(self, items: list[float], discount: Discount = no_discount) -> None:
        self.items = items                       # prices
        self.discount = discount                 # the strategy (swappable)

    def total(self) -> float:
        return self.discount(sum(self.items))    # delegate; Cart has no discount logic

# ============================================
# TEST CASES
# ============================================
cart = Cart([100, 50])                           # default strategy
print(cart.total())                              # 150
cart.discount = percent(10)                      # swap at runtime
print(cart.total())                              # 135.0
cart.discount = flat(200)                        # bigger than subtotal
print(cart.total())                              # clamped at 0.0

# Output:
# 150
# 135.0
# 0.0
```

`Cart` depends only on "a callable that maps float to float", so any strategy fits and new ones need no changes to `Cart` (open/closed). Closures (`percent(10)`) carry their configuration. Swapping `cart.discount` changes behaviour at runtime.
हिंदी: Cart सिर्फ callable को call करता है, इसलिए नया discount जोड़ने पर Cart नहीं बदलता।

## [Q265. Decorator Pattern](../../py-practice/10-design-patterns/265-decorator-pattern.md)

**Q.**

Implement the (GoF) Decorator pattern: add behaviour to an object by wrapping it, without changing its class. Example: a coffee whose price/description is extended by Milk and Sugar wrappers. Then compare with Python's `@decorator` syntax.

```python
coffee = Sugar(Milk(Coffee()))
print(coffee.description(), coffee.cost())   # Coffee, Milk, Sugar 2.8
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from abc import ABC, abstractmethod              # common interface

class Beverage(ABC):
    @abstractmethod
    def cost(self) -> float: ...                 # price
    @abstractmethod
    def description(self) -> str: ...            # text

class Coffee(Beverage):
    def cost(self) -> float:
        return 2.0                               # base price
    def description(self) -> str:
        return "Coffee"                          # base text

class AddOn(Beverage):                           # base wrapper: same interface, holds a Beverage
    def __init__(self, inner: Beverage) -> None:
        self.inner = inner                       # the wrapped object

class Milk(AddOn):
    def cost(self) -> float:
        return self.inner.cost() + 0.5           # delegate + extend
    def description(self) -> str:
        return self.inner.description() + ", Milk"

class Sugar(AddOn):
    def cost(self) -> float:
        return self.inner.cost() + 0.3
    def description(self) -> str:
        return self.inner.description() + ", Sugar"

# ============================================
# TEST CASES
# ============================================
coffee = Sugar(Milk(Coffee()))                   # stack wrappers
print(coffee.description(), coffee.cost())       # combined behaviour
print(Milk(Milk(Coffee())).cost())               # same wrapper twice is fine

# Output:
# Coffee, Milk, Sugar 2.8
# 3.0
```

Each wrapper implements `Beverage` and holds another `Beverage`, so wrappers can be nested in any order and any number of times, avoiding a subclass explosion (`MilkSugarCoffee`...). Python's function `@decorator` does the same: wraps a callable, same call signature.
हिंदी: हर wrapper उसी interface को implement करता है, इसलिए उन्हें किसी भी क्रम में नेस्ट कर सकते हैं।

## [Q266. Proxy Pattern](../../py-practice/10-design-patterns/266-proxy-pattern.md)

**Q.**

Implement the Proxy pattern: a stand-in object that controls access to a real one. Build (1) a lazy-loading proxy for an expensive object, (2) a protection proxy that checks permissions, and (3) a generic logging proxy using `__getattr__`.

```python
img = LazyImage("big.png")   # nothing loaded yet
img.show()                   # loads on first use
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any                           # generic attribute values

class RealImage:
    def __init__(self, path: str) -> None:
        self.path = path                         # file path
        print(f"loading {path} (expensive)")     # simulate costly load
    def show(self) -> str:
        return f"showing {self.path}"            # real work

# --- 1. virtual (lazy) proxy ---
class LazyImage:
    def __init__(self, path: str) -> None:
        self._path = path                        # remember what to load
        self._real: RealImage | None = None      # not created yet
    def show(self) -> str:
        if self._real is None:                   # first use?
            self._real = RealImage(self._path)   # create now (once)
        return self._real.show()                 # delegate

# --- 2. protection proxy ---
class ProtectedImage:
    def __init__(self, real: RealImage, role: str) -> None:
        self._real = real                        # wrapped object
        self._role = role                        # caller's role
    def show(self) -> str:
        if self._role != "admin":                # access control
            raise PermissionError("admins only") # block
        return self._real.show()                 # allow

# --- 3. generic logging proxy ---
class LoggingProxy:
    def __init__(self, target: object) -> None:
        self._target = target                    # wrapped object
    def __getattr__(self, name: str) -> Any:     # called only for attributes not found on the proxy
        attr = getattr(self._target, name)       # fetch from the real object
        if callable(attr):                       # wrap methods only
            def logged(*a: Any, **k: Any) -> Any:
                print(f"call {name}{a}")         # log before delegating
                return attr(*a, **k)             # delegate
            return logged
        return attr                              # plain attributes pass through

# ============================================
# TEST CASES
# ============================================
img = LazyImage("big.png")                       # nothing printed: not loaded
print("created proxy")                           # proves laziness
print(img.show())                                # loads now
print(img.show())                                # no second load

try:
    ProtectedImage(RealImage("a.png"), "guest").show()  # guest denied
except PermissionError as e:
    print("denied:", e)

p = LoggingProxy([3, 1, 2])                      # proxy a list
p.sort()                                         # logged + forwarded
print(p.__len__() if False else p._target)       # list was really sorted

# Output:
# created proxy
# loading big.png (expensive)
# showing big.png
# showing big.png
# loading a.png (expensive)
# denied: admins only
# call sort()
# [1, 2, 3]
```

The proxy exposes the same methods as the real object, so callers can't tell the difference. The lazy proxy defers the expensive constructor until first use; the protection proxy checks a rule before delegating; `__getattr__` catches every missing attribute for generic forwarding.
हिंदी: `__getattr__` सिर्फ तब चलता है जब attribute proxy पर नहीं मिलता — इसलिए generic forwarding आसान है।

## [Q267. Command Pattern](../../py-practice/10-design-patterns/267-command-pattern.md)

**Q.**

Implement the Command pattern for a text editor: each action (`Insert`, `Delete`) is an object with `execute()` and `undo()`. An `Editor` invoker keeps a history so you can undo the last action.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Protocol  # Step 1: Protocol describes the command interface


class Command(Protocol):  # Step 2: every command must have execute + undo
    def execute(self) -> None: ...  # run the action
    def undo(self) -> None: ...  # reverse the action


class Document:  # Step 3: the receiver - the object that does real work
    def __init__(self) -> None:
        self.text = ""  # current text of the document


class Insert:  # Step 4: concrete command for appending text
    def __init__(self, doc: Document, s: str) -> None:
        self.doc, self.s = doc, s  # store receiver and the text to add

    def execute(self) -> None:
        self.doc.text += self.s  # append text to the document

    def undo(self) -> None:
        self.doc.text = self.doc.text[: -len(self.s)]  # remove what we added


class Delete:  # Step 5: concrete command for deleting last n chars
    def __init__(self, doc: Document, n: int) -> None:
        self.doc, self.n = doc, n  # store receiver and count
        self.removed = ""  # remember removed text so undo can restore it

    def execute(self) -> None:
        self.removed = self.doc.text[-self.n:]  # save the tail before cutting
        self.doc.text = self.doc.text[: -self.n]  # cut the last n chars

    def undo(self) -> None:
        self.doc.text += self.removed  # put the saved text back


class Editor:  # Step 6: the invoker - runs commands and keeps history
    def __init__(self) -> None:
        self.history: list[Command] = []  # stack of executed commands

    def run(self, cmd: Command) -> None:
        cmd.execute()  # execute the command
        self.history.append(cmd)  # remember it for undo

    def undo(self) -> None:
        if self.history:  # only undo if something was executed
            self.history.pop().undo()  # pop latest command and reverse it


# ============================================
# TEST CASES
# ============================================
doc = Document()  # create receiver
ed = Editor()  # create invoker
ed.run(Insert(doc, "Hello"))  # add "Hello"
ed.run(Insert(doc, " World"))  # add " World"
print(repr(doc.text))  # Expected: 'Hello World'
ed.run(Delete(doc, 6))  # delete " World"
print(repr(doc.text))  # Expected: 'Hello'
ed.undo()  # undo the delete
print(repr(doc.text))  # Expected: 'Hello World'
ed.undo()  # undo second insert
ed.undo()  # undo first insert
ed.undo()  # nothing left - safe no-op
print(repr(doc.text))  # Expected: ''
```

The editor only knows the `execute`/`undo` interface, never the details. Each command stores the state it needs (like `removed`) to reverse itself. A history stack gives undo for free.
हिंदी: Editor सिर्फ execute/undo जानता है; हर command अपना undo खुद संभालता है, stack से undo मिल जाता है।

## [Q268. Iterator Pattern](../../py-practice/10-design-patterns/268-iterator-pattern.md)

**Q.**

Implement the Iterator pattern: build a `BookShelf` collection that can be looped with `for`, and give it a reusable iterator class that walks the books in order. Then show how Python's generator makes the same thing shorter.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Iterator  # Step 1: type hint for iterators


class ShelfIterator:  # Step 2: the iterator - holds position state
    def __init__(self, books: list[str]) -> None:
        self._books = books  # reference to underlying data
        self._i = 0  # current position

    def __iter__(self) -> "ShelfIterator":
        return self  # an iterator is its own iterable

    def __next__(self) -> str:
        if self._i >= len(self._books):  # Step 3: out of items?
            raise StopIteration  # signal the end to the for loop
        book = self._books[self._i]  # take current item
        self._i += 1  # advance for next call
        return book  # hand it out


class BookShelf:  # Step 4: the iterable collection
    def __init__(self) -> None:
        self._books: list[str] = []  # hidden storage

    def add(self, title: str) -> None:
        self._books.append(title)  # add a book

    def __iter__(self) -> Iterator[str]:
        return ShelfIterator(self._books)  # fresh iterator per loop


# ============================================
# TEST CASES
# ============================================
shelf = BookShelf()  # create collection
for t in ("Dune", "Emma", "Ulysses"):  # add three books
    shelf.add(t)  # fill the shelf
print(list(shelf))  # Expected: ['Dune', 'Emma', 'Ulysses']
print(list(shelf))  # Expected: ['Dune', 'Emma', 'Ulysses']  (reusable - new iterator each time)
it = iter(shelf)  # manual iteration
print(next(it), next(it), next(it))  # Expected: Dune Emma Ulysses
try:
    next(it)  # one past the end
except StopIteration:
    print("done")  # Expected: done
```

`for` calls `iter(shelf)` which returns a new `ShelfIterator`, then calls `next()` until `StopIteration`. Because the shelf makes a fresh iterator per loop, it can be looped many times.
हिंदी: `for` पहले `iter()` फिर बार-बार `next()` बुलाता है; हर loop को नया iterator मिलता है।

## [Q269. Builder Pattern](../../py-practice/10-design-patterns/269-builder-pattern.md)

**Q.**

Implement a Builder for an HTTP request object that has many optional parts (method, url, headers, params, body, timeout). The builder should support chaining and validate on `build()`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from dataclasses import dataclass, field  # Step 1: dataclass for the product


@dataclass(frozen=True)  # immutable final product
class Request:
    method: str  # HTTP verb
    url: str  # target url
    headers: dict[str, str] = field(default_factory=dict)  # optional headers
    params: dict[str, str] = field(default_factory=dict)  # optional query params
    body: str | None = None  # optional body
    timeout: float = 30.0  # seconds


class RequestBuilder:  # Step 2: the builder
    def __init__(self, url: str) -> None:
        self._url = url  # url is required
        self._method = "GET"  # default verb
        self._headers: dict[str, str] = {}  # collected headers
        self._params: dict[str, str] = {}  # collected params
        self._body: str | None = None  # no body by default
        self._timeout = 30.0  # default timeout

    def method(self, m: str) -> "RequestBuilder":
        self._method = m.upper()  # normalise the verb
        return self  # Step 3: return self to allow chaining

    def header(self, k: str, v: str) -> "RequestBuilder":
        self._headers[k] = v  # add one header
        return self  # chain

    def param(self, k: str, v: str) -> "RequestBuilder":
        self._params[k] = v  # add one query param
        return self  # chain

    def body(self, b: str) -> "RequestBuilder":
        self._body = b  # set body
        return self  # chain

    def timeout(self, t: float) -> "RequestBuilder":
        self._timeout = t  # set timeout
        return self  # chain

    def build(self) -> Request:
        if self._method in ("GET", "HEAD") and self._body:  # Step 4: validate
            raise ValueError("GET/HEAD cannot have a body")  # reject bad combo
        return Request(self._method, self._url, dict(self._headers),
                       dict(self._params), self._body, self._timeout)  # copy dicts


# ============================================
# TEST CASES
# ============================================
req = (RequestBuilder("https://api.x.io/users")  # start with required url
       .method("post")  # lower-case is normalised
       .header("Auth", "t1")  # add header
       .param("page", "2")  # add param
       .body('{"a": 1}')  # add body
       .timeout(5)  # custom timeout
       .build())  # create the object
print(req)
# Expected: Request(method='POST', url='https://api.x.io/users', headers={'Auth': 't1'}, params={'page': '2'}, body='{"a": 1}', timeout=5)
try:
    RequestBuilder("u").body("x").build()  # GET + body is invalid
except ValueError as e:
    print(e)  # Expected: GET/HEAD cannot have a body
```

Each setter mutates the builder and returns it, so calls chain. `build()` is the single place for validation and creates a frozen object. Copying the dicts stops later builder changes from leaking in.
हिंदी: Setters `self` लौटाते हैं, validation सिर्फ `build()` में होता है और final object frozen रहता है।

## [Q270. Adapter Pattern](../../py-practice/10-design-patterns/270-adapter-pattern.md)

**Q.**

Your app expects payment gateways with a `pay(amount_rupees: float) -> str` method. A third-party `StripeSDK` has `charge_paise(paise: int) -> dict`. Write an adapter so the app can use Stripe without changing either side.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Protocol  # Step 1: the target interface


class PaymentGateway(Protocol):  # what our app expects
    def pay(self, amount_rupees: float) -> str: ...  # returns a receipt id


class StripeSDK:  # Step 2: third-party class we cannot change
    def charge_paise(self, paise: int) -> dict:
        return {"id": f"ch_{paise}", "status": "ok"}  # fake SDK response


class StripeAdapter:  # Step 3: adapter implements PaymentGateway
    def __init__(self, sdk: StripeSDK) -> None:
        self._sdk = sdk  # wrap the adaptee (composition)

    def pay(self, amount_rupees: float) -> str:
        paise = round(amount_rupees * 100)  # Step 4: convert rupees -> paise
        resp = self._sdk.charge_paise(paise)  # call the incompatible API
        return resp["id"]  # convert dict result -> str receipt


def checkout(gw: PaymentGateway, amount: float) -> str:  # client code
    return gw.pay(amount)  # only knows pay()


# ============================================
# TEST CASES
# ============================================
gw = StripeAdapter(StripeSDK())  # wrap the SDK
print(checkout(gw, 12.5))  # Expected: ch_1250
print(checkout(gw, 0.1 + 0.2))  # Expected: ch_30  (round() avoids 30.000000000000004)
```

The client depends only on the `pay()` shape. The adapter converts units and the return type, so neither the app nor the SDK changes. `round()` prevents float drift when converting to paise.
हिंदी: Client सिर्फ `pay()` जानता है; adapter units और return type बदलकर दोनों तरफ का code सुरक्षित रखता है।

## [Q271. Mixin Pattern](../../py-practice/10-design-patterns/271-mixin-pattern.md)

**Q.**

Create two reusable mixins — `JsonMixin` (adds `to_json()`) and `ReprMixin` (adds a nice `__repr__`) — and combine them into a `User` class. Show where the mixins appear in the MRO.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import json  # Step 1: needed for to_json


class JsonMixin:  # Step 2: adds JSON export
    def to_json(self) -> str:
        return json.dumps(vars(self), sort_keys=True)  # dump instance attributes


class ReprMixin:  # Step 3: adds a generic __repr__
    def __repr__(self) -> str:
        args = ", ".join(f"{k}={v!r}" for k, v in vars(self).items())  # k=v pairs
        return f"{type(self).__name__}({args})"  # ClassName(k=v, ...)


class Base:  # Step 4: ordinary base class
    def __init__(self, name: str, age: int) -> None:
        self.name = name  # store name
        self.age = age  # store age


class User(JsonMixin, ReprMixin, Base):  # Step 5: mixins first, base last
    pass  # no extra code - behaviour comes from the mixins


# ============================================
# TEST CASES
# ============================================
u = User("Asha", 30)  # create instance
print(u)  # Expected: User(name='Asha', age=30)
print(u.to_json())  # Expected: {"age": 30, "name": "Asha"}
print([c.__name__ for c in User.__mro__])
# Expected: ['User', 'JsonMixin', 'ReprMixin', 'Base', 'object']
```

Python looks for methods along the MRO: `User` -> `JsonMixin` -> `ReprMixin` -> `Base` -> `object`. Mixins use only `vars(self)`, so they work with any class without knowing it.
हिंदी: Method MRO के क्रम में खोजा जाता है; mixins सिर्फ `vars(self)` पर निर्भर हैं, इसलिए किसी भी class में चलते हैं।

## [Q272. Mediator Pattern](../../py-practice/10-design-patterns/272-mediator-pattern.md)

**Q.**

Build a `ChatRoom` mediator: users never reference each other directly — they send messages through the room, which delivers to everyone except the sender (and supports private messages).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class ChatRoom:  # Step 1: the mediator
    def __init__(self) -> None:
        self._users: dict[str, "User"] = {}  # registry name -> user

    def join(self, user: "User") -> None:
        self._users[user.name] = user  # register the user
        user.room = self  # give user a link to the mediator

    def send(self, sender: "User", text: str, to: str | None = None) -> None:
        if to is not None:  # Step 2: private message
            self._users[to].receive(sender.name, text)  # deliver to one user
            return  # done
        for name, user in self._users.items():  # broadcast case
            if name != sender.name:  # skip the sender
                user.receive(sender.name, text)  # deliver to others


class User:  # Step 3: colleague - only knows the mediator
    def __init__(self, name: str) -> None:
        self.name = name  # user name
        self.room: ChatRoom | None = None  # set by join()
        self.inbox: list[str] = []  # received messages

    def say(self, text: str, to: str | None = None) -> None:
        assert self.room is not None  # must have joined a room
        self.room.send(self, text, to)  # ask the mediator to deliver

    def receive(self, sender: str, text: str) -> None:
        self.inbox.append(f"{sender}: {text}")  # store the message


# ============================================
# TEST CASES
# ============================================
room = ChatRoom()  # create mediator
a, b, c = User("amit"), User("bela"), User("chen")  # three users
for u in (a, b, c):  # register all
    room.join(u)  # join the room
a.say("hi all")  # broadcast from amit
b.say("psst", to="chen")  # private from bela to chen
print(a.inbox)  # Expected: []
print(b.inbox)  # Expected: ['amit: hi all']
print(c.inbox)  # Expected: ['amit: hi all', 'bela: psst']
```

Users hold a reference only to the room, never to each other. Routing rules (skip sender, private) live in one place, so adding a rule never touches `User`.
हिंदी: Users सिर्फ room को जानते हैं; routing के नियम एक ही जगह हैं, इसलिए बदलाव आसान है।

## [Q273. Chain of Responsibility](../../py-practice/10-design-patterns/273-chain-of-responsibility.md)

**Q.**

Build a request-validation chain: `AuthHandler` -> `RateLimitHandler` -> `ValidationHandler`. Each handler either rejects the request or passes it to the next one.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from __future__ import annotations  # Step 1: allow forward references in hints


class Handler:  # Step 2: base class holding the link to the next handler
    def __init__(self) -> None:
        self._next: Handler | None = None  # next link in the chain

    def set_next(self, h: Handler) -> Handler:
        self._next = h  # store next handler
        return h  # return it so calls can be chained

    def handle(self, req: dict) -> str:
        if self._next:  # if a next handler exists
            return self._next.handle(req)  # pass the request on
        return "OK"  # end of chain: everything passed


class AuthHandler(Handler):  # Step 3: concrete handler 1
    def handle(self, req: dict) -> str:
        if not req.get("token"):  # no token -> reject
            return "401 Unauthorized"  # stop the chain
        return super().handle(req)  # otherwise continue


class RateLimitHandler(Handler):  # concrete handler 2
    def handle(self, req: dict) -> str:
        if req.get("calls", 0) > 100:  # too many calls -> reject
            return "429 Too Many Requests"  # stop the chain
        return super().handle(req)  # continue


class ValidationHandler(Handler):  # concrete handler 3
    def handle(self, req: dict) -> str:
        if not req.get("body"):  # empty body -> reject
            return "400 Bad Request"  # stop the chain
        return super().handle(req)  # continue


# ============================================
# TEST CASES
# ============================================
auth = AuthHandler()  # head of chain
auth.set_next(RateLimitHandler()).set_next(ValidationHandler())  # link the rest
print(auth.handle({"token": "t", "calls": 5, "body": "x"}))  # Expected: OK
print(auth.handle({"calls": 5, "body": "x"}))  # Expected: 401 Unauthorized
print(auth.handle({"token": "t", "calls": 500, "body": "x"}))  # Expected: 429 Too Many Requests
print(auth.handle({"token": "t", "calls": 5}))  # Expected: 400 Bad Request
```

Each handler checks its own rule and either returns early or calls `super().handle()`, which forwards to the next link. The sender only knows the head of the chain.
हिंदी: हर handler अपना नियम जाँचता है और या तो वहीं रुकता है या `super().handle()` से आगे भेजता है।

## [Q274. Template Method Pattern](../../py-practice/10-design-patterns/274-template-method-pattern.md)

**Q.**

Create a data-import pipeline with an abstract base class whose `run()` method fixes the steps (read -> parse -> save) while subclasses (`CsvImporter`, `JsonImporter`) fill in the varying steps.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import json  # Step 1: used by JsonImporter
from abc import ABC, abstractmethod  # abstract base class tools


class Importer(ABC):  # Step 2: the template class
    def run(self, raw: str) -> list[dict]:  # the template method - do not override
        rows = self.parse(raw)  # step 1: subclass-specific parsing
        rows = [r for r in rows if self.is_valid(r)]  # step 2: shared filter (hook)
        self.save(rows)  # step 3: shared saving
        return rows  # return stored rows

    @abstractmethod
    def parse(self, raw: str) -> list[dict]:  # must be implemented
        ...

    def is_valid(self, row: dict) -> bool:  # Step 3: hook with default behaviour
        return True  # by default accept all rows

    def save(self, rows: list[dict]) -> None:
        print(f"saved {len(rows)} rows")  # common saving logic


class CsvImporter(Importer):  # Step 4: concrete subclass 1
    def parse(self, raw: str) -> list[dict]:
        head, *lines = raw.strip().splitlines()  # first line = header
        keys = head.split(",")  # column names
        return [dict(zip(keys, ln.split(","))) for ln in lines]  # rows as dicts

    def is_valid(self, row: dict) -> bool:
        return row["name"] != ""  # override hook: name is required


class JsonImporter(Importer):  # concrete subclass 2
    def parse(self, raw: str) -> list[dict]:
        return json.loads(raw)  # JSON array of objects


# ============================================
# TEST CASES
# ============================================
print(CsvImporter().run("name,age\nAsha,30\n,5\nRavi,41"))
# Expected: saved 2 rows
# Expected: [{'name': 'Asha', 'age': '30'}, {'name': 'Ravi', 'age': '41'}]
print(JsonImporter().run('[{"name": "Zed"}]'))
# Expected: saved 1 rows
# Expected: [{'name': 'Zed'}]
try:
    Importer()  # abstract class cannot be created
except TypeError as e:
    print(e)  # Expected: Can't instantiate abstract class Importer without an implementation for abstract method 'parse'
```

`run()` fixes the order, and calls `parse`, `is_valid`, `save` on `self`, which dispatch to the subclass. `@abstractmethod` forces required steps; hooks like `is_valid` are optional.
हिंदी: `run()` क्रम तय करता है और `self` के methods subclass तक पहुँचते हैं; abstract method ज़रूरी है, hook वैकल्पिक।

## [Q275. Module Pattern (Pythonic Singleton)](../../py-practice/10-design-patterns/275-module-pattern-pythonic-singleton.md)

**Q.**

Python modules are imported only once, so a module is a natural singleton. Show a `config` "module" that holds shared state, and prove that two importers see the same object. Compare with a class-based singleton.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys  # Step 1: sys.modules is the import cache
import types  # to build a module object in memory

# Step 2: simulate a file "config.py" with module-level state
config = types.ModuleType("config")  # an empty module object
config.DEBUG = False  # shared setting
config.settings = {"db": "sqlite"}  # shared mutable state


def set_debug(value: bool) -> None:
    config.DEBUG = value  # helper that mutates the shared module


config.set_debug = set_debug  # attach function to the module
sys.modules["config"] = config  # Step 3: register in the import cache

# ============================================
# TEST CASES
# ============================================
import config as a  # first importer - gets the cached module
import config as b  # second importer - same cached module
print(a is b)  # Expected: True
a.set_debug(True)  # one place changes the state
print(b.DEBUG)  # Expected: True  (the other sees it)
b.settings["db"] = "postgres"  # mutate shared dict
print(a.settings)  # Expected: {'db': 'postgres'}
```

`import` first looks in `sys.modules`; if found, it returns that same object without re-running the code. Every importer therefore shares one instance. (Real code: just put the variables in `config.py`.)
हिंदी: `import` पहले `sys.modules` देखता है; मिल जाए तो वही object मिलता है, इसलिए सब जगह एक ही instance रहता है।
