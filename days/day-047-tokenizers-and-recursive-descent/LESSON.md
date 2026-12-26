# Day 047: Tokenizers & recursive descent (~5 min)

`pytest -m "smoke and not (slow or flaky)"` takes a tiny language and turns it into a decision. Filter boxes, search queries and rule engines do the same. Once an expression has nesting and precedence, `split()` and a single regex stop working, but a small parser needs only about 40 lines and no library.

The work splits into steps: **text → tokens → tree (or result)**. The examples use arithmetic; you'll build the pytest version.

## 1. The tokenizer: characters to labelled pieces

```python
import re
from typing import NamedTuple

class Token(NamedTuple):
    kind: str
    text: str
    pos: int

PATTERN = re.compile(r"(?P<NUM>\d+)|(?P<OP>[+*()])|(?P<SPACE>\s+)")

def tokenize(text: str) -> list[Token]:
    tokens, pos = [], 0
    while pos < len(text):
        m = PATTERN.match(text, pos)          # must match exactly at pos
        if m is None:
            raise ValueError(f"unexpected {text[pos]!r} at position {pos}")
        if m.lastgroup != "SPACE":
            tokens.append(Token(m.lastgroup, m.group(), pos))
        pos = m.end()
    tokens.append(Token("END", "", len(text)))
    return tokens

assert [t.text for t in tokenize("2+30")] == ["2", "+", "30", ""]
```

`m.lastgroup` is the name of the group that matched. The `END` token means the parser can always look at the current token without checking for the end of the list.

## 2. The grammar: precedence as layers

Write one rule per precedence level, **loosest first**. Each rule is built from the next tighter one:

```
sum     := product ("+" product)*
product := atom ("*" atom)*
atom    := NUM | "(" sum ")"
```

`*` binds tighter than `+` only because `product` sits below `sum`. Parentheses jump back to the top rule.

## 3. The parser: one method per rule

```python
class Calc:
    def __init__(self, text: str) -> None:
        self.tokens = tokenize(text)
        self.i = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.i]

    def accept(self, text: str) -> bool:
        """Consume the current token if it matches."""
        if self.current.text == text:
            self.i += 1
            return True
        return False

    def sum(self) -> int:
        value = self.product()
        while self.accept("+"):
            value += self.product()
        return value

    def product(self) -> int:
        value = self.atom()
        while self.accept("*"):
            value *= self.atom()
        return value

    def atom(self) -> int:
        token = self.current
        if token.kind == "NUM":
            self.i += 1
            return int(token.text)
        if self.accept("("):
            value = self.sum()
            if not self.accept(")"):
                raise ValueError(f"expected ')' at position {self.current.pos}")
            return value
        raise ValueError(f"expected a number at position {token.pos}")

assert Calc("2+3*4").sum() == 14
assert Calc("(2+3)*4").sum() == 20
```

This version computes the answer as it goes. Returning a **tree** instead, such as `("+", 2, ("*", 3, 4))`, lets you parse once and evaluate many times. That suits one filter applied to a thousand tests.

## Pitfalls
- **Leftover input.** `Calc("2 3").sum()` returns `2` and ignores the rest. After the top rule, check that the current token is `END`.
- **`finditer` for tokenizing.** It silently skips characters it can't match, so `2 $ 3` looks valid. Match at an exact position instead.
- **Keywords inside names.** The pattern `and|\w+` cuts `android` into `and` + `roid`. Match the whole word first, then check whether it is a keyword.
- **Left recursion.** A rule like `sum := sum "+" product` calls itself before consuming anything, so it recurses forever. Use a loop. The loop also makes `a - b - c` group from the left, as it should.
- **`eval()` as a shortcut.** On input you don't control it runs arbitrary code, and emptying `__builtins__` doesn't make it safe.
- **Errors without a position.** "Invalid expression" is little help; "expected ')' at position 14" can be fixed at a glance.
