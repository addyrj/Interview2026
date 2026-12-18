# Oop Q&A

## Important scenario Q&A

**Q. A derived class needs one behavior changed but duplicates initialization. What design would you try?**

**A.** Define the invariant in a shared constructor or compose a helper. Verify both implementations meet the same public contract.

## [081. OOP Introduction — Complete Guide](../../python-notes/03-oop/081-oop-intro.md)

**Q1. What are the 4 pillars of OOP?**

**A.** (1) **Encapsulation**: bundling data + methods, hiding internal state. Python: `_private` (convention), `__mangled` (name mangling). (2) **Inheritance**: subclass inherits parent's attributes/methods — code reuse. Python supports multiple inheritance. (3) **Polymorphism**: same interface works with different types — `process_payment()` works for Stripe, Razorpay, PayPal. (4) **Abstraction**: hide complex implementation behind simple interface — user calls `process_payment()`, doesn't know it's making HTTP calls to Stripe API.

**Q2. What is `self` in Python and why is it explicit?**

**A.** `self` refers to the current instance. Python requires it explicitly as the first parameter of every instance method — unlike Java/JS which use implicit `this`. Guido van Rossum: explicit is better than implicit (Zen of Python). When you call `account.deposit(100)`, Python translates it to `BankAccount.deposit(account, 100)` — `account` becomes `self`. `self` is just a convention — you could name it anything, but don't.

**Q3. What is Method Resolution Order (MRO) in Python?**

**A.** MRO defines the order Python searches for methods in an inheritance hierarchy. Python uses C3 linearization algorithm. `ClassName.__mro__` shows the order. For `class C(A, B)`: Python searches C → A → B → object. With diamond inheritance: `class D(B, C)` where both B, C inherit A: MRO ensures A is only searched once. `super()` follows MRO — it doesn't just call the parent class, it calls the NEXT class in MRO. This makes cooperative multiple inheritance work correctly.

**Q4. What is the difference between `__repr__` and `__str__`?**

**A.** `__repr__`: developer-facing representation — should be unambiguous, ideally valid Python code to recreate the object: `BankAccount(owner='Priya', balance=1000.00)`. Called by `repr()` and in REPL. `__str__`: user-facing representation — readable for display: `"Priya's account ($1000.00)"`. Called by `str()`, `print()`, and `f"{obj}"`. If only `__repr__` is defined, `__str__` falls back to it. If only `__str__` is defined, `__repr__` stays as the default memory address. Rule: always define `__repr__` — it helps debugging.

**Q5. When should you use `@property` instead of `get_balance()` method?**

**A.** Use `@property` when: the value is an attribute conceptually (balance, name, age), computation is cheap, no side effects, no arguments needed. Use a regular method when: it takes arguments, has significant side effects, or involves heavy computation. `account.balance` (property) reads more naturally than `account.get_balance()`. Properties also allow validation in setters: `@balance.setter def balance(self, v): if v < 0: raise ValueError(...)`. Java-style `get_x()/set_x()` is not Pythonic — use properties or direct attribute access.

**Q. Tricky interview question**

**Q**: What is the difference between `@classmethod` and `@staticmethod`?

**A.** `@classmethod`: first parameter is `cls` (the class itself) — has access to class attributes and can call other class methods. Use for: alternative constructors (`cls(...)`) and factory methods. `@staticmethod`: no implicit first parameter — just a regular function namespaced inside the class. No access to class or instance. Use for: utility functions logically related to the class but not needing class state. Example: `BankAccount.create_savings()` needs `cls` to call `cls(owner, initial)` — use `@classmethod`. `BankAccount.validate_amount(100)` doesn't need the class — use `@staticmethod`.

## [082. Class + Object](../../python-notes/03-oop/082-class-and-object.md)

**Q1. What is the difference between a class and an object?**

**A.** A class is the blueprint; an object (instance) is one concrete thing created from it. `Dog` is a class, `Dog('Tommy')` is an object. Classes are created once, objects as many times as needed.

**Q2. What does `self` mean?**

**A.** `self` is the object on which the method is being called. Python passes it automatically as the first argument: `d.bark()` becomes `Dog.bark(d)`. The name `self` is only a convention, but everyone follows it.

**Q3. Is a class an object in Python?**

**A.** Yes. Everything is an object. A class is an instance of `type`, so you can store it in a variable, pass it to a function and create it at runtime with `type('Name', (), {})`.

**Q4. How do you check if an object belongs to a class?**

**A.** `isinstance(obj, Dog)` returns True for Dog and its subclasses. `type(obj) is Dog` checks the exact class only. Prefer `isinstance` in normal code.

**Q5. Where does Python store an object's attributes?**

**A.** In `obj.__dict__`, a normal dictionary, unless the class uses `__slots__`. Methods and class variables live in `Class.__dict__`. This is why attributes can be added dynamically.

**Q. Tricky interview question**

```python
# What will this output?
class Box:
    items = []
    def __init__(self, n):
        self.n = n
a = Box(1); b = Box(2)
a.items.append(a.n)
print(b.items, a is b, Box(1) == Box(1))
print(a.__dict__, Box.items)
```

Output:
```
[1] False False
{'n': 1} [1]
```

**A.** `items` is a class variable, so `a.items` and `b.items` are the same list; appending through `a` changes what `b` sees, giving `[1]`. `a is b` is `False` because they are two different objects. `Box(1) == Box(1)` is `False` because without `__eq__` Python compares identity. The instance dictionary only holds `n`, because `items` was never assigned on the instance; the list lives on `Box`.

## [083. __init__ Method](../../python-notes/03-oop/083-init-method.md)

**Q1. Is `__init__` a constructor?**

**A.** Almost. It is the initialiser. The real constructor is `__new__`, which creates the object. `__init__` fills it. In everyday code people call `__init__` the constructor.

**Q2. Can a class have two `__init__` methods?**

**A.** No. The second definition replaces the first. Use default arguments, `*args`, or alternate constructors with `@classmethod` such as `from_dict`.

**Q3. What is wrong with `def __init__(self, items=[])`?**

**A.** The default list is created once when the function is defined and reused by every call, so objects share it. Use `None` and create a new list inside.

**Q4. What happens if `__init__` raises an exception?**

**A.** Object creation fails and the exception reaches the caller; no object is returned. This is how you enforce validation, for example raising `ValueError` for bad input.

**Q5. When does `__init__` not run?**

**A.** When `__new__` returns something that is not an instance of the class, or when objects are created without calling it, such as `pickle`/`copy` restoring state or `object.__new__(cls)` used directly.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __init__(self):
        print("A init")
        return None
    def __new__(cls):
        print("A new")
        return super().__new__(cls)
class B:
    def __new__(cls):
        return 42
    def __init__(self):
        print("B init")
a = A()
b = B()
print(type(b))
```

Output:
```
A new
A init
<class 'int'>
```

**A.** `__new__` always runs first and creates the object, then `__init__` runs, so A prints `A new` then `A init`. For B, `__new__` returns `42`, which is not an instance of B, so Python skips `__init__` and `B init` is never printed. `b` is therefore the integer 42 and `type(b)` is `int`. `__init__` only runs when `__new__` returns an instance of the class.

## [084. Instance vs Class Variables](../../python-notes/03-oop/084-instance-vs-class-variables.md)

**Q1. What is the difference between class and instance variables?**

**A.** Instance variables are stored per object in `obj.__dict__`; class variables are stored once on the class and shared. Lookup checks the instance first, then the class and its parents.

**Q2. What happens when you assign to a class variable through an instance?**

**A.** Python creates a new instance variable with the same name that hides the class variable for that object only. The class variable and other objects stay unchanged. Delete it with `del obj.x` to see the class value again.

**Q3. Why are mutable class variables dangerous?**

**A.** Lists and dicts are mutated in place, so `obj.items.append(1)` changes the one shared list and all objects see it. No assignment happens, so no shadow is created. Use `__init__` for per-object containers.

**Q4. How do you keep a count of created objects?**

**A.** Use a class variable and update it with the class name or `type(self)`: `Student.count += 1` inside `__init__`. In threaded code protect it with a lock or use `itertools.count()`.

**Q5. Do subclasses share class variables with the parent?**

**A.** They read the parent's value until they define their own. Assigning `Child.x = 5` creates a separate variable on Child and the parent keeps its value. Mutating a shared list affects both.

**Q. Tricky interview question**

```python
# What will this output?
class C:
    x = 1
a, b = C(), C()
a.x += 1
C.x += 10
print(a.x, b.x, C.x)
b.y = 5
print(hasattr(C, "y"), C().__dict__)
```

Output:
```
2 11 11
False {}
```

**A.** `a.x += 1` reads 1 from the class and writes 2 onto `a` as an instance variable (shadowing). `C.x += 10` changes the class variable to 11. `a.x` is still 2, but `b` has no own `x`, so it sees 11. Output: `2 11 11`. Then `b.y = 5` creates an attribute only on `b`; the class has no `y` and a new `C()` has an empty `__dict__`, giving `False {}`.

## [085. Instance Methods](../../python-notes/03-oop/085-instance-methods.md)

**Q1. What is `self` and who passes it?**

**A.** `self` is the object the method is called on. Python passes it automatically when you call `obj.method()`; the function becomes a bound method that stores the object in `__self__`.

**Q2. What is the difference between a function and a bound method?**

**A.** Accessed on the class, `Class.m` is a plain function and needs the object passed by hand. Accessed on an object, `obj.m` is a bound method with the object already attached. Both live in `Class.__dict__` as a single function.

**Q3. Can an instance method be called without an object?**

**A.** Yes, `Class.method(obj)` works and is how `super()` and explicit parent calls operate. `Class.method()` with nothing raises TypeError for the missing `self`.

**Q4. How do you implement method chaining?**

**A.** Return `self` from each mutating method: `def where(self, c): ...; return self`. In Python 3.11+ annotate it with `typing.Self` so subclasses keep their own type.

**Q5. Are methods copied for every object?**

**A.** No. Methods exist once on the class. Each object only stores its data; `obj.m` creates a cheap bound method when accessed. This is why 1 million objects do not mean 1 million copies of the code.

**Q. Tricky interview question**

```python
# What will this output?
class P:
    def show(self):
        return "P"
p = P()
f = p.show
P.show = lambda self: "patched"
print(f(), p.show())
p.show = lambda: "instance"
print(p.show(), P().show())
```

Output:
```
P patched
instance patched
```

**A.** `f = p.show` creates a bound method holding the ORIGINAL function, so patching the class later does not change `f()`; it still returns `P`. `p.show()` finds the patched class function and returns `patched`. Next, `p.show = lambda: ...` stores a plain function in the instance dictionary; instance attributes win over class functions, and since it is not bound it needs no `self`, so `p.show()` returns `instance`. A fresh `P()` has no such attribute and uses the patched class method: `patched`.

## [086. Class Methods (@classmethod)](../../python-notes/03-oop/086-class-methods.md)

**Q1. What is a class method and when do you use it?**

**A.** A method that receives the class as `cls`. Use it for alternate constructors (`from_json`, `from_env`), factory logic and operations on class-level data.

**Q2. Difference between instance, class and static methods?**

**A.** Instance methods get `self` and use object data. Class methods get `cls` and use class data or build objects. Static methods get nothing and are plain functions placed in the class for organisation.

**Q3. Why use `cls(...)` instead of the class name?**

**A.** Subclasses calling the factory then get an object of their own type, and renaming the class does not break the code. It follows the open-closed principle.

**Q4. Can a class method be called on an instance?**

**A.** Yes. `obj.method()` still binds the class (`type(obj)`), not the object. It is rarely done because it confuses readers.

**Q5. How does Python implement `@classmethod`?**

**A.** It is a descriptor. Accessing `Class.m` calls `classmethod.__get__`, which returns a bound method whose `__self__` is the class. You can check `Class.m.__self__ is Class`.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    name = "A"
    @classmethod
    def make(cls):
        return cls.name
class B(A):
    name = "B"
print(A.make(), B.make(), B().make())
A.make = lambda: "new"
print(A.make())
```

Output:
```
A B B
new
```

**A.** `cls` is the class used for the call, so `A.make()` reads `A.name` = `A`, and both `B.make()` and `B().make()` read `B.name` = `B`; output `A B B`. Then `A.make = lambda: 'new'` replaces the class method on the class itself with a plain function (not bound), so `A.make()` returns `new` with no arguments needed.

## [087. Static Methods (@staticmethod)](../../python-notes/03-oop/087-static-methods.md)

**Q1. What is a static method?**

**A.** A function inside a class that receives neither `self` nor `cls`. It is called on the class or an instance and behaves exactly like a normal function.

**Q2. When should you choose staticmethod over a module function?**

**A.** When the helper is conceptually tied to the class and you want it discoverable as `Invoice.gst`, or when subclasses should be able to override it. Otherwise a module-level function is simpler and more Pythonic.

**Q3. Static vs class method?**

**A.** A class method gets `cls` and can create instances or read class data; a static method gets nothing. If you find yourself writing the class name inside a static method, you probably want a class method.

**Q4. Can a static method access class variables?**

**A.** Only by naming the class explicitly (`Config.rate`). It has no `cls`, so it will not follow subclasses. Use a classmethod for that.

**Q5. Does a static method create a bound method?**

**A.** No. `type(Class.m)` is a plain `function`, and `Class.__dict__['m']` is a `staticmethod` object. The descriptor returns the original function without binding.

**Q. Tricky interview question**

```python
# What will this output?
class T:
    @staticmethod
    def f(x):
        return x * 2
    g = f
    h = staticmethod(lambda x: x + 1)
print(T.g(2), T().f(3), T.h(4))
class U:
    def f(x):
        return x
print(U.f(5))
try:
    U().f(5)
except TypeError as e:
    print("TypeError")
```

Output:
```
4 6 5
5
TypeError
```

**A.** Inside the class body `g = f` copies the staticmethod object, so `T.g(2)` is 4; `T().f(3)` is 6 because static methods ignore the instance; `T.h(4)` is 5 (wrapping a lambda with `staticmethod()` works the same as the decorator). In class `U`, `f(x)` has no decorator: called on the class it is a plain function, so `U.f(5)` returns 5, but `U().f(5)` passes the instance AND 5, giving two arguments to a one-parameter function: TypeError.

## [088. Properties (@property)](../../python-notes/03-oop/088-properties.md)

**Q1. What is a property and why use it?**

**A.** A property exposes a method as an attribute. Use it for validation, read-only values, computed fields and for evolving a public attribute into logic without breaking callers.

**Q2. How do you make a read-only attribute?**

**A.** Define only the getter with `@property`. Assigning raises `AttributeError: property 'x' of 'C' object has no setter`.

**Q3. Difference between `@property` and `@cached_property`?**

**A.** `property` runs the function on every access. `functools.cached_property` runs it once and stores the result in the instance `__dict__`, so later reads are plain attribute reads. It needs a `__dict__` (not slots) and is not thread-locked since Python 3.12.

**Q4. Why does a property beat the instance dictionary?**

**A.** `property` defines both `__get__` and `__set__`, making it a data descriptor, which Python checks before `obj.__dict__`. A non-data descriptor (a plain function) loses to the instance dictionary.

**Q5. Should you start with getters and setters in Python?**

**A.** No. Start with plain public attributes. If you later need validation or computation, convert to a property; callers do not change. This is why Python code has few `get_x()` methods.

**Q. Tricky interview question**

```python
# What will this output?
class R:
    def __init__(self):
        self.calls = 0
    @property
    def v(self):
        self.calls += 1
        return self.calls
r = R()
print(r.v, r.v, r.calls)
r.__dict__["v"] = 99
print(r.v)
class S:
    @property
    def v(self):
        return self.v
try:
    S().v
except RecursionError:
    print("RecursionError")
```

Output:
```
1 2 2
3
RecursionError
```

**A.** Each read of `r.v` runs the function, so `r.v` gives 1, then 2, and `r.calls` is 2: output `1 2 2`. Writing `v` directly into `r.__dict__` does not help: a property is a data descriptor, so it always beats the instance dictionary. Reading `r.v` runs the function again (calls becomes 3) and returns `3`, not 99. Class `S` returns `self.v` which calls the same property again forever, so Python raises `RecursionError`.

## [089. Getter + Setter + Deleter](../../python-notes/03-oop/089-getter-setter-deleter.md)

**Q1. How do you add validation to an attribute without changing callers?**

**A.** Rename storage to `_x`, add `@property` getter and `@x.setter` setter. Callers keep writing `obj.x = value`; the setter validates and stores.

**Q2. What does `@x.setter` actually do?**

**A.** It calls `property.setter(func)`, which returns a new property object that copies the getter and adds your function as the setter. That is why all methods must share the same name: the last assignment to the name is the final combined property.

**Q3. When does the deleter run?**

**A.** When code executes `del obj.x`. Use it for cleanup like closing a connection or removing a cache entry. It does not run on garbage collection; that is `__del__`.

**Q4. Can you make an attribute write-once?**

**A.** Yes: in the setter check if `_x` already exists (`hasattr`) and raise `AttributeError` on a second assignment. Or use a frozen dataclass for fully immutable objects.

**Q5. Property setters vs Pydantic validators?**

**A.** Setters validate mutable objects at assignment time. Pydantic validators run when data is parsed (request bodies, settings). Pydantic models can also validate on assignment with `validate_assignment=True`.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __init__(self):
        self._x = 0
    @property
    def x(self):
        return self._x
    @x.setter
    def x(self, v):
        self._x = v * 2
a = A()
a.x = 5
a.x += 1
print(a.x)
a.__dict__["x"] = 777
print(a.x)
class B:
    @property
    def p(self): return 1
    @p.setter
    def q(self, v): pass
print(type(B.p).__name__, type(B.q).__name__, B.p is B.q)
```

Output:
```
22
22
property property False
```

**A.** `a.x = 5` runs the setter, so `_x` becomes 10. `a.x += 1` means read (10), add 1, then assign 11 through the setter, which doubles it to 22; printed `22`. Putting 777 in `__dict__` has no effect because the property is a data descriptor and wins, so it prints `22` again. In class `B`, `@p.setter` applied to a function named `q` creates a NEW property `q` (a copy of `p` with a setter), so both are `property` objects but different ones: `property property False`.

## [090. Inheritance — Complete Guide](../../python-notes/03-oop/090-inheritance-complete-guide.md)

**Q1. What is inheritance and why use it?**

**A.** It lets a child class reuse and extend a parent class. It removes duplicated code and enables polymorphism, where code written for the parent works with all children.

**Q2. What is method overriding?**

**A.** A child defines a method with the same name as the parent. Python finds the child's version first in the MRO. Use `super().method()` inside it to extend rather than replace the parent logic.

**Q3. Inheritance vs composition?**

**A.** Inheritance is IS-A (Dog is an Animal); composition is HAS-A (Car has an Engine). Prefer composition when the relation is not truly IS-A, because inheritance couples the child tightly to the parent's internals.

**Q4. What is an abstract base class?**

**A.** A class using `ABC` with `@abstractmethod` that cannot be instantiated until children implement every abstract method. It documents a contract, like an interface.

**Q5. How do you check inheritance relations?**

**A.** `issubclass(Child, Parent)` for classes, `isinstance(obj, Parent)` for objects, `Child.__bases__` for direct parents and `Child.__mro__` for the full search order.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __init__(self):
        self.v = self.val()
    def val(self):
        return "A"
class B(A):
    def val(self):
        return "B"
class C(A):
    def __init__(self):
        self.extra = 1
print(B().v)
print(hasattr(C(), "v"))
print(isinstance(True, int), issubclass(bool, int), type(True) == int)
```

Output:
```
B
False
True True False
```

**A.** In `A.__init__`, `self.val()` is looked up on the real object, which is a `B`, so it calls B's `val` and prints `B` (this is polymorphism, and also why calling overridable methods inside `__init__` is risky). Class `C` overrides `__init__` without calling the parent, so `v` is never set: `False`. Finally `bool` is a subclass of `int`, so `isinstance(True, int)` and `issubclass(bool, int)` are `True`, but `type(True)` is exactly `bool`, so the last comparison is `False`.

## [091. Single Inheritance](../../python-notes/03-oop/091-single-inheritance.md)

**Q1. What is single inheritance?**

**A.** A class that derives from exactly one parent class. Multilevel inheritance is a chain of single inheritance (A to B to C).

**Q2. What does `super()` return?**

**A.** A proxy object that delegates attribute lookup to the next class after the current one in the MRO of `type(self)`. In single inheritance this is simply the parent.

**Q3. Why prefer `super()` to `Parent.method(self)`?**

**A.** It follows the MRO, so it keeps working if the base class is renamed or if multiple inheritance is introduced later, and it avoids calling a shared base twice.

**Q4. Is `object` always a parent?**

**A.** Yes. Every class implicitly inherits from `object` (Python 3), so `class A:` equals `class A(object):`. It is the last item of every MRO.

**Q5. How do you stop a class from being subclassed?**

**A.** Python has no `final` keyword at runtime; use `typing.final` for type checkers, or raise an error in `__init_subclass__`. It is mainly a documentation tool.

**Q. Tricky interview question**

```python
# What will this output?
class P:
    x = "P"
    def get(self):
        return self.x
class C(P):
    x = "C"
    def get(self):
        return super().get() + "!"
print(C().get(), P().get())
C.x = "changed"
print(C().get())
del C.x
print(C().get())
print(C.__bases__, C.__base__.__name__)
```

Output:
```
C! P
changed!
P!
(<class '__main__.P'>,) P
```

**A.** `super().get()` runs P's `get`, but `self` is still a `C` object, so `self.x` finds `C.x` = `C`; result `C!`, while `P().get()` is `P`. Setting `C.x = 'changed'` changes what `self.x` finds: `changed!`. After `del C.x` the attribute disappears from C and the lookup falls back to P: `P!`. `__bases__` is a tuple with the direct parents, `__base__` is the single main parent.

## [092. Multiple Inheritance](../../python-notes/03-oop/092-multiple-inheritance.md)

**Q1. What is multiple inheritance?**

**A.** A class with more than one parent. It receives methods and attributes from all of them, searched in the order given by the MRO.

**Q2. What is the diamond problem and how does Python solve it?**

**A.** When B and C both inherit from A and D inherits from B and C, A's method could run twice or be ambiguous. Python's C3 linearization produces a single consistent order (D, B, C, A) and `super()` calls each class once.

**Q3. What is a mixin?**

**A.** A small class that adds one focused ability (JSON output, logging, timestamps) and is not meant to be used alone. Put mixins before the main base class in the bases list.

**Q4. Why does `super()` not always mean 'the parent'?**

**A.** `super()` returns the next class after the current one in the MRO of the object's real type. In a diamond, `super()` inside B can call C, not A.

**Q5. When would you avoid multiple inheritance?**

**A.** When parents have overlapping state or methods, when you cannot guarantee cooperative `super()` use, or when composition (holding another object) is simpler. Keep mixins stateless.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def f(self): return "A"
class B(A):
    pass
class C(A):
    def f(self): return "C"
class D(B, C):
    pass
class E(C, B):
    pass
print(D().f(), E().f())
class X:
    def __init__(self): print("X")
class Y:
    def __init__(self): print("Y")
class Z(X, Y):
    pass
Z()
```

Output:
```
C C
X
```

**A.** Many expect `D().f()` to return `A` because B inherits from A. But the MRO of D is D, B, C, A, object. B has no `f` of its own, so the search continues to C, which defines it; A comes after C. So both D and E return `C`. For Z, Python finds `__init__` in X first and runs only that, because X's init does not call `super().__init__()`; Y's init never runs. Output: `C C` then `X`.

## [093. MRO — Method Resolution Order](../../python-notes/03-oop/093-mro-method-resolution-order.md)

**Q1. What is MRO?**

**A.** The order in which Python searches a class and its ancestors for attributes and methods. View it with `Class.__mro__` or `Class.mro()`; `object` is always last.

**Q2. Which algorithm does Python use and what are its rules?**

**A.** C3 linearization (since Python 2.3). Rules: a class comes before its parents (monotonic), and the order of the bases in the class statement is preserved. If both cannot be satisfied, TypeError is raised.

**Q3. How does `super()` use the MRO?**

**A.** `super()` finds the current class in `type(self).__mro__` and starts the search at the next class. With cooperative methods it creates a chain that visits every class once.

**Q4. Why does `class Bad(A, B)` fail when B inherits A?**

**A.** A would have to be before B (listed first) and after B (parent after child). No consistent order exists, so Python raises `TypeError: Cannot create a consistent method resolution order`.

**Q5. How do you start `super()` search from a specific class?**

**A.** Use the two-argument form `super(Left, obj)` which starts after `Left` in `type(obj).__mro__`. It is rarely needed; mostly useful for debugging or teaching.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def go(self): print("A", end=" ")
class B(A):
    def go(self):
        print("B", end=" "); super().go()
class C(A):
    def go(self):
        print("C", end=" "); super().go()
class D(B, C):
    def go(self):
        print("D", end=" "); super().go()
D().go(); print()
B().go(); print()
print([k.__name__ for k in D.mro()])
```

Output:
```
D B C A 
B A 
['D', 'B', 'C', 'A', 'object']
```

**A.** `D.mro()` is D, B, C, A, object. `super()` in each class calls the next class in THAT list, so `D().go()` prints `D B C A`: B's `super().go()` goes to C, not A. For a plain `B()` object the MRO is only B, A, object, so the same method prints `B A`. This shows that `super()` depends on the type of the object, not on where the code is written.

## [094. super() Function](../../python-notes/03-oop/094-super-function.md)

**Q1. What does `super()` actually return?**

**A.** A proxy object (type `super`) bound to the instance. Attribute lookups on it start searching `type(self).__mro__` after the class where `super()` was written. It is not simply "the parent class".

**Q2. Why does zero-argument `super()` work in Python 3 but needed `super(Child, self)` in Python 2?**

**A.** The compiler creates a hidden `__class__` cell for any method that uses the name `super`. At runtime `super()` reads `__class__` and the first argument of the method (`self`). In Python 3 you can still write `super(Child, self)` explicitly, which is rarely needed.

**Q3. What is MRO and how do you see it?**

**A.** MRO is the order Python searches classes for an attribute. It is computed by C3 linearization, which keeps children before parents and respects the order of bases. See it with `Cls.__mro__` or `Cls.mro()`.

**Q4. How should `__init__` signatures look in cooperative multiple inheritance?**

**A.** Each class takes the arguments it needs (keyword-only is safest), takes `**kwargs`, and forwards them with `super().__init__(**kwargs)`. The last class (usually a base that rejects unknown kwargs) ends the chain.

**Q5. Is calling `super().__init__()` always required?**

**A.** No, but almost always wise. If the parent does setup (attributes, registration, validation), skipping it leaves the object half-built. Skip it only when you deliberately replace the parent's whole initialization.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def go(self) -> None:
        print("A")

class B(A):
    def go(self) -> None:
        print("B start")
        super().go()
        print("B end")

class C(A):
    def go(self) -> None:
        print("C start")
        super().go()
        print("C end")

class D(B, C):
    def go(self) -> None:
        print("D start")
        super().go()
        print("D end")

D().go()
```

**A.** The MRO of `D` is `D, B, C, A, object`. So `super()` inside `B` does NOT go to `A`; it goes to `C` (the next class after B in D's MRO). Output: `D start`, `B start`, `C start`, `A`, `C end`, `B end`, `D end`. `A` runs only once. That is why `super()` means "next in MRO", not "parent".

## [095. Abstract Classes (ABC)](../../python-notes/03-oop/095-abstract-classes-abc.md)

**Q1. How does Python stop you from instantiating an abstract class?**

**A.** `ABCMeta` stores abstract names in `__abstractmethods__`. `object.__new__` checks that the set is empty and otherwise raises `TypeError`. This check happens at instantiation, not at class definition.

**Q2. ABC vs a normal base class that raises `NotImplementedError`?**

**A.** `NotImplementedError` fails only when the method is called (late). ABC fails when the object is created (early) and tools like mypy can see the contract. Use ABC for real contracts.

**Q3. Can an abstract class have a constructor and normal methods?**

**A.** Yes. It can hold `__init__`, concrete helpers and class variables. Only the `@abstractmethod` ones must be overridden. This is the "template method" pattern.

**Q4. What are abstract classmethods and staticmethods?**

**A.** Stack the decorators: `@classmethod` above `@abstractmethod`. Children must provide a classmethod with that name. Example: an abstract `from_config(cls, cfg)` factory.

**Q5. ABC or `Protocol`?**

**A.** ABC uses nominal typing: classes must inherit it (and can share code). `typing.Protocol` uses structural typing: any class with the right methods qualifies, no inheritance. Use ABC when you need shared logic or runtime enforcement.

**Q. Tricky interview question**

```python
# What will this output?
from abc import ABC, abstractmethod

class A(ABC):
    @abstractmethod
    def f(self) -> int: ...

class B(A):
    pass

B.f = lambda self: 1          # patch the method AFTER class creation
try:
    print(B().f())
except TypeError as e:
    print("TypeError")
```

**A.** It prints `TypeError`. The set of abstract names (`__abstractmethods__`) is computed once, when the class is created. Adding `f` later does not update it, so `B` is still abstract. Fix: call `abc.update_abstractmethods(B)` (Python 3.10+) after patching; then `B().f()` returns `1`.

## [096. Interfaces in Python](../../python-notes/03-oop/096-interfaces-in-python.md)

**Q1. Does Python have interfaces?**

**A.** Not as a keyword. Python uses ABCs (explicit contracts), `Protocol` (structural contracts) and plain duck typing. All three serve the interface role.

**Q2. ABC vs Protocol: when to pick which?**

**A.** Pick ABC when you control all implementations and want shared code plus runtime enforcement on instantiation. Pick Protocol when you want decoupling, need third-party classes to qualify, or want a light contract checked by mypy.

**Q3. Who enforces a Protocol?**

**A.** Static type checkers (mypy, pyright). At runtime nothing is enforced unless you use `@runtime_checkable` with `isinstance`, and then only method names are checked.

**Q4. What is structural vs nominal typing?**

**A.** Nominal: compatibility depends on declared inheritance (`class A(B)`). Structural: compatibility depends on having the right members. ABC is nominal, Protocol is structural (like TypeScript).

**Q5. How do interfaces help testing?**

**A.** Code depends on a small contract, so tests pass a fake that records calls. No network, no real database, fast and deterministic tests.

**Q. Tricky interview question**

```python
# What will this output?
from typing import Protocol, runtime_checkable

@runtime_checkable
class HasLen(Protocol):
    def __len__(self) -> int: ...

print(isinstance([1, 2], HasLen))
print(isinstance("abc", HasLen))
print(isinstance(5, HasLen))
print(isinstance(range(3), HasLen))
```

**A.** `True`, `True`, `False`, `True`. `list`, `str` and `range` have `__len__`, `int` does not. None of them inherit from `HasLen`; the check is purely structural. This is how `collections.abc.Sized` works too.

## [097. Mixins](../../python-notes/03-oop/097-mixins.md)

**Q1. What is a mixin and how is it different from a normal base class?**

**A.** A mixin is a small, focused class not meant to be instantiated alone; it adds capabilities and is combined with a main base. A normal base defines the "is-a" identity of the object. Mixin means "can-do".

**Q2. Why list mixins before the main base class?**

**A.** MRO searches left to right, so mixins come first and can override or wrap base methods (calling `super()`). If listed last, the base's version wins.

**Q3. Mixins vs composition?**

**A.** Composition (`self.logger = Logger()`) is more explicit and easier to test. Mixins are shorter and add methods directly to the class, but couple everything into one namespace. Prefer composition unless you need the methods on the object itself.

**Q4. What are the risks of mixins?**

**A.** Name clashes between mixins, hidden dependencies on host attributes, and confusing MRO when many are stacked. Keep each mixin tiny, name-prefixed methods, and document requirements.

**Q5. Can mixins use `__init_subclass__`?**

**A.** Yes. It lets a mixin validate or register every host class at definition time (for example, requiring a `table` attribute), which catches mistakes before any object exists.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def who(self) -> str:
        return "A"

class M1:
    def who(self) -> str:
        return "M1>" + super().who()

class M2:
    def who(self) -> str:
        return "M2>" + super().who()

class C(M1, M2, A):
    pass

print(C().who())
print(M1().who())
```

**A.** The first line prints `M1>M2>A`. C's MRO is `C, M1, M2, A, object`, so `super()` in `M1` goes to `M2`, and in `M2` goes to `A`. The second line raises `AttributeError: 'super' object has no attribute 'who'`, because a standalone `M1` has only `object` after it. Mixins that call `super()` can only be used inside a host that provides the method.

## [098. Encapsulation](../../python-notes/03-oop/098-encapsulation.md)

**Q1. Does Python have private variables?**

**A.** No true private. `_x` is a convention for internal use; `__x` triggers name mangling to `_Class__x`. Both can still be accessed. Python's philosophy is trust, not enforcement.

**Q2. What is the difference between `_x` and `__x`?**

**A.** `_x` is just a hint ("internal"), and `from module import *` skips such names. `__x` is rewritten to `_ClassName__x` to avoid clashes in subclasses.

**Q3. Why use `@property`?**

**A.** It gives attribute-style access with method logic: validation, computed values, read-only fields. You can start with a plain attribute and upgrade later without changing callers.

**Q4. How do you make a read-only attribute?**

**A.** Define a `@property` without a setter, or use `@dataclass(frozen=True)`, or `__slots__` plus properties. Assigning then raises `AttributeError` (or `FrozenInstanceError` for frozen dataclasses).

**Q5. What does `__slots__` do for encapsulation?**

**A.** It fixes the allowed attribute names and removes `__dict__`, so typos like `w.balence = 5` raise `AttributeError` instead of silently creating a new attribute. It also saves memory.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __init__(self) -> None:
        self.__x = 1

class B(A):
    def __init__(self) -> None:
        super().__init__()
        self.__x = 2

b = B()
print(b._A__x, b._B__x)
print(hasattr(b, "__x"))
```

**A.** `1 2` then `False`. Name mangling gives each class its own attribute: `A` stores `_A__x` and `B` stores `_B__x`, so they do not overwrite each other. A plain `__x` name does not exist on the object, so `hasattr` is `False`. This is the real purpose of double underscores: avoiding accidental clashes in subclasses.

## [099. Polymorphism](../../python-notes/03-oop/099-polymorphism.md)

**Q1. What are the kinds of polymorphism in Python?**

**A.** Subtype polymorphism (override in subclasses), duck typing (any object with the right methods), operator overloading (`__add__`, `__eq__`), and ad-hoc/generic dispatch (`functools.singledispatch`). Built-ins like `len()` are polymorphic via dunder methods.

**Q2. Does Python support method overloading?**

**A.** Not in the Java sense. Defining a method twice replaces the first. Use default arguments, `*args/**kwargs`, `typing.overload` (for type hints only), or `singledispatch` / `singledispatchmethod`.

**Q3. Overriding vs overloading?**

**A.** Overriding: a child redefines a parent's method with the same name and signature. Overloading: several methods with the same name but different parameters (not natively supported in Python).

**Q4. How does Python decide which method runs?**

**A.** It looks at the object's class and walks the MRO until it finds the name. This happens at call time (late binding), which is why one call site can run different code for different objects.

**Q5. Why is polymorphism good for maintainability?**

**A.** New behavior is added by creating a new class, not by editing existing `if/elif` chains. Existing code stays untouched and tested (open/closed principle).

**Q. Tricky interview question**

```python
# What will this output?
class Parent:
    def show(self) -> None:
        print("Parent.show ->", self.name())

    def name(self) -> str:
        return "Parent"

class Child(Parent):
    def name(self) -> str:
        return "Child"

Child().show()
Parent.show(Child())
```

**A.** Both lines print `Parent.show -> Child`. `show` is defined only in `Parent`, but `self` is a `Child` object, so `self.name()` is looked up on the real class (`Child`) first. This is dynamic dispatch: the method chosen depends on the runtime type of the object, not on where the calling code was written. This is the basis of the "template method" pattern.

## [100. Duck Typing](../../python-notes/03-oop/100-duck-typing.md)

**Q1. What is duck typing?**

**A.** Behavior-based typing: an object is usable if it has the needed methods/attributes, regardless of its class or inheritance. Python checks at call time.

**Q2. EAFP vs LBYL?**

**A.** EAFP: "try it and catch the exception" (Pythonic, avoids race conditions, fewer lookups when success is common). LBYL: "look before you leap" with `hasattr`/`isinstance` checks. Use LBYL when failing has side effects.

**Q3. How do you get type safety with duck typing?**

**A.** Use `typing.Protocol` and a checker like mypy/pyright: structural checks before runtime, with no inheritance. For runtime guards, `@runtime_checkable` or `collections.abc` classes (`Iterable`, `Sized`).

**Q4. What are the downsides of duck typing?**

**A.** Errors show up late (at call time), IDE help is weaker, and "same method name, different meaning" mistakes are possible. Mitigate with type hints, tests and Protocols.

**Q5. Name built-in duck-typed protocols.**

**A.** Iteration (`__iter__`/`__next__`), sizing (`__len__`), containers (`__getitem__`, `__contains__`), context managers (`__enter__`/`__exit__`), callables (`__call__`), file-like (`read`/`write`).

**Q. Tricky interview question**

```python
# What will this output?
class Wallet:
    def __len__(self) -> int:
        return 0

w = Wallet()
print(bool(w))
print(len(w))
if w:
    print("has money")
else:
    print("empty")
```

**A.** `False`, `0`, `empty`. A class with no `__bool__` is truth-tested using `__len__`: a length of 0 means falsy. The object "quacks" like an empty container, so Python treats it as empty even though it is not a built-in. Lesson: duck typing also covers truthiness; define `__bool__` if you want explicit control.

## [101. Operator Overloading](../../python-notes/03-oop/101-operator-overloading.md)

**Q1. Which method runs for `a + b` and what is `__radd__`?**

**A.** `type(a).__add__(a, b)` first. If it is missing or returns `NotImplemented`, Python tries `type(b).__radd__(b, a)`. This is how `3 * vector` and `sum()` (which starts at `0 + x`) work.

**Q2. What is `NotImplemented` and how is it different from `NotImplementedError`?**

**A.** `NotImplemented` is a special value returned from binary dunder methods to say "I don't know this type"; Python then tries the other side. `NotImplementedError` is an exception raised from abstract-like methods.

**Q3. What happens to `__hash__` when you define `__eq__`?**

**A.** Python sets `__hash__ = None`, making instances unhashable (cannot be dict keys or set members) unless you define `__hash__`. Frozen dataclasses generate both.

**Q4. How do you get all comparison operators cheaply?**

**A.** Use `functools.total_ordering` with `__eq__` and one of `<`, `<=`, `>`, `>=`, or a dataclass with `order=True`.

**Q5. Can you overload `and`, `or`, `not`?**

**A.** Not `and`/`or` (they short-circuit and cannot be hooked). `not` uses `__bool__`/`__len__`. You can overload bitwise `&`, `|`, `~` instead (NumPy and pandas do this for boolean masks).

**Q. Tricky interview question**

```python
# What will this output?
class N:
    def __init__(self, v: int) -> None:
        self.v = v
    def __add__(self, o: "N") -> "N":
        print("add")
        return N(self.v + o.v)
    def __iadd__(self, o: "N") -> "N":
        print("iadd")
        self.v += o.v
        return self

a = N(1)
b = a
a += N(2)
print(a is b, b.v)
x = (1, 2)
y = x
x += (3,)
print(x, y)
```

**A.** `iadd`, then `True 3`; next `(1, 2, 3) (1, 2)`. `+=` calls `__iadd__` when defined, and here it mutates the same object, so `b` (the same object) sees the change. Tuples are immutable and have no in-place add, so `x += (3,)` falls back to `x = x + (3,)` and creates a new tuple; `y` is unchanged. For lists, `+=` mutates in place (shared references change!).

## [102. Magic Methods (Dunder Methods) — Complete Guide](../../python-notes/03-oop/102-magic-methods.md)

**Q1. What is the difference between `__str__` and `__repr__`?**

**A.** `__str__`: human-readable, called by `print()` and `str()`. Should be concise and user-friendly: `"₹500.00"`. `__repr__`: developer-readable, called by `repr()` and in the REPL. Should be unambiguous and ideally recreatable: `"Money(amount=500.0, currency='INR')"`. Rule: if only one is defined, `__str__` falls back to `__repr__`. `__repr__` should look like valid Python that recreates the object.

**Q2. What is `__slots__` and why use it?**

**A.** `__slots__ = ['x', 'y']` tells Python NOT to create a `__dict__` for instances — instead use a fixed C array. Benefits: ~30-50% less memory per instance (no dict overhead), slightly faster attribute access. Downside: can't add new attributes dynamically, can't use `__dict__`. Use for classes with many instances (data records, nodes in data structures).

**Q3. What is `__call__` and when would you use it?**

**A.** `__call__` makes an instance callable like a function: `instance()`. Use cases: callable classes that maintain state (like a partial function), function factories, mock objects, classes that act as decorators. Example: `class Multiplier: def __init__(self, factor): self.factor = factor; def __call__(self, n): return n * self.factor` → `double = Multiplier(2); double(5)  # 10`.

**Q4. What does `__enter__` and `__exit__` enable?**

**A.** They implement the context manager protocol — used with `with` statements. `__enter__` runs on block entry and its return value is assigned to `as` variable. `__exit__` runs on block exit with `(exc_type, exc_val, exc_tb)`. Return `True` to suppress exceptions, `False` (or `None`) to propagate them. Used for: file handling, DB transactions, locks, temporary state changes.

**Q5. What is `__new__` vs `__init__`?**

**A.** `__new__` creates the instance (allocates memory, returns the new object). `__init__` initializes it (sets attributes). `__new__` is called first. Most classes only need `__init__`. Override `__new__` for: Singleton pattern, immutable types (subclassing `int`, `str`, `tuple`), controlling instance creation (caching, pooling). `__new__(cls, ...)` must return an instance of `cls`.

**Q. Tricky interview question**

```python
class Weird:
    def __init__(self, val):
        self.val = val

    def __bool__(self):
        return False        # always False!

    def __len__(self):
        return 42

w = Weird(10)
print(bool(w))          # A
print(len(w))           # B

class NoLen:
    def __init__(self):
        pass

    def __len__(self):
        return 0

n = NoLen()
print(bool(n))          # C
```

**A.**

- A: `False` — `__bool__` defined, returns `False`
- B: `42` — `__len__` returns 42
- C: `False` — no `__bool__`, Python falls back to `__len__`. `len() == 0` → `False`

Priority: `__bool__` takes precedence over `__len__` for truthiness. If neither defined, objects are always `True`.

## [103. __str__ vs __repr__](../../python-notes/03-oop/103-str-vs-repr.md)

**Q1. What is the difference between `__str__` and `__repr__`?**

**A.** `__str__` is readable output for users (`print`, `str`). `__repr__` is unambiguous output for developers (`repr`, REPL, logs, containers). If only one is defined, define `__repr__`, because `str()` falls back to it.

**Q2. What should a good `__repr__` look like?**

**A.** Ideally valid Python that recreates the object: `Point(1, 2)`. If that is impossible, use `<Point x=1 y=2>`. Use `{self.x!r}` so strings get quotes, and `type(self).__name__` so subclasses show correctly.

**Q3. Which is used inside a list or dict?**

**A.** `repr`. `print([obj])` shows `repr(obj)` for each element even if `__str__` exists.

**Q4. What does `@dataclass` give you?**

**A.** An auto-generated `__repr__` such as `Payment(id='pay_1', ...)`. It does not generate `__str__`, so `str()` falls back to the repr. Use `field(repr=False)` to hide fields.

**Q5. What is `__format__`?**

**A.** It controls `format(obj, spec)` and `f"{obj:spec}"`. By default it calls `str(obj)` when the spec is empty and raises `TypeError` for non-empty specs, so implement it if you want custom specs (like `datetime` does for `%Y-%m-%d`).

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __repr__(self) -> str:
        return "repr-A"

class B(A):
    def __str__(self) -> str:
        return "str-B"

b = B()
print(b)
print([b])
print(f"{b!r} {b!s}")
print("%s %r" % (b, b))
```

**A.** `str-B`, then `[repr-A]`, then `repr-A str-B`, then `str-B repr-A`. `print(b)` uses `__str__` (defined in B). Lists always use `repr` of their items, and B inherits `__repr__` from A. `!r` forces repr and `!s` forces str; `%s` and `%r` do the same in old-style formatting.

## [104. __len__ __getitem__ __setitem__](../../python-notes/03-oop/104-len-getitem-setitem.md)

**Q1. What does `obj[1:3]` pass to `__getitem__`?**

**A.** A `slice(1, 3, None)` object. Use `key.indices(len(self))` to get normalized start/stop/step values, or delegate to an underlying list.

**Q2. Can `__getitem__` take non-integer keys?**

**A.** Yes: strings (dict-like), tuples (`m[1, 2]` passes the tuple `(1, 2)`), slices, Ellipsis. NumPy and pandas use all of these.

**Q3. How is iteration possible without `__iter__`?**

**A.** The legacy sequence protocol: Python calls `__getitem__(0)`, `__getitem__(1)`, ... until `IndexError`. Prefer defining `__iter__` explicitly.

**Q4. What is `__missing__`?**

**A.** A dict subclass hook called by `dict.__getitem__` when a key is absent. `collections.defaultdict` uses it. Normal classes do not call it; it is only for dict subclasses.

**Q5. Easiest way to build a full custom sequence or mapping?**

**A.** Inherit from `collections.abc.MutableSequence` / `MutableMapping` and implement the few abstract methods (`__getitem__`, `__setitem__`, `__delitem__`, `__len__`, plus `insert` or `__iter__`). You then get `append`, `pop`, `get`, `items`, `update` etc. for free.

**Q. Tricky interview question**

```python
# What will this output?
class Weird:
    def __getitem__(self, i: int) -> int:
        if i >= 3:
            raise IndexError
        return i * 10

w = Weird()
print(list(w))
print(20 in w)
print(sum(w))
print(len(w))
```

**A.** `[0, 10, 20]`, `True`, `30`, then `TypeError: object of type 'Weird' has no len()`. With only `__getitem__`, Python falls back to the old sequence protocol: it calls `w[0]`, `w[1]`, ... until `IndexError`. So `list`, `in` and `sum` work, but `len()` needs its own `__len__`.

## [105. __eq__ __lt__ __gt__](../../python-notes/03-oop/105-eq-lt-gt.md)

**Q1. What is the minimum you must define to sort objects?**

**A.** Only `__lt__`. `sorted()`, `min()`, `max()` and `list.sort()` use `<`. Or skip all of it and pass `key=lambda o: o.field`.

**Q2. How do you get all six comparisons with little code?**

**A.** `@functools.total_ordering` with `__eq__` and one ordering method, or `@dataclass(order=True)`, which compares fields as a tuple in the order they are declared.

**Q3. What is the relationship between `__eq__` and `__hash__`?**

**A.** Equal objects must have equal hashes. If you define `__eq__` only, Python sets `__hash__` to `None` (unhashable). Mutable objects should usually stay unhashable; immutable value objects should define both.

**Q4. Why does `sorted()` need `__lt__` and not `__gt__`?**

**A.** The sort algorithm (Timsort) is written using only `<`. If `a < b` is missing, Python also tries the reflected `b > a`, so `__gt__` alone can work, but always define `__lt__` to be safe.

**Q5. `key=` vs defining comparison methods?**

**A.** `key=` is local and flexible (sort the same class several ways). Comparison methods define the one natural order of the type. Use `key=` first; define methods when there is a single obvious ordering.

**Q. Tricky interview question**

```python
# What will this output?
class X:
    def __eq__(self, other: object) -> bool:
        print("X.__eq__")
        return True

class Y(X):
    def __eq__(self, other: object) -> bool:
        print("Y.__eq__")
        return False

print(X() == Y())
print(Y() == X())
print(X() == 1)
print(X() != 1)
```

**A.** First: `Y.__eq__` then `False`. If the right operand is a subclass of the left operand's type and overrides the reflected method, Python tries the right operand FIRST. Second: `Y.__eq__`, `False`. Third: `X.__eq__`, `True`. Fourth: `X.__eq__` then `False`, because `__ne__` by default inverts the result of `__eq__`.

## [106. __enter__ __exit__ (Context Managers)](../../python-notes/03-oop/106-enter-exit-context-managers.md)

**Q1. What are the arguments of `__exit__`?**

**A.** `(exc_type, exc_value, traceback)`. All are `None` if the block finished normally. Return `True` to suppress the exception, anything falsy to let it propagate.

**Q2. What does the `with` statement expand to?**

**A.** Roughly: `mgr = expr; x = mgr.__enter__(); try: body; except: if not mgr.__exit__(*exc_info): raise; else: mgr.__exit__(None, None, None)`. Exit always runs.

**Q3. Class-based vs `@contextmanager`?**

**A.** `@contextmanager` is shorter for simple cases (one setup, one cleanup, `try/finally` around `yield`). A class is better when the manager is reusable, holds state, or needs separate methods. Class-based managers can also be re-entered if designed for it.

**Q4. What is an async context manager?**

**A.** One that defines `__aenter__` and `__aexit__` and is used with `async with`, for awaitable setup/cleanup like opening an aiohttp session or an asyncpg connection. `@asynccontextmanager` is the generator shortcut.

**Q5. What are `suppress` and `ExitStack`?**

**A.** `contextlib.suppress(Exc)` ignores the listed exceptions inside the block. `ExitStack` manages a dynamic number of context managers and closes them in reverse (LIFO) order, useful when the number of resources is only known at runtime.

**Q. Tricky interview question**

```python
# What will this output?
class CM:
    def __enter__(self) -> "CM":
        print("enter")
        return self
    def __exit__(self, *args) -> bool:
        print("exit")
        return True

def f() -> str:
    with CM():
        return "from with"
    return "after with"

print(f())

with CM():
    raise ValueError("lost")
print("done")
```

**A.** `enter`, `exit`, `from with` for the first call: `return` inside the block still triggers `__exit__` before the function returns. Because `__exit__` returns `True`, it does not change the return value. Then `enter`, `exit`, `done`: the `ValueError` is swallowed because `__exit__` returned `True`, so no traceback appears.

## [107. __call__ Method](../../python-notes/03-oop/107-call-method.md)

**Q1. What does `__call__` do?**

**A.** It makes instances callable. `obj(x)` becomes `type(obj).__call__(obj, x)`. The object can keep state in attributes and still be used wherever a function is expected (`map`, callbacks, decorators, FastAPI dependencies).

**Q2. Closure vs class with `__call__` - when do you pick which?**

**A.** A closure is shorter for tiny, single-purpose state. A `__call__` class is better when you need several methods, inspectable attributes, inheritance, `__repr__`, or easy unit tests. Both keep state between calls.

**Q3. How does `callable()` work?**

**A.** It returns True if the object's type defines `__call__` (functions, lambdas, classes, bound methods, and instances of classes with `__call__`). It does not check that the call will succeed.

**Q4. Is `Foo()` a call to `Foo.__call__`?**

**A.** Not to the `__call__` you write inside Foo. It calls `type(Foo).__call__(Foo)`, i.e. the metaclass `type.__call__`, which runs `Foo.__new__` and then `Foo.__init__`. To call an instance you write `Foo()()`.

**Q5. Can a decorator be a class?**

**A.** Yes. A class decorator-wrapper stores the function in `__init__` and runs it in `__call__`. Use `functools.update_wrapper(self, func)` to copy `__name__` and `__doc__`. Note that methods decorated this way need `__get__` to bind `self`, a known gotcha.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __call__(self) -> str:
        return "class"

a = A()
a.__call__ = lambda: "instance"
print(a())
print(a.__call__())
print(callable(A), callable(a))
```

**A.** `class`, then `instance`, then `True True`. Implicit calls like `a()` look up `__call__` on `type(a)` and skip the instance dictionary, so the class method runs. Only the explicit `a.__call__()` finds the instance attribute first. Every class is callable too (`callable(A)` is True) because its metaclass `type` has `__call__`, and that is what creates instances.

## [108. __slots__](../../python-notes/03-oop/108-slots.md)

**Q1. What does `__slots__` do and why use it?**

**A.** It declares a fixed set of attributes, and CPython stores them in the object itself instead of in `__dict__`. Benefits: lower memory per instance (often 30-50% for small objects), faster attribute access, and protection against attribute typos.

**Q2. What are the drawbacks?**

**A.** No dynamic attributes, no `__weakref__` unless added, no default values as class attributes with the same name, tricky multiple inheritance, and slightly harder pickling/copying in old protocols. Also it only pays off when you have many instances.

**Q3. Does `__slots__` work with inheritance?**

**A.** Yes, but each subclass must declare its own `__slots__` (new names only) to stay dict-free. A subclass without it gets `__dict__`. Do not repeat parent slot names - it wastes memory.

**Q4. How do `@dataclass(slots=True)` and `__slots__` relate?**

**A.** Since Python 3.10 the dataclass decorator can generate `__slots__` from the fields and return a new class. Note that because it creates a new class, `super()` without arguments in methods and class-level defaults can behave differently from hand-written slots.

**Q5. Can you still have a `__dict__` with slots?**

**A.** Yes, put `"__dict__"` in the slots tuple. You then allow dynamic attributes while the listed ones stay fast. It is rarely worth it.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    __slots__ = ("x",)

class B(A):
    pass

b = B()
b.x = 1
b.y = 2
print(b.y, hasattr(b, "__dict__"))
a = A()
try:
    a.y = 2
except AttributeError:
    print("A blocked")
```

**A.** `2 True` then `A blocked`. `B` did not declare `__slots__`, so Python gives B instances a normal `__dict__` and `b.y = 2` works; `x` is still stored in A's slot. `A` itself is strict, so `a.y = 2` raises `AttributeError`. Slots are not enforced for subclasses that skip the declaration.

## [109. Dataclasses](../../python-notes/03-oop/109-dataclasses.md)

**Q1. What does `@dataclass` generate?**

**A.** `__init__`, `__repr__` and `__eq__` by default. With options: `__lt__` etc. (`order=True`), `__hash__` (`frozen=True` or `unsafe_hash=True`), `__slots__` (`slots=True`), keyword-only init (`kw_only=True`), and `__match_args__` for pattern matching.

**Q2. Why do mutable defaults need `default_factory`?**

**A.** A default like `[]` would be one shared list for all instances, the classic Python bug. Dataclasses detect list, dict and set defaults and raise ValueError. `default_factory=list` calls `list()` for each new object.

**Q3. What is `__post_init__` and `InitVar`?**

**A.** `__post_init__` runs after the generated `__init__`: use it for validation or computed fields. `InitVar[T]` is a pseudo-field passed to `__init__` and `__post_init__` but not stored as an attribute.

**Q4. Dataclass vs NamedTuple vs Pydantic?**

**A.** Dataclass: mutable by default, no runtime validation, flexible. NamedTuple: immutable, tuple-like, unpackable. Pydantic: validates and coerces types, parses JSON, but heavier. Use dataclass for trusted internal data, Pydantic at the boundary.

**Q5. How does `frozen=True` affect equality and hashing?**

**A.** With `eq=True, frozen=True` Python generates `__hash__` from the fields, so instances are hashable and safe as dict keys. With `eq=True` and not frozen, `__hash__` is set to None (unhashable). Frozen is shallow: a list inside can still be modified.

**Q. Tricky interview question**

```python
# What will this output?
from dataclasses import dataclass

@dataclass
class P:
    x: int
    y = 5            # no annotation!

a = P(1)
b = P(1)
P.y = 10
print(a == b, a.y, P.__dataclass_fields__.keys())
try:
    P(1, 2)
except TypeError as e:
    print("TypeError")
```

**A.** `True 10 dict_keys(['x'])` then `TypeError`. A dataclass field exists only when the class attribute has an annotation. `y = 5` is a plain class variable, so it is not a field: not in `__init__`, `__repr__` or `__eq__`. Changing `P.y` changes it for every instance (`a.y` is 10). That is why `P(1, 2)` raises TypeError (only one init argument). Use `ClassVar` annotation to make the intent explicit.

## [110. Pydantic Models](../../python-notes/03-oop/110-pydantic-models.md)

**Q1. What is the difference between Pydantic v1 and v2?**

**A.** v2 has a Rust core (`pydantic-core`) that is roughly 5-50x faster, renamed API (`model_dump`, `model_validate`, `field_validator`, `ConfigDict`), stricter and more consistent validation, and `Annotated`-style constraints. v1 names still work with deprecation warnings in v2 but are being removed.

**Q2. Pydantic vs dataclass vs TypedDict?**

**A.** Dataclass has no validation. TypedDict is only for static checkers (plain dict at runtime). Pydantic validates, converts types, parses JSON and generates schemas, at some performance and import cost. Use Pydantic at system boundaries.

**Q3. What are lax mode and strict mode?**

**A.** Lax (default) converts compatible types: `"5"` to `5`. Strict mode (`strict=True` on the model/field or `StrictInt`) refuses conversion, so `"5"` fails for an int. Use strict for money or identifiers where silent conversion is dangerous.

**Q4. How do you write custom validation?**

**A.** `@field_validator("name")` for one field (a classmethod; use `mode="before"` to run before parsing), `@model_validator(mode="after")` for cross-field rules. Raise `ValueError` (or `AssertionError`) and Pydantic wraps it into a `ValidationError`.

**Q5. How do Pydantic models relate to FastAPI?**

**A.** FastAPI uses them for request body parsing, query/header validation, response filtering (`response_model`), and OpenAPI docs. Invalid input never reaches your function: FastAPI returns 422 automatically.

**Q. Tricky interview question**

```python
# What will this output?
from pydantic import BaseModel

class M(BaseModel):
    a: int
    b: list[int] = []

m1, m2 = M(a="1"), M(a=2)
m1.b.append(9)
print(m1.a, m2.b)
print(M(a=True).a, M(a="  7 ").a)
try:
    M(a=1.5)
except Exception as e:
    print(type(e).__name__)
```

**A.** `1 []` then `1 7` then `ValidationError`. Unlike a plain class, Pydantic copies mutable defaults for each instance, so `m1.b.append(9)` does not leak into `m2` (m2.b is `[]`) - this is safe in Pydantic although it is a bug in normal classes and in dataclasses (which refuse it). In lax mode `"1"` becomes `1`, `True` becomes `1` (bool is an int subclass), and a string with whitespace like `"  7 "` is parsed as `7`. A float with a fractional part such as `1.5` is rejected for an `int` field, because converting would lose data.

## [111. NamedTuple vs Dataclass](../../python-notes/03-oop/111-namedtuple-vs-dataclass.md)

**Q1. Main differences between NamedTuple and dataclass?**

**A.** NamedTuple is an immutable tuple subclass: supports unpacking, indexing, iteration, hashing and equals plain tuples. Dataclass is a normal class: mutable by default, attribute access only, richer options (`field()`, `__post_init__`, `slots`, `kw_only`, inheritance with new fields).

**Q2. Which uses less memory or is faster?**

**A.** A NamedTuple has no `__dict__` and is stored like a tuple, so it is small and fast to create. A plain dataclass has a `__dict__`; `@dataclass(slots=True)` closes most of the gap. Measure before optimizing.

**Q3. When do you choose a frozen dataclass over NamedTuple?**

**A.** When you do not want it to behave like a tuple (no accidental unpacking or equality with tuples), when you need `__post_init__` validation, defaults with `default_factory`, or inheritance that adds fields.

**Q4. What is `collections.namedtuple` and how is it different from `typing.NamedTuple`?**

**A.** `namedtuple("P", ["x", "y"])` is the old function form without type hints. `typing.NamedTuple` is the class form with annotations, defaults and methods. Both create the same kind of tuple subclass.

**Q5. Can NamedTuple be used for database rows?**

**A.** Yes. Many drivers return rows as named tuples (`cursor` with `namedtuple_row`, SQLAlchemy `Row`). They are cheap, support `row.id` and unpacking, and are read-only, which is what you want for query results.

**Q. Tricky interview question**

```python
# What will this output?
from typing import NamedTuple

class P(NamedTuple):
    x: int
    tags: list

p = P(1, ["a"])
p.tags.append("b")
print(p)
try:
    hash(p)
except TypeError as e:
    print("unhashable")
x, t = p
print(len(p), p == (1, ["a", "b"]))
```

**A.** `P(x=1, tags=['a', 'b'])`, then `unhashable`, then `2 True`. A NamedTuple is immutable only shallowly: the tuple slots cannot be rebound, but the list inside is a mutable object and can change. Because a tuple's hash is built from its items' hashes and a list is unhashable, `hash(p)` raises TypeError. The tuple has two items, so `len(p)` is 2, and it equals the plain tuple `(1, ['a', 'b'])`.

## [112. Metaclasses Basics](../../python-notes/03-oop/112-metaclasses-basics.md)

**Q1. What is a metaclass?**

**A.** The class of a class. `type` is the default metaclass. A class statement calls `metaclass(name, bases, namespace)` to build the class object, so a custom metaclass can validate, register or modify classes at definition time.

**Q2. What is the difference between `__new__` and `__init__` in a metaclass?**

**A.** `Meta.__new__` creates the class object (can change name, bases, namespace before creation). `Meta.__init__` receives the already created class and can only configure it. Use `__new__` when you must alter the namespace, `__init__` otherwise.

**Q3. When should you avoid metaclasses?**

**A.** Almost always. Prefer class decorators, `__init_subclass__`, `__set_name__` or plain inheritance. Metaclasses are harder to read, cause conflicts with other metaclasses and surprise teammates. "If you wonder whether you need one, you do not."

**Q4. How does `type(name, bases, dict)` work?**

**A.** It is the three-argument form of `type` that builds a class dynamically. `class A(B): x = 1` is equivalent to `A = type("A", (B,), {"x": 1})`. Useful for generating classes from a schema at runtime.

**Q5. Which standard-library or popular tools use metaclasses?**

**A.** `abc.ABCMeta` (abstract classes), `enum.EnumMeta`, `typing.Protocol` internals, Django models, SQLAlchemy declarative base, and Pydantic v1 models. In v2 Pydantic still uses a metaclass (`ModelMetaclass`) to collect fields.

**Q. Tricky interview question**

```python
# What will this output?
class Meta(type):
    def __new__(mcs, name, bases, ns):
        print("Meta.__new__", name)
        return super().__new__(mcs, name, bases, ns)
    def __call__(cls, *a, **k):
        print("Meta.__call__", cls.__name__)
        return super().__call__(*a, **k)

class A(metaclass=Meta):
    def __new__(cls):
        print("A.__new__")
        return super().__new__(cls)
    def __init__(self):
        print("A.__init__")

print("--- defined")
A()
class B(A):
    pass
print(type(B).__name__)
```

**A.** `Meta.__new__ A`, `--- defined`, `Meta.__call__ A`, `A.__new__`, `A.__init__`, then (defining B) `Meta.__new__ B`, then `Meta`. The metaclass `__new__` runs when the class statement executes, not when an instance is made. Creating an instance first goes through `Meta.__call__`, which calls `A.__new__` then `A.__init__`. A subclass inherits the metaclass, so defining `B` runs `Meta.__new__` again and `type(B)` is `Meta`.

## [113. Class Decorators](../../python-notes/03-oop/113-class-decorators.md)

**Q1. What is a class decorator and how is it different from a function decorator?**

**A.** It takes a class and returns a class (or anything) after the class is created. A function decorator wraps a function. The syntax is identical, `@deco` means `name = deco(name)`.

**Q2. Class decorator vs metaclass vs `__init_subclass__`?**

**A.** A class decorator is explicit and applied class by class, not inherited. `__init_subclass__` runs automatically for every subclass of a base. A metaclass can change the class before it exists and customize instance creation, but is the most complex. Choose the simplest that works.

**Q3. Is a class decorator inherited by subclasses?**

**A.** No. The decorator ran only on the decorated class; a subclass is a new class and is not decorated. Wrapped methods are inherited, but registration or checks do not repeat. Use `__init_subclass__` if you need it for every subclass.

**Q4. How do you write a decorator that takes arguments?**

**A.** Write a factory: `def deco(arg): def real(cls): ...; return cls; return real`. `@deco(5)` calls `deco(5)` first, then applies the result to the class.

**Q5. Name class decorators in the standard library.**

**A.** `@dataclasses.dataclass`, `@functools.total_ordering`, `@typing.final`, `@enum.unique`, and `@typing.runtime_checkable`. These show that class decorators are a normal, idiomatic tool.

**Q. Tricky interview question**

```python
# What will this output?
def add_x(cls):
    cls.x = 1
    return cls

def add_y(cls):
    cls.y = cls.x + 1
    return cls

@add_y
@add_x
class A:
    pass

print(A.x, A.y)

@add_x
@add_y
class B:
    pass
```

**A.** `1 2` for the first print, and then defining `B` raises `AttributeError: type object 'B' has no attribute 'x'`. Decorators apply from bottom to top (closest to the class first). For `A`, `add_x` runs first and sets `x`, then `add_y` reads it. For `B`, `add_y` runs first, but `x` does not exist yet, so it fails at class-definition time.

## [114. Abstract Base Classes](../../python-notes/03-oop/114-abstract-base-classes.md)

**Q1. What is the difference between an ABC and a normal base class that raises `NotImplementedError`?**

**A.** The ABC fails at instantiation (early, in tests), the plain class fails only when the missing method is called (late, maybe in production). ABCs also give you `__abstractmethods__`, `register()` and clearer intent.

**Q2. Can an ABC have concrete methods and `__init__`?**

**A.** Yes. ABCs often mix abstract methods (the contract) with concrete ones (shared behavior, the template method pattern). Only classes with unimplemented abstract methods cannot be instantiated.

**Q3. ABC vs `Protocol`?**

**A.** ABC is nominal typing: a class must inherit (or be registered) to count. `Protocol` is structural typing: any class with the right methods qualifies, with no inheritance, checked mostly by type checkers. Use ABC when you want shared code and runtime enforcement, Protocol for flexible duck-typed interfaces.

**Q4. What is `register()`, i.e. a virtual subclass?**

**A.** `Base.register(Other)` tells `isinstance`/`issubclass` that `Other` counts as a subclass of `Base` without inheritance. It is useful for third-party classes. Python does not verify methods and the registered class does not get the ABC's concrete methods.

**Q5. What are `collections.abc` classes good for?**

**A.** They are ready-made ABCs (`Iterable`, `Sequence`, `Mapping`, `MutableMapping`, `Callable`...). Inherit from one, implement a few required dunders, and you get many mixin methods free. Also use them for `isinstance(x, Mapping)` checks instead of `dict`.

**Q. Tricky interview question**

```python
# What will this output?
from abc import ABC, abstractmethod

class A(ABC):
    @abstractmethod
    def f(self): ...

class B(A):
    pass

class C(B):
    def f(self):
        return "C"

try:
    B()
except TypeError:
    print("B abstract")
print(C().f())

class D:
    def f(self):
        return "D"

A.register(D)
print(isinstance(D(), A), issubclass(D, A), D.__mro__[-1].__name__)
```

**A.** `B abstract`, then `C`, then `True True object`. `B` inherits `f` without overriding, so it is still abstract. `C` overrides `f`, so the abstract set becomes empty and it can be created. `A.register(D)` makes `D` a "virtual subclass": `isinstance` and `issubclass` return True, but `D` does not actually inherit from `A` (its MRO is just `D, object`) and nothing forces `D` to implement `f`.

## [115. Protocol (Structural Subtyping)](../../python-notes/03-oop/115-protocol-structural-subtyping.md)

**Q1. What is a Protocol and how does it differ from an ABC?**

**A.** A Protocol is structural: any class with matching members is accepted by the type checker, no inheritance needed. An ABC is nominal: a class must inherit (or be registered) and Python enforces abstract methods at instantiation. Protocols give flexibility, ABCs give runtime enforcement and shared code.

**Q2. Does Python enforce Protocols at runtime?**

**A.** No. They are for static type checkers. `@runtime_checkable` makes `isinstance`/`issubclass` work, but it only checks that attributes or methods exist, not their signatures or types, and it is slower than normal `isinstance`.

**Q3. When should I prefer Protocol?**

**A.** When you want to depend on a small behavior (`.read()`, `.send()`), when the implementing classes come from other libraries, or when you want test doubles without inheritance. It follows the "program to an interface, not an implementation" idea with low coupling.

**Q4. Can a Protocol have attributes and default implementations?**

**A.** Yes. You can declare attributes (`id: int`) and methods with bodies. Explicit subclasses inherit the default bodies; structurally matching classes do not receive them. Use `ClassVar` and `@property` in Protocols to be precise about read-only vs writable members.

**Q5. What are examples in the standard library?**

**A.** `typing.Iterable`, `Sized`, `Hashable`, `SupportsInt`, `SupportsFloat`, `SupportsAbs`, `typing.SupportsIndex`, and `os.PathLike` are Protocol-like interfaces: `collections.abc.Iterable` matches any class with `__iter__`, with no inheritance.

**Q. Tricky interview question**

```python
# What will this output?
from typing import Protocol, runtime_checkable

@runtime_checkable
class HasName(Protocol):
    name: str

class A:
    name = "a"

class B:
    def __init__(self):
        self.name = "b"

class C:
    pass

print(isinstance(A(), HasName), isinstance(B(), HasName), isinstance(C(), HasName))
def f(x: HasName) -> str:
    return x.name
print(f(C()) if False else "skipped")
```

**A.** `True True False` then `skipped`. A runtime-checkable Protocol with a data attribute checks with `hasattr`-style logic: `A` has `name` as a class attribute, `B` has it as an instance attribute, `C` has none. Python checks only that the name exists, never its type (`name` could be an int and still pass). The type checker (mypy) would reject `f(C())`, but Python itself would only fail at the `x.name` line, raising `AttributeError`. Also note: Protocols with non-method members cannot be used with `issubclass`.
