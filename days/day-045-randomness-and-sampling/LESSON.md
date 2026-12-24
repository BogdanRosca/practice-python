# Day 045: Randomness & sampling (~5 min)

Random code has two classic problems: you can't reproduce what it did, and it can be subtly unfair without anything crashing. Both have simple fixes. This matters for shuffled test orders, generated test data, load-test traffic, retries with jitter and sampling logs.

## 1. Pass the generator in

`random.shuffle(...)` and friends all share one hidden, global generator. Any library can use it or reseed it, so your results depend on code you don't control. Create your own instead:

```python
import random

def roll(n: int, rng: random.Random) -> list[int]:
    return [rng.randint(1, 6) for _ in range(n)]     # both ends included

assert roll(5, random.Random(42)) == roll(5, random.Random(42))   # same seed, same rolls
```

In production, call it with `random.Random()`, which seeds itself unpredictably. To be able to replay a failure, choose a seed, log it, and build the generator from it.

## 2. The toolbox

```python
rng = random.Random(7)
deck = list(range(10))

rng.choice(deck)                            # one item
rng.sample(deck, k=3)                       # 3 different positions, returns a new list
rng.choices(deck, k=3)                      # 3 items, repeats allowed
rng.choices(["ok", "error"], weights=[95, 5], k=10)    # weighted
rng.shuffle(deck)                           # in place, returns None
rng.random()                                # float: 0.0 <= x < 1.0
rng.randrange(10)                           # int: 0..9, like range()
```

To shuffle without touching the original: `rng.sample(items, k=len(items))`.

## 3. Weighted choice, by hand

Lay the weights end to end on a line, throw a dart, and see which segment it hits. Running totals give the segment ends, and `bisect` finds the segment by binary search:

```python
from bisect import bisect
from itertools import accumulate

names, weights = ["ok", "slow", "error"], [90, 8, 2]
ends = list(accumulate(weights))            # [90, 98, 100]
dart = rng.random() * ends[-1]              # 0 <= dart < 100
print(names[bisect(ends, dart)])            # a dart at 93.1 gives "slow"
```

This is what `choices` does internally.

## 4. Sampling a stream

`sample` needs a sequence with a known length. For a generator or a huge file, use **reservoir sampling**, which makes one pass and stores only `k` items:

1. Keep the first `k` items.
2. For each later item at index `i` (counting from 0), draw a slot from `0..i`. If the slot is below `k`, overwrite that slot with the item. Otherwise drop the item.

Item `i` gets in with probability `k / (i + 1)`, and later arrivals push out earlier ones at just the right rate: at the end, every item had the same chance.

## Pitfalls
- **`items = rng.shuffle(items)`** sets `items` to `None`.
- **Seeding inside the function.** `rng = random.Random(42)` in the body gives the same "random" result on every call. Seed once, outside.
- **`randint(0, len(items))`** can return `len(items)`, one past the end. Use `randrange(len(items))`.
- **Shuffling with `sorted(items, key=lambda _: rng.choice([0, 1]))`.** It looks shuffled but is biased, because ties keep their original order.
- **Seeding from a set.** String hashes change between runs, so set order does too. Use `sorted(names)` before sampling if you need reproducibility.
- **Tokens and passwords.** `random` is predictable by design. Use `secrets.token_urlsafe()` or `secrets.choice()`.
