# extract-chain-from-f-string

An f-string with one expression, when that expression is a chain of two or more method calls.

## 📛 Example of incorrect code

```py
url = f'{base.strip().lower()}/api'
```

## 🍏 Example of correct code

```py
normalized_base = base.strip().lower()
url = f'{normalized_base}/api'
```

No call to the model when the chain only cleans a string: `base.strip().lower()` is
`normalized_base`, and `_CAMEL.sub('_', name).lower()` is `normalized_name`.

## When the code stays

The chain must run once and every time its statement runs, so it stays when it is:

- in a `lambda`, a comprehension, or a branch of `x if y else z`, `and`, `or`;
- in the header of `if`, `while`, `for` or `with`, or in an `assert`;
- on a line with several statements, or with a `:=`;
- in a class body;
- printed with `=`, as in `f'{chain=}'`.
