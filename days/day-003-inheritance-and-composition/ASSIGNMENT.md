# Assignment 003: Notifiers - mixins first, then composition (~15 min)

Create `solution.py` in this folder, push to this branch, merge the PR.

**Part 1 - cooperative inheritance.**
1. `class Notifier` with `__init__(self, **kwargs)` and `send(self, message: str) -> str` returning `message` unchanged.
2. `class EmailNotifier(Notifier)` taking keyword-only `address`; `send` returns `f"to {address}: {message}"`. `class SmsNotifier(Notifier)` taking keyword-only `phone`; `send` returns `f"sms {phone}: {message}"`, truncating the *message* to 20 characters.
3. Two mixins that transform the message, then delegate with `super().send(...)`:
   - `UpperMixin`: upper-cases the message.
   - `SignatureMixin`: takes keyword-only `signature` in `__init__` and appends `f" -- {signature}"` to the message.
4. Build `class LoudSignedEmail(UpperMixin, SignatureMixin, EmailNotifier)` and `class SignedLoudEmail(SignatureMixin, UpperMixin, EmailNotifier)`.
   **Before running**, write in a comment what `.send("hi")` returns for each and what each `__mro__` is. Then print both and check yourself.
5. Rules: every `__init__` uses `super().__init__(**kwargs)`; no class calls a parent by name.

**Part 2 - refactor to composition.** Now imagine 3 channels x 4 transforms. Write `class ComposedNotifier` that takes a `channel` (any object with `deliver(text: str) -> str`) and a list of `transforms` (plain callables `str -> str`, applied in list order). Implement `EmailChannel` and `SmsChannel` and reproduce both Part 1 outputs, e.g.
```python
ComposedNotifier(EmailChannel("a@b.c"), [str.upper, add_signature("bot")]).send("hi")
```
`add_signature(sig)` is a function returning a transform (a closure).

Bonus: add a `SlackChannel` and count how many new classes Part 1 would need for Slack with the same 2 mixins in both orders vs. Part 2.

End the file with an `if __name__ == "__main__":` demo printing the MROs, every `send` result, and showing that a misspelled keyword, e.g. `EmailNotifier(address="x", signatur="bot")`, travels up the chain and raises `TypeError` in `object.__init__`.
