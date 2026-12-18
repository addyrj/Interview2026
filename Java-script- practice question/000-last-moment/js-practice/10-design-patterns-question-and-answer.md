# Design Patterns Q&A

## Important scenario Q&A

**Q. A module uses a global singleton client and tests interfere. What would you change?**

**A.** Inject the client or construct it in a factory scoped to the test or request. Verify two instances can run with different fixture data.

## [Q261. Singleton Pattern](../../js-practice/10-design-patterns/261-singleton-pattern.md)

**Q.**

Implement a `Database` class such that no matter how many times you call `new Database()`, you always get the SAME instance.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Keep a static slot to remember the first instance
// Step 2: In constructor, if instance exists, return it
// Step 3: Otherwise store `this` as the instance

class Database {
  static #instance = null;               // private static field holds the one instance

  constructor(url) {
    if (Database.#instance) {            // already created?
      return Database.#instance;         // returning an object from constructor overrides `new`
    }
    this.url = url;                      // first-time setup
    this.connectedAt = 'once';           // pretend expensive init
    Database.#instance = this;           // remember this instance
  }
}

// ============================================
// TEST CASES
// ============================================

const a = new Database('mongo://one');   // first call creates the instance
const b = new Database('mongo://two');   // second call returns the SAME instance
console.log(a === b);                    // Expected: true
console.log(b.url);                      // Expected: mongo://one
console.log(a.connectedAt);              // Expected: once
```

A constructor that returns an object makes `new` yield that object instead of `this`. The private static field persists across calls, so the first instance is reused forever.
हिंदी: पहली बार बना object static field में रखा जाता है और हर बार वही लौटता है।

## [Q262. Factory Pattern](../../js-practice/10-design-patterns/262-factory-pattern.md)

**Q.**

Create a `createUser(type, name)` factory that returns an Admin, Editor or Guest object with different permissions, without the caller using `new` directly.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Define classes for each type
// Step 2: Map type string -> class
// Step 3: Factory looks up the class and instantiates it

class Admin {
  constructor(name) { this.name = name; this.perms = ['read', 'write', 'delete']; } // full access
}
class Editor {
  constructor(name) { this.name = name; this.perms = ['read', 'write']; }           // limited access
}
class Guest {
  constructor(name) { this.name = name; this.perms = ['read']; }                    // read only
}

const registry = { admin: Admin, editor: Editor, guest: Guest }; // type -> class lookup

function createUser(type, name) {
  const Cls = registry[type];                          // find class for this type
  if (!Cls) throw new Error(`Unknown type: ${type}`);  // fail loudly on bad input
  return new Cls(name);                                // create and return instance
}

// ============================================
// TEST CASES
// ============================================

console.log(createUser('admin', 'Asha').perms);          // Expected: [ 'read', 'write', 'delete' ]
console.log(createUser('guest', 'Bob').perms);           // Expected: [ 'read' ]
console.log(createUser('editor', 'Cy') instanceof Editor); // Expected: true
try { createUser('hacker', 'X'); } catch (e) { console.log(e.message); } // Expected: Unknown type: hacker
```

The caller only knows the factory and a type string. Adding a new type means adding one registry entry, not touching callers.
हिंदी: नया type जोड़ना हो तो सिर्फ registry में एक line, बाकी code वैसा ही रहता है।

## [Q263. Observer Pattern](../../js-practice/10-design-patterns/263-observer-pattern.md)

**Q.**

Build a `Subject` with `subscribe`, `unsubscribe` and `notify`. Observers get notified when state changes.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Store observers in a Set
// Step 2: subscribe adds, unsubscribe removes
// Step 3: notify calls every observer with new data

class Subject {
  #observers = new Set();                        // Set avoids duplicate subscriptions

  subscribe(fn) {
    this.#observers.add(fn);                     // add observer
    return () => this.unsubscribe(fn);           // return a cleanup function
  }

  unsubscribe(fn) {
    this.#observers.delete(fn);                  // remove observer
  }

  notify(data) {
    this.#observers.forEach((fn) => fn(data));   // push data to all observers
  }
}

// ============================================
// TEST CASES
// ============================================

const news = new Subject();                              // create subject
const off = news.subscribe((d) => console.log('A got', d)); // observer A
news.subscribe((d) => console.log('B got', d));          // observer B
news.notify('hello');                                    // Expected: A got hello
                                                         // Expected: B got hello
off();                                                   // A unsubscribes
news.notify('bye');                                      // Expected: B got bye
```

Subject and observers only share a function signature, so they are loosely coupled. Returning an unsubscribe function makes cleanup easy.
हिंदी: Subject को observers की details नहीं पता, बस function call करता है।

## [Q264. Strategy Pattern](../../js-practice/10-design-patterns/264-strategy-pattern.md)

**Q.**

Implement a `Cart` whose discount algorithm can be swapped at runtime (none, percent, flat) without if/else chains.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Each strategy is a function (total) => newTotal
// Step 2: Cart holds the current strategy
// Step 3: checkout() delegates to the strategy

const strategies = {
  none: (t) => t,                          // no discount
  percent10: (t) => t * 0.9,               // 10% off
  flat50: (t) => Math.max(0, t - 50),      // 50 off but never negative
};

class Cart {
  constructor(items, strategy = strategies.none) {
    this.items = items;                    // array of prices
    this.strategy = strategy;              // current discount strategy
  }
  setStrategy(s) { this.strategy = s; }    // swap at runtime
  checkout() {
    const total = this.items.reduce((a, b) => a + b, 0); // sum prices
    return this.strategy(total);           // delegate to strategy
  }
}

// ============================================
// TEST CASES
// ============================================

const cart = new Cart([100, 100]);         // total = 200
console.log(cart.checkout());              // Expected: 200
cart.setStrategy(strategies.percent10);    // switch strategy
console.log(cart.checkout());              // Expected: 180
cart.setStrategy(strategies.flat50);       // switch again
console.log(cart.checkout());              // Expected: 150
```

The Cart never knows how a discount is computed; it only calls the strategy. New discounts are added without modifying Cart.
हिंदी: Cart सिर्फ strategy को call करता है, गणना कैसे होती है उसे पता नहीं।

## [Q265. Decorator Pattern](../../js-practice/10-design-patterns/265-decorator-pattern.md)

**Q.**

Write a `withLogging(fn)` decorator that adds logging around any function without modifying it, and stack it with `withTiming`-style wrappers.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Decorator takes a function, returns a function
// Step 2: New function adds extra behavior around the call
// Step 3: Stack decorators by wrapping the result again

function withLogging(fn) {
  return function (...args) {                           // wrapper with same signature
    console.log(`call ${fn.name}(${args.join(', ')})`); // before-hook
    const result = fn.apply(this, args);                // call original
    console.log(`result ${result}`);                    // after-hook
    return result;                                      // preserve return value
  };
}

function withDouble(fn) {
  return (...args) => fn(...args) * 2;                  // modify result
}

function add(a, b) { return a + b; }                    // original function

// ============================================
// TEST CASES
// ============================================

const logged = withLogging(add);                        // decorated once
console.log(logged(2, 3));                              // Expected: call add(2, 3)
                                                        // Expected: result 5
                                                        // Expected: 5
const both = withLogging(withDouble(add));              // decorators stacked
console.log(both(2, 3));                                // Expected: call (2, 3)
                                                        // Expected: result 10
                                                        // Expected: 10
console.log(add(2, 3));                                 // Expected: 5 (original untouched)
```

Functions are first-class, so a higher-order function can wrap them. The wrapper keeps the same signature so decorators compose.
हिंदी: Wrapper का signature वही रहता है, इसलिए decorators एक के ऊपर एक लग सकते हैं।

## [Q266. Proxy Pattern](../../js-practice/10-design-patterns/266-proxy-pattern.md)

**Q.**

Wrap a user object in a Proxy that validates `age` on set, logs property reads, and hides keys starting with `_`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Define handler traps (get, set, has)
// Step 2: Validate / log inside traps
// Step 3: Forward to the target using Reflect

const handler = {
  get(target, key, receiver) {
    if (typeof key === 'string' && key.startsWith('_')) return undefined; // hide private-looking keys
    console.log(`read ${String(key)}`);                // log every read
    return Reflect.get(target, key, receiver);         // forward to real object
  },
  set(target, key, value) {
    if (key === 'age' && (!Number.isInteger(value) || value < 0)) {
      throw new TypeError('age must be a non-negative integer'); // validation
    }
    return Reflect.set(target, key, value);            // forward write
  },
  has(target, key) {
    return !String(key).startsWith('_') && key in target; // hide `_` keys from `in`
  },
};

const user = new Proxy({ name: 'Asha', age: 20, _secret: 'xyz' }, handler); // wrap object

// ============================================
// TEST CASES
// ============================================

console.log(user.name);          // Expected: read name
                                 // Expected: Asha
console.log(user._secret);       // Expected: undefined
user.age = 25;                   // valid write
console.log('age' in user);      // Expected: true
console.log('_secret' in user);  // Expected: false
try { user.age = -5; } catch (e) { console.log(e.message); } // Expected: age must be a non-negative integer
```

Proxy traps intercept fundamental operations before they hit the target. Reflect forwards the default behavior safely.
हिंदी: Trap में हम अपना logic डालते हैं और बाकी काम Reflect असली object को सौंप देता है।

## [Q267. Command Pattern](../../js-practice/10-design-patterns/267-command-pattern.md)

**Q.**

Build a calculator where each operation is a command object with `execute()` and `undo()`, managed by an invoker that supports undo.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Receiver holds the state
// Step 2: Commands know how to execute and undo
// Step 3: Invoker runs commands and keeps history

class Calculator {
  value = 0;                                   // receiver state
}

class AddCommand {
  constructor(calc, n) { this.calc = calc; this.n = n; } // store target and operand
  execute() { this.calc.value += this.n; }     // do the action
  undo() { this.calc.value -= this.n; }        // reverse the action
}

class MultiplyCommand {
  constructor(calc, n) { this.calc = calc; this.n = n; } // store target and operand
  execute() { this.prev = this.calc.value; this.calc.value *= this.n; } // remember old value
  undo() { this.calc.value = this.prev; }      // restore (multiplying by 0 isn't reversible by division)
}

class Invoker {
  history = [];                                // executed commands
  run(cmd) { cmd.execute(); this.history.push(cmd); } // execute and record
  undo() { this.history.pop()?.undo(); }       // undo last command if any
}

// ============================================
// TEST CASES
// ============================================

const calc = new Calculator();                 // value = 0
const inv = new Invoker();                     // history manager
inv.run(new AddCommand(calc, 5));              // 0 + 5
inv.run(new MultiplyCommand(calc, 3));         // 5 * 3
console.log(calc.value);                       // Expected: 15
inv.undo();                                    // undo multiply
console.log(calc.value);                       // Expected: 5
inv.undo();                                    // undo add
console.log(calc.value);                       // Expected: 0
inv.undo();                                    // nothing left, safe no-op
console.log(calc.value);                       // Expected: 0
```

Each action is an object with its own reverse logic, so the invoker just stacks them. Undo is popping the stack.
हिंदी: हर command अपना undo जानता है, इसलिए history stack से pop करके undo हो जाता है।

## [Q268. Iterator Pattern](../../js-practice/10-design-patterns/268-iterator-pattern.md)

**Q.**

Make a `Range(start, end, step)` class iterable so it works with `for...of`, spread and `Array.from`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Implement [Symbol.iterator]
// Step 2: Return an object with next()
// Step 3: next() returns { value, done }

class Range {
  constructor(start, end, step = 1) {
    this.start = start;                          // first value
    this.end = end;                              // inclusive end
    this.step = step;                            // increment
  }

  [Symbol.iterator]() {
    let current = this.start;                    // private cursor per iteration
    const { end, step } = this;                  // capture config
    return {
      next() {
        if (current <= end) {                    // still in range?
          const value = current;                 // value to return
          current += step;                       // advance cursor
          return { value, done: false };         // yield value
        }
        return { value: undefined, done: true }; // finished
      },
    };
  }
}

// ============================================
// TEST CASES
// ============================================

const r = new Range(1, 5);                       // 1..5
console.log([...r]);                             // Expected: [ 1, 2, 3, 4, 5 ]
console.log(Array.from(new Range(0, 10, 5)));    // Expected: [ 0, 5, 10 ]
for (const n of new Range(1, 3)) console.log(n); // Expected: 1  2  3 (each on a new line)
console.log([...r]);                             // Expected: [ 1, 2, 3, 4, 5 ] (re-iterable)
```

`for...of`, spread and destructuring call `[Symbol.iterator]()` and then `next()` until `done` is true. Each call creates a fresh cursor so the range can be reused.
हिंदी: for...of पीछे से Symbol.iterator और next() बार-बार call करता है।

## [Q269. Module Pattern](../../js-practice/10-design-patterns/269-module-pattern.md)

**Q.**

Use an IIFE to build a `counter` module with private state and a public API. Show that private data cannot be accessed directly.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Wrap code in an IIFE
// Step 2: Declare private variables/functions inside
// Step 3: Return an object with public methods

const counter = (function () {
  let count = 0;                          // private state (closure)

  function log(msg) {                     // private helper
    return `[counter] ${msg}`;
  }

  return {                                // public API
    increment() { count++; return log(`now ${count}`); }, // changes private state
    decrement() { count--; return log(`now ${count}`); }, // changes private state
    get value() { return count; },        // read-only access
  };
})();                                     // invoked immediately

// ============================================
// TEST CASES
// ============================================

console.log(counter.increment());         // Expected: [counter] now 1
console.log(counter.increment());         // Expected: [counter] now 2
console.log(counter.decrement());         // Expected: [counter] now 1
console.log(counter.value);               // Expected: 1
console.log(counter.count);               // Expected: undefined (private)
console.log(typeof counter.log);          // Expected: undefined
```

Variables inside the IIFE are in a function scope that only the returned methods close over. Nothing outside can reach them.
हिंदी: Closure की वजह से सिर्फ returned methods ही private variables तक पहुंच सकते हैं।

## [Q270. Revealing Module Pattern](../../js-practice/10-design-patterns/270-revealing-module-pattern.md)

**Q.**

Rewrite a cart module so ALL functions are defined privately and only selected ones are "revealed" at the bottom in a single return object.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Write all functions privately
// Step 2: Return an object mapping public names to them
// Step 3: Internal calls use private names, not the object

const cart = (function () {
  const items = [];                                  // private data

  function add(name, price) {                        // private function
    items.push({ name, price });                     // mutate private array
    return items.length;                             // return count
  }

  function total() {                                 // private function
    return items.reduce((s, i) => s + i.price, 0);   // sum prices
  }

  function summary() {                               // private, uses other privates
    return `${items.length} items, total ${total()}`; // direct call, not via cart.total
  }

  return { add, total, summary };                    // reveal only these
})();

// ============================================
// TEST CASES
// ============================================

cart.add('pen', 10);                                 // add item
cart.add('book', 40);                                // add item
console.log(cart.total());                           // Expected: 50
console.log(cart.summary());                         // Expected: 2 items, total 50
console.log(cart.items);                             // Expected: undefined
console.log(Object.keys(cart));                      // Expected: [ 'add', 'total', 'summary' ]
```

Functions call each other by their private names, so overriding `cart.total` outside will not break `summary`. The return object is a clear public contract.
हिंदी: Public नाम बाद में बदल भी दो तो अंदर के functions पर असर नहीं पड़ता।

## [Q271. Mixin Pattern](../../js-practice/10-design-patterns/271-mixin-pattern.md)

**Q.**

Add reusable behaviors (`canFly`, `canSwim`) to different classes using mixins, since JS has no multiple inheritance.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Write behaviors as functions that extend a base class
// Step 2: Apply them in a chain
// Step 3: Or copy methods onto a prototype with Object.assign

const CanFly = (Base) => class extends Base {   // subclass factory
  fly() { return `${this.name} flies`; }        // new behavior
};

const CanSwim = (Base) => class extends Base {  // another subclass factory
  swim() { return `${this.name} swims`; }       // new behavior
};

class Animal {
  constructor(name) { this.name = name; }       // base class
}

class Duck extends CanSwim(CanFly(Animal)) {}   // compose both mixins
class Fish extends CanSwim(Animal) {}           // only swimming

// Object.assign style (copy methods)
const Walker = { walk() { return `${this.name} walks`; } }; // plain object mixin
Object.assign(Duck.prototype, Walker);          // copy onto prototype

// ============================================
// TEST CASES
// ============================================

const d = new Duck('Donald');                   // duck instance
console.log(d.fly());                           // Expected: Donald flies
console.log(d.swim());                          // Expected: Donald swims
console.log(d.walk());                          // Expected: Donald walks
console.log(typeof new Fish('Nemo').fly);       // Expected: undefined
console.log(d instanceof Animal);               // Expected: true
```

Each mixin is a function returning a subclass, so they stack into a prototype chain. Object.assign simply copies methods onto the prototype.
हिंदी: हर mixin एक नई subclass बनाता है, इसलिए इन्हें एक के ऊपर एक लगाया जा सकता है।

## [Q272. Mediator Pattern](../../js-practice/10-design-patterns/272-mediator-pattern.md)

**Q.**

Build a `ChatRoom` mediator so users send messages through the room instead of referencing each other directly.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Mediator keeps track of participants
// Step 2: Participants only know the mediator
// Step 3: Mediator routes messages

class ChatRoom {
  users = new Map();                               // name -> User

  register(user) {
    this.users.set(user.name, user);               // add participant
    user.room = this;                              // give user the mediator reference
  }

  send(message, from, to) {
    if (to) {
      this.users.get(to)?.receive(message, from);  // direct message
    } else {
      for (const [name, u] of this.users) {        // broadcast
        if (name !== from) u.receive(message, from); // everyone except sender
      }
    }
  }
}

class User {
  constructor(name) { this.name = name; this.inbox = []; } // own inbox
  send(msg, to) { this.room.send(msg, this.name, to); }    // go through mediator
  receive(msg, from) { this.inbox.push(`${from}: ${msg}`); } // store received
}

// ============================================
// TEST CASES
// ============================================

const room = new ChatRoom();                       // mediator
const a = new User('A'), b = new User('B'), c = new User('C'); // users
[a, b, c].forEach((u) => room.register(u));        // join room
a.send('hi all');                                  // broadcast from A
b.send('psst', 'C');                               // direct B -> C
console.log(b.inbox);                              // Expected: [ 'A: hi all' ]
console.log(c.inbox);                              // Expected: [ 'A: hi all', 'B: psst' ]
console.log(a.inbox);                              // Expected: []
```

Users hold a single reference (the room) instead of N references to each other. Routing rules live in one place.
हिंदी: Users के बीच सीधा जुड़ाव नहीं होता, सारा routing room के पास है।

## [Q273. Pub/Sub Pattern](../../js-practice/10-design-patterns/273-pub-sub-pattern.md)

**Q.**

Implement a `PubSub` broker with `subscribe(topic, fn)`, `publish(topic, data)` and unsubscribe, where publishers and subscribers don't know each other.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: topics = Map<topic, Set<fn>>
// Step 2: subscribe adds fn, returns unsubscribe
// Step 3: publish calls all handlers for that topic

class PubSub {
  #topics = new Map();                          // topic -> handlers

  subscribe(topic, fn) {
    if (!this.#topics.has(topic)) this.#topics.set(topic, new Set()); // create bucket
    this.#topics.get(topic).add(fn);            // register handler
    return () => this.#topics.get(topic)?.delete(fn); // unsubscribe handle
  }

  publish(topic, data) {
    this.#topics.get(topic)?.forEach((fn) => fn(data)); // fire if anyone listens
  }
}

// ============================================
// TEST CASES
// ============================================

const bus = new PubSub();                                  // broker
const off = bus.subscribe('order', (d) => console.log('email:', d)); // subscriber 1
bus.subscribe('order', (d) => console.log('sms:', d));     // subscriber 2
bus.subscribe('login', (d) => console.log('audit:', d));   // different topic
bus.publish('order', '#42');                               // Expected: email: #42
                                                           // Expected: sms: #42
off();                                                     // unsubscribe email
bus.publish('order', '#43');                               // Expected: sms: #43
bus.publish('nobody', 1);                                  // Expected: (nothing printed)
```

The broker maps topic names to handler sets, so publish only reaches interested parties. Decoupling is by topic string.
हिंदी: Topic के नाम से handlers चुने जाते हैं, इसलिए दोनों तरफ का code अलग रहता है।

## [Q274. Chain of Responsibility](../../js-practice/10-design-patterns/274-chain-of-responsibility.md)

**Q.**

Build a middleware-style chain (auth -> validate -> handle) where each handler either processes the request or passes it to the next.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Handlers are (req, next) => ...
// Step 2: A runner calls handler i, passing next = run(i+1)
// Step 3: A handler that skips next() stops the chain

function createChain(...handlers) {
  return function run(req) {
    let i = 0;                                   // current handler index
    const next = () => {                         // moves to next handler
      const h = handlers[i++];                   // pick and advance
      return h ? h(req, next) : undefined;       // end of chain returns undefined
    };
    return next();                               // start chain
  };
}

const auth = (req, next) => (req.user ? next() : 'Error: unauthenticated'); // stop if no user
const validate = (req, next) => (req.body ? next() : 'Error: empty body');  // stop if no body
const handle = (req) => `OK: saved ${req.body}`;                            // final handler

const pipeline = createChain(auth, validate, handle); // wire up the chain

// ============================================
// TEST CASES
// ============================================

console.log(pipeline({ user: 'a', body: 'data' })); // Expected: OK: saved data
console.log(pipeline({ body: 'data' }));            // Expected: Error: unauthenticated
console.log(pipeline({ user: 'a' }));               // Expected: Error: empty body
```

Each handler gets a `next` function; calling it continues the chain, not calling it short-circuits. Sender doesn't know who finally handles it.
हिंदी: next() call करने पर chain आगे बढ़ती है, न करने पर वहीं रुक जाती है।

## [Q275. Template Method Pattern](../../js-practice/10-design-patterns/275-template-method-pattern.md)

**Q.**

Create a `DataExporter` base class with a fixed `export()` algorithm (read -> transform -> format -> write) where subclasses override only some steps.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Base class has template method export()
// Step 2: Some steps have defaults, some are abstract
// Step 3: Subclasses override the varying steps

class DataExporter {
  export(data) {                                 // template method: fixed order
    const cleaned = this.transform(data);        // step 1 (hook with default)
    const out = this.format(cleaned);            // step 2 (abstract)
    return this.write(out);                      // step 3 (default)
  }
  transform(data) { return data; }               // default: no change
  format() { throw new Error('format() must be implemented'); } // abstract step
  write(out) { return `saved -> ${out}`; }       // default writer
}

class CsvExporter extends DataExporter {
  format(rows) { return rows.map((r) => r.join(',')).join(';'); } // CSV-ish
}

class JsonExporter extends DataExporter {
  transform(rows) { return rows.filter((r) => r.length); }   // drop empty rows
  format(rows) { return JSON.stringify(rows); }              // JSON format
}

// ============================================
// TEST CASES
// ============================================

console.log(new CsvExporter().export([[1, 2], [3, 4]]));     // Expected: saved -> 1,2;3,4
console.log(new JsonExporter().export([[1], [], [2]]));      // Expected: saved -> [[1],[2]]
try { new DataExporter().export([]); } catch (e) { console.log(e.message); } // Expected: format() must be implemented
```

`export()` is never overridden, so the step order is guaranteed. Polymorphism picks the right `format` and `transform` at runtime.
हिंदी: export() का क्रम fix है, बस हर step का असली काम subclass तय करती है।
