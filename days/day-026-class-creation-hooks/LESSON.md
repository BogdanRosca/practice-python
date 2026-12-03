# Day 026: Class Creation Hooks (~5 min)

Days 001–002 covered what happens when you **use** a class: attribute lookup, `__eq__`/`__hash__`, properties and descriptors. Today is about what happens when Python **builds** a class, and the three small hooks that let you run code at that moment. Frameworks use them all the time: Django models, pytest plugins, SQLAlchemy columns, `dataclasses`, `enum`.

When Python runs a `class` statement it:
1. executes the class body into a namespace dict,
2. calls `type(name, bases, namespace)` to make the class object,
3. calls `__set_name__(owner, name)` on every attribute in the body that defines it,
4. calls `__init_subclass__` on the **parent** class,
5. applies any class decorators, bottom-up.

## 1. `__init_subclass__`: react when someone subclasses you
```python
class Plugin:
    registry: dict[str, type["Plugin"]] = {}

    def __init_subclass__(cls, /, name: str | None = None, **kwargs):
        super().__init_subclass__(**kwargs)      # always pass the rest up
        key = name or cls.__name__.lower()
        if key in Plugin.registry:
            raise TypeError(f"duplicate plugin {key!r}")
        Plugin.registry[key] = cls

class Csv(Plugin): ...
class Json(Plugin, name="js"): ...           # class keyword args go to the hook

print(Plugin.registry)   # {'csv': <class '__main__.Csv'>, 'js': <class '__main__.Json'>}
```
- It is implicitly a `classmethod`. `cls` is the **new subclass**, not `Plugin`.
- It does **not** run for `Plugin` itself, only for subclasses (and their subclasses).
- Write to `Plugin.registry`, not `cls.registry`. Both work here because they are the same dict, but being explicit avoids confusion once a subclass shadows the attribute.

## 2. `__set_name__`: a descriptor learns its own name
Day 002's descriptors needed the attribute name to store data. Python hands it over for free:
```python
class Positive:
    def __set_name__(self, owner, name):
        self.private = f"_{name}"
        self.public = name

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.private)

    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.public} must be > 0, got {value}")
        setattr(obj, self.private, value)

class Order:
    qty = Positive()      # __set_name__(Order, "qty") runs right after the class is created
    def __init__(self, qty): self.qty = qty

Order(0)   # ValueError: qty must be > 0, got 0
```
`__set_name__` only fires for attributes present in the class body when the class is created. `Order.price = Positive()` assigned later will **not** get it.

## 3. Class decorators: take a class, return a class
```python
def frozen_after_init(cls):
    original_init = cls.__init__

    def __init__(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        object.__setattr__(self, "_frozen", True)

    def __setattr__(self, name, value):
        if getattr(self, "_frozen", False):
            raise AttributeError(f"{cls.__name__} is frozen")
        object.__setattr__(self, name, value)

    cls.__init__ = __init__
    cls.__setattr__ = __setattr__
    return cls             # forgetting this replaces the class with None
```
Use a decorator when the behaviour is opt-in per class. Use `__init_subclass__` when every subclass of a base should get it automatically.

## And metaclasses?
`class Meta(type)` can do all of the above and more (for example, customise `__prepare__` or `isinstance`). Since Python 3.6 the hooks above cover ~95% of real cases, are easier to read, and don't cause the "metaclass conflict" error you get when combining two libraries that each bring one. Reach for a metaclass last.

## Common pitfalls
- Forgetting `super().__init_subclass__(**kwargs)`. That breaks cooperative multiple inheritance and silently swallows keywords meant for another base.
- Expecting `__init_subclass__` to run for the base class itself. It doesn't.
- Mutable class-level registries: every subclass shares the **same** dict unless you create a new one per subclass (`cls.registry = {}` inside the hook).
- A class decorator that forgets `return cls`.
- Validation in `__init_subclass__` happens at **import time**. A bad subclass fails when its module is imported, which is usually what you want (fail fast).
