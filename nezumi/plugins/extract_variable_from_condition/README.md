# extract-variable-from-condition

The condition of an `if` with three or more parts of `and`, `or` gets a name.

## 📛 Example of incorrect code

```py
if token.end and now > token.end and not token.forever:
    remove(token)
```

## 🍏 Example of correct code

```py
is_expired = token.end and now > token.end and not token.forever
if is_expired:
    remove(token)
```

## When the code stays

It is an `elif`, it is in a class body, or it has a `:=`.
