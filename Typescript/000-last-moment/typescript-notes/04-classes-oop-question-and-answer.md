# Classes Oop Q&A

## Important scenario Q&A

**Q. A class extends a base only to reuse one HTTP helper. What alternative reduces coupling?**

**A.** Inject or compose the helper behind a small interface. Verify both implementations satisfy the public contract without inheriting unrelated behavior.

## [61. Classes in TypeScript](../../typescript-notes/04-classes-oop/061-classes-in-typescript.md)

**Q. Tricky interview question**

```typescript
class A {
  x = 1;
  getX() { return this.x; }
}
class B extends A {
  x = 2;
}
console.log(new B().getX()); // ?
```

**A.** `2`. The field initialiser in the subclass runs **after** `super()` returns and overwrites `x`; `getX` reads `this.x` dynamically. A related trap: with `useDefineForClassFields: true` (default when target >= ES2022) a subclass that merely **redeclares** a field (`x!: number;`) would **redefine it as `undefined`**, wiping the value set by the base class, so the compiler rejects it: `error TS2612: Property 'x' will overwrite the base property in 'A'. If this is intentional, add an initializer. Otherwise, add a 'declare' modifier or remove the redundant declaration.` Use `declare x: number;` in the subclass to only refine the type without emitting a field.
```typescript
class P { name = "p"; }
class Q extends P { declare name: "p"; } // type narrowing only, no re-initialisation
console.log(new Q().name); // p
```

**Q1. What does `strictPropertyInitialization` do?**

**A.** With `strict` (or `strictNullChecks` + this flag), every non-optional field must be assigned in the declaration or constructor, or typed to include `undefined`. It prevents "undefined field" crashes. Escape hatches: `field!: T` (definite assignment assertion) for DI frameworks or lifecycle hooks, but prefer honest types like `T | null`.

**Q2. Is a TypeScript class nominally or structurally typed?**

**A.** Structurally for public members: `const p: Point = { x: 1, y: 2 }` compiles. But a class with `private` or `protected` members becomes **nominal-like**: only instances of that class (or subclasses) are assignable, because the private member's declaration origin is part of compatibility.

**Q3. What is `override` and why use `noImplicitOverride`?**

**A.** `override` (TS 4.3+) marks a method as overriding a base-class method; the compiler errors if the base has no such method (typo or the base was renamed). `noImplicitOverride` forces you to write it, so renaming a base method breaks subclasses at compile time rather than silently becoming new methods.

**Q4. Difference between a method and an arrow-function property?**

**A.** A method lives on the prototype (one copy, `this` depends on the call site, `super.method()` works). An arrow property is created per instance (more memory, `this` bound lexically, no `super` call). Use arrow properties for callbacks passed to React/emitters; use methods otherwise and bind explicitly when needed.

**Q5. What does a class name represent - type, value or both?**

**A.** Both. As a **value** it is the constructor function (with statics). As a **type** it is the instance shape. To type the constructor itself use `typeof Cart` (e.g. `new () => Cart` for factories).

## [62. Access Modifiers (public, private, protected, #private)](../../typescript-notes/04-classes-oop/062-access-modifiers.md)

**Q. Tricky interview question**

```typescript
class A { private x = 1; equals(o: A): boolean { return this.x === o.x; } }
class B { private x = 1; equals(_o: A): boolean { return true; } }
const a: A = new B(); // (1) ❌
const a2 = new A(); a2.equals(new A()); // (2)
```

**A.** (1) is an **error**: `B` is not assignable to `A` because they declare **separate** private `x` properties. (2) **compiles** - **inside** the class `A`, `o.x` is accessible on **other instances** of `A` (privacy is per-class, not per-instance, in both TS and JS `#`).
```typescript
class A2 { private x = 1; }
class B2 { private x = 1; }
const a: A2 = new B2(); // ❌ same public shape, separate private declarations
// error TS2322: Type 'B2' is not assignable to type 'A2'.
//   Types have separate declarations of a private property 'x'.
```

**Q1. `private` vs `#private` - what is the difference?**

**A.** `private` is a TypeScript compile-time check only; the property exists at runtime and shows up in `Object.keys`, `JSON.stringify` and `console.log`. `#x` is a real ECMAScript private field: not visible to reflection, accessing it from outside is a syntax error even in JS, and it survives `as any`. `#` needs target ES2015+, and has a small perf/transpile cost on old targets. Use `#` for secrets and library internals.

**Q2. How does `protected` differ from `private` in inheritance?**

**A.** `private` members are visible only in the declaring class; subclasses cannot access them. `protected` members are visible in the class and every subclass (accessed via `this` or an instance of the subclass), but not from unrelated code. Use `protected` for template-method hooks and shared helpers.

**Q3. Can two classes with identical public shapes be assigned to each other?**

**A.** Without private/protected members, yes (structural typing). If either declares a `private`/`protected`/`#` member, types are compatible only if the member comes from the **same declaration** (the same class or its subclass). This is a cheap way to get nominal typing for classes.

**Q4. How do you implement a singleton or restrict instantiation?**

**A.** Make the constructor `private` and expose a `static getInstance()`; or `protected constructor` for classes that should only be extended. TS reports `TS2673` / `TS2674` when code outside tries `new`. Note it is TS-only; JS callers can still call `new` unless you also use `#`/closure tricks.

**Q5. Are TS access modifiers enforced at runtime?**

**A.** No for `public/private/protected` - they are erased at compile time, so plain JS, `any` casts, and reflection ignore them. Only `#fields`/`#methods` give runtime enforcement. This is why secrets should use `#` (or closures), and why DTOs sent over the wire never contain TS-private "protection".

## [63. readonly and static Members](../../typescript-notes/04-classes-oop/063-readonly-and-static-members.md)

**Q. Tricky interview question**

```typescript
class A {
  static x = 1;
  y = A.x + 1;
}
class B extends A {
  static x = 10;
}
console.log(new B().y, B.x, A.x);
```

**A.** `2 10 1`. The instance field `y` is initialised inside `A`'s constructor with `A.x` (hard-coded class name), so `B.x = 10` does not affect it: `y = 2`. `B.x` is `B`'s own static (10) that **shadows** the inherited one; `A.x` stays 1. If `y` were `this.constructor.x`-style it would differ, but that needs a cast. Statics are inherited through the constructor prototype chain (`B.__proto__ === A`), yet `static x = 10` creates a **new own property** on `B`.
```typescript
class A3 { static x = 1; }
class B3 extends A3 { static x = "ten"; } // ❌ static side must stay compatible
// error TS2417: Class static side 'typeof B3' incorrectly extends base class static side 'typeof A3'.
//   Types of property 'x' are incompatible.
//     Type 'string' is not assignable to type 'number'.
```

**Q1. What is the difference between `readonly` and `const`?**

**A.** `const` applies to **variables** (cannot rebind the identifier). `readonly` applies to **properties** (cannot reassign the property after construction). Both are shallow and compile-time-wise `readonly` is erased. Use `const` for locals, `readonly` for class/interface fields; `as const` makes a whole literal deeply readonly.

**Q2. Can a `readonly` property be set after the constructor?**

**A.** No, only in the declaration or the constructor of the same class. Methods get `TS2540`. A subclass cannot assign it either. If you need a late-initialised-once value, use a private field with a getter, or `Object.defineProperty`-style tricks (not type safe).

**Q3. Where do static members live, and how do you access them?**

**A.** On the class constructor function object; access via `ClassName.member` (or `this` inside static methods). Instances do not see them (`instance.member` is an error). They are inherited by subclasses via the constructor prototype chain, and can be overridden by redeclaring.

**Q4. Why can't a generic class use its type parameter in a static member?**

**A.** Statics exist once per class, not once per instantiation (`Box<string>` and `Box<number>` share the same `Box.empty`), so a `T` would have no single meaning. TS reports TS2302. Declare the generic on the static method itself: `static of<U>(v: U): Box<U>`.

**Q5. When would you use a static factory instead of `new`?**

**A.** When construction needs a name (`Order.fromRow`, `Money.fromRupees`), validation that returns an error/`null`, caching/singletons, or multiple constructors with different inputs (JS has only one `constructor`). Combine with a `private constructor` to force use of the factories.

## [64. Abstract Classes](../../typescript-notes/04-classes-oop/064-abstract-classes.md)

**Q. Tricky interview question**

```typescript
abstract class Animal {
  abstract speak(): string;
  constructor() { console.log(this.speak()); }
}
class Dog extends Animal {
  sound = "woof";
  speak(): string { return this.sound; }
}
new Dog();
```

**A.** It prints `undefined`. The `Animal` constructor runs **before** `Dog`'s field initialisers, so `this.sound` is still `undefined` when `speak()` is called from the base constructor (TS does not warn). `useDefineForClassFields` does not change this ordering: fields of the subclass are always initialised **after** `super()` returns. Fix: avoid calling overridable methods in constructors, or make `speak()` not depend on subclass fields (e.g. return a literal).

**Q1. Abstract class vs interface - when to use which?**

**A.** Use an **interface** for a pure contract (no code, erased at runtime, can be implemented by many unrelated classes/objects, multiple `implements`). Use an **abstract class** when you want to share **implementation** (template method, default behaviour, protected state/helpers), need `instanceof` or constructors, and subclasses form an "is-a" hierarchy. A class can `implements` many interfaces but `extends` only one class.

**Q2. Can an abstract class have a constructor, and can you call `new` on it?**

**A.** Yes it can have a constructor (called via `super(...)` from subclasses) but `new AbstractClass()` is `TS2511`. A `protected constructor` is a related trick to block `new` on a concrete class from outside (error `TS2674`).

**Q3. What is the Template Method pattern and how do abstract classes support it?**

**A.** The base class defines the **skeleton** of an algorithm in a concrete method (`pay`, `send`) and delegates **variable steps** to abstract/protected hooks (`charge`, `deliver`). Subclasses fill in steps without changing the order. TS enforces that all steps exist (abstract) and lets hooks have defaults (concrete protected methods).

**Q4. How do you type a parameter that accepts "a class that extends abstract Base" (the class itself, not an instance)?**

**A.** For concrete subclasses: `new (...args: any[]) => Base`. If the class itself may be abstract, use an **abstract construct signature** `abstract new (...args: any[]) => Base` (TS 4.2+). Remember `typeof Base` is the constructor type with statics too.

**Q5. Are abstract members present in the emitted JavaScript?**

**A.** No - `abstract` methods/properties emit nothing; only concrete members exist. The abstract **class** itself is emitted as a regular class (so `instanceof` works), and TS adds no runtime check preventing `new` - only the compiler does, so JS callers can still instantiate it.

## [65. implements vs extends](../../typescript-notes/04-classes-oop/065-implements-vs-extends.md)

**Q. Tricky interview question**

```typescript
interface A { x: number }
class B implements A {
  x = 1;
  y = 2;
}
const a: A = new B();
console.log(a.y); // ❌ ?
class C implements A { x: number | string = 1; } // ❌
```

**A.** `a.y` is a **compile error** (`error TS2339: Property 'y' does not exist on type 'A'.`) - through the `A` type you only see `x`, even though `y` exists at runtime (it would print `2`). And `class C` is also an **error**: `implements` requires the class property type to be **assignable to** the interface's, and `number | string` is wider than `number`:
```typescript
interface A2 { x: number }
class C2 implements A2 { x: number | string = 1; } // ❌
// error TS2416: Property 'x' in type 'C2' is not assignable to the same property in base type 'A2'.
//   Type 'string | number' is not assignable to type 'number'.
//     Type 'string' is not assignable to type 'number'.
```
Narrower implementations (e.g. `x: 1`) are fine; wider are not.

**Q1. What is the core difference between `implements` and `extends` for classes?**

**A.** `extends` is **inheritance**: you get the parent's implementation and prototype chain (one parent only). `implements` is a **compile-time check** that your class matches an interface's shape: you inherit nothing, write all members, can implement many interfaces, and it vanishes at runtime.

**Q2. Can a class both extend and implement? Show the syntax and the order.**

**A.** Yes: `class OrderRepo extends BaseRepo implements Repository<Order>, Disposable { ... }`. `extends` comes first (one class), then `implements` with a comma-separated list. The extended base's inherited members count toward satisfying the interface.

**Q3. Why is "prefer composition over inheritance" often given as advice, and how do interfaces help?**

**A.** Deep hierarchies couple subclasses to base internals (the "fragile base class" problem), and a class can only extend one parent. Injecting collaborators typed by **interfaces** (`constructor(private notifier: Notifier)`) lets you swap implementations, fake them in tests and avoids inheriting unwanted public methods.

**Q4. What happens if an interface and the class's property types differ slightly (e.g. optional vs required)?**

**A.** The class member must be **assignable to** the interface member. A required property satisfies an optional one; an optional property does not satisfy a required one (`TS2416`: Type 'number | undefined' is not assignable to type 'number'); wider types (`string | number` vs `number`) fail with `TS2416`. Method parameters follow bivariance for methods and are checked strictly for function-typed properties under `strictFunctionTypes`.

**Q5. When would you choose an abstract class over an interface + base class?**

**A.** When you want one construct that gives both the **contract** (abstract members) and **shared code**, and `instanceof` support. Use an interface when multiple unrelated classes (or plain objects) must satisfy it, or when mocking with plain objects. A common design: interface for the contract, an optional abstract base for convenience, concrete classes `extends Base implements Interface`.

## [66. Constructor Parameter Properties](../../typescript-notes/04-classes-oop/066-constructor-parameter-properties.md)

**Q. Tricky interview question**

```typescript
class B {
  z = this.y * 2; // field initializer that reads a parameter property
  constructor(public y: number) { // y is assigned in the constructor
    console.log(this.z); // what prints for new B(5)?
  }
}
new B(5);
```

**A.** the compiler reports `error TS2729: Property 'y' is used before its initialization.` - and if you run it anyway (tsx/esbuild, target ES2022 with `useDefineForClassFields`) it prints `NaN`, because the class-field initializer `z = this.y * 2` runs **before** the constructor assigns `this.y = y` (`undefined * 2`). Fix: assign inside the constructor body (`this.z = this.y * 2`), which prints `10`. Interview point: parameter properties are assigned at the start of the constructor body, not before field initializers.

**Q1. What exactly is a parameter property?**

**A.** A constructor parameter that carries `public`, `private`, `protected`, `readonly` (or `override`). TS declares a field of that name and assigns the argument automatically.

**Q2. Does `constructor(x: number)` create a field `x`?**

**A.** No. Only parameters with a modifier become fields. Without a modifier `x` is a local parameter that disappears after the constructor ends.

**Q3. Is this ES syntax? What does the compiler emit?**

**A.** No, it is TypeScript-only. The compiler emits `this.x = x;` at the start of the constructor (after `super()` when extending). That is why Babel/esbuild/tsx need TS support and why Node's type stripping and `erasableSyntaxOnly` reject it (same family as `enum` and `namespace`).

**Q4. Can you use `#private` with a parameter property?**

**A.** No. ES private names (`#x`) cannot be used on parameters. Use TS `private` (compile-time only) or declare `#x` as a normal field and assign it manually.

**Q5. Why is it popular in NestJS/Angular?**

**A.** Constructor injection. Frameworks read the constructor parameter types (via `emitDecoratorMetadata`) to know what to inject, and parameter properties turn each injected dependency into a field in one line.

## [67. Decorators (experimental vs TC39 standard)](../../typescript-notes/04-classes-oop/067-decorators-experimental-vs-tc39-standard.md)

**Q. Tricky interview question**

```typescript
function a(_v: Function, c: ClassMethodDecoratorContext) { console.log("a", c.name); }
function b(_v: Function, c: ClassMethodDecoratorContext) { console.log("b", c.name); }
class T {
  @a
  @b
  go() {}
}
new T(); new T();
```
**Q: What is printed?**

**A.** `b go` then `a go`, printed **once** — not twice. Decorators run at **class definition**, not per instance, and the one closest to the method (`@b`) is applied first. Creating two instances prints nothing more. (Decorator *expressions* are evaluated top-to-bottom, but *applied* bottom-to-top.)

**Q1. What are the two decorator systems in TypeScript?**

**A.** Experimental/legacy (`experimentalDecorators`, signature `(target, key, descriptor)`, supports parameter decorators and `emitDecoratorMetadata`) and standard TC39 (TS 5.0+, signature `(value, context)`, no flag, no parameter decorators yet).

**Q2. Why does NestJS still use experimental decorators?**

**A.** Its DI relies on `emitDecoratorMetadata` (constructor parameter types emitted at runtime) and on parameter decorators like `@Body()`/`@Param()`. Standard decorators offer neither, so Nest, TypeORM and Angular stay on the legacy system.

**Q3. When does a decorator run - at class definition or on each call?**

**A.** At class definition (once). What it **returns** — a wrapper function — runs on each call. Confusing these two is the most common interview slip.

**Q4. What is a decorator factory?**

**A.** A function that returns a decorator, so you can pass config: `@retry(3)`. `retry(3)` is evaluated first and yields the real decorator.

**Q5. How do you type a standard method decorator?**

**A.** Generic over `This`, `Args` and `Return`: `(value: (this: This, ...args: Args) => Return, context: ClassMethodDecoratorContext<This, ...>)` and return a function with the same signature, so the decorated method keeps its type.

## [68. Mixins](../../typescript-notes/04-classes-oop/068-mixins.md)

**Q. Tricky interview question**

```typescript
type Constructor<T = {}> = new (...args: any[]) => T;
function A<T extends Constructor>(B: T) { return class extends B { who = "A"; }; }
function B<T extends Constructor>(Base: T) { return class extends Base { who = "B"; }; }
class Root {}
class X extends A(B(Root)) {}
console.log(new X().who);
```

**A.** `"A"`. `A(B(Root))` creates the chain `Root -> B-class -> A-class -> X`. Field initializers run from the base downward, so `B` sets `who = "B"` first and then `A` overwrites it with `"A"`. **The outermost mixin wins.** Verified by running it with `tsx`: prints `A`, and `tsc --strict` raises no error - same-named members silently override, so mixin order matters.

**Q1. What is a mixin and why not just use inheritance?**

**A.** A function `Class -> Class` that adds behaviour. Single inheritance forces one parent; mixins give composition of several capabilities without a deep tree.

**Q2. Why must the mixin constructor be `(...args: any[])`?**

**A.** The compiler cannot know the base constructor's parameters at generic level, so it requires the constructor to forward everything. TS2545 otherwise.

**Q3. Mixins vs interface + `implements`?**

**A.** `implements` only checks shape, no code is shared. A mixin shares **implementation** and the type. Interfaces are for contracts, mixins for reuse.

**Q4. Mixins vs composition (has-a)?**

**A.** Composition (`this.audit = new AuditTrail()`) is simpler and avoids name collisions; prefer it unless you need the behaviour to appear directly on the instance or to be used across many entities.

**Q5. How do you constrain a mixin to classes that already have certain members?**

**A.** `Constructor<HasId>` - e.g., `TBase extends Constructor<{ id: number }>`; inside the mixin `this.id` is then typed.

## [69. Generic Classes](../../typescript-notes/04-classes-oop/069-generic-classes.md)

**Q. Tricky interview question**

```typescript
class Box<T> { constructor(public v: T) {} }
const a = new Box("x"); // type?
const b = new Box<"x">("x"); // type?
let c = new Box("x");
c = new Box("y"); // error?
```

**A.** `a` is `Box<string>` (the literal `"x"` is widened because `v` is a mutable property) and `b` is `Box<"x">`. `c = new Box("y")` is fine because `c` is `Box<string>`. But `let d: Box<"x"> = new Box("y")` fails with `error TS2322: Type 'Box<"y">' is not assignable to type 'Box<"x">'.` To keep the literal use `new Box("x" as const)` or an explicit `<"x">`.

**Q1. Why can't static members use the class's `T`?**

**A.** Statics exist once per class, not per instance, while `T` is fixed per instance. A static method can declare its own `<U>`.

**Q2. How do you restrict `T` to objects with an `id`?**

**A.** `class Repo<T extends { id: string }>`; the body can then use `item.id`.

**Q3. Can a generic class have a default type parameter?**

**A.** Yes: `class Cache<V = unknown>`. Callers may omit it; defaults must come after required parameters.

**Q4. Difference between a class type parameter and a method type parameter?**

**A.** Class `T` is fixed when the instance is created. Method `<U>` is chosen at each call (like `Box.map<U>`).

**Q5. Are generics erased at runtime?**

**A.** Yes. `Stack<number>` and `Stack<string>` are the same JS class; `T` cannot be used in `instanceof` or `new T()`. To create instances pass a constructor: `create(ctor: new () => T)`.

## [70. this Typing in Classes + Method Chaining](../../typescript-notes/04-classes-oop/070-this-typing-in-classes-and-method-chaining.md)

**Q. Tricky interview question**

```typescript
class A {
  who(): this { return this; }
}
class B extends A { b = 1; }
const x = new B().who();
const y = (new B() as A).who();
```

**A.** `x` is `B` (polymorphic `this` resolves to the receiver's type), `y` is `A` (the receiver was widened to `A` by the cast). Follow-up: `this` as a return type is **not** the same as the class name - it also means subclass overrides must return their own `this`. And the polymorphic `this` type cannot be used in `static` members.

**Q1. What is the difference between returning `this` and returning the class name?**

**A.** The class name is fixed (`Base`), so subclass members are lost after the call. `this` is polymorphic: it is the type of the object the method was called on, which keeps chaining correct in subclasses.

**Q2. What is the `this` parameter and is it emitted in JavaScript?**

**A.** A fake first parameter (`function f(this: T, ...)`) that only tells the compiler what `this` must be. It is erased from the output. Calls with the wrong receiver fail with TS2684.

**Q3. Why do class methods lose `this` when passed to Express/React?**

**A.** `this` is decided at call time in JS, not definition time. A detached method is called with `this === undefined` (strict mode). Use arrow properties or `.bind(this)`.

**Q4. Arrow property vs method - trade-offs?**

**A.** Arrow properties are created per instance (more memory, not on the prototype, hard to override with `super.method()` or spy on prototype). Methods are shared on the prototype. Use arrows only for callbacks.

**Q5. What is `this is T` ?**

**A.** A type predicate on `this`: `isBusiness(): this is BusinessAccount`. When it returns true, TS narrows the receiver, like a normal user-defined type guard.
