# Day 003: Inheritance, `super()`, MRO & Composition (~5 min)

Yesterday's review: `Bounded` and immutable `Money` were solid. Today: how classes *combine* - and when they shouldn't.

## 1. `super()` follows the MRO, not "the parent"
Every class has a **Method Resolution Order** (`Cls.__mro__`), computed with C3 linearization: children before parents, left-to-right base order kept, each class once. `super()` means "the **next** class in the MRO of `type(self)`", which may be a sibling you've never heard of.

```python
class Base:
    def hello(self):
        return ["Base"]

class A(Base):
    def hello(self):
        return ["A"] + super().hello()

class B(Base):
    def hello(self):
        return ["B"] + super().hello()

class C(A, B):
    pass

print([k.__name__ for k in C.__mro__])  # ['C', 'A', 'B', 'Base', 'object']
print(C().hello())                      # ['A', 'B', 'Base']  <- A's super() reached B!
```
If `A.hello` had called `Base.hello(self)` directly, `B` would be silently skipped. **Rule: never call a parent by name; always `super()`.**

## 2. Cooperative `__init__` with keyword arguments
Because you don't know who's next in the MRO, each `__init__` takes its own keyword args and forwards the rest:

```python
class Named:
    def __init__(self, *, name, **kwargs):
        super().__init__(**kwargs)      # pass the rest along the chain
        self.name = name

class Aged:
    def __init__(self, *, age, **kwargs):
        super().__init__(**kwargs)
        self.age = age

class Person(Named, Aged):
    pass

p = Person(name="Ana", age=30)          # Named takes name, Aged takes age, object gets {}
```
`object.__init__` accepts no arguments, so a leftover kwarg fails loudly - good, it catches typos.

## 3. Mixins: small, stackable behaviour
A mixin adds one capability, has no state of its own (or minimal), and relies on `super()` to wrap the next class:

```python
class ReprMixin:
    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in vars(self).items())
        return f"{type(self).__name__}({fields})"

class Person(ReprMixin, Named, Aged):
    pass

print(Person(name="Ana", age=30))       # Person(age=30, name='Ana')  <- why age first? Aged's
                                        # body ran first: each __init__ calls super() before assigning
```
Mixins go **left** of the real base class, so their methods run first and `super()` reaches the base.

## 4. Composition: "has-a" beats "is-a" for varying behaviour
Inheritance multiplies: 3 channels x 4 formatting options = 12 subclasses. Composition adds: 3 + 4 objects, combined at runtime.

```python
class Report:
    def __init__(self, exporter):           # any object with .export(data) -> str
        self.exporter = exporter

    def render(self, data):
        return self.exporter.export(data)

class CsvExporter:
    def export(self, data):
        return ",".join(map(str, data))

print(Report(CsvExporter()).render([1, 2, 3]))   # 1,2,3
```
Use inheritance for a true "is-a" with shared invariants; use composition when behaviour varies independently or must change at runtime.

## Pitfalls
- Calling `Parent.method(self)` instead of `super().method()` breaks multiple inheritance (skips or double-calls classes).
- Positional args in cooperative `__init__`s: the chain can't know which argument belongs to whom. Use keyword-only (`*,`).
- Base order matters: `class C(A, B)` and `class C(B, A)` have different MROs - and some orders are impossible (`TypeError: Cannot create a consistent method resolution order`).
- `isinstance` checks against concrete subclasses are a smell; prefer overriding a method or composing behaviour.
