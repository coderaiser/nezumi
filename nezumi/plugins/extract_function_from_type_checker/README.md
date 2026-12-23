# extract-function-from-type-checker

A `lambda` inside of a `createTypeChecker` list becomes a `def` with a name from the model.
The `def` goes where [extract-function-from-call](../extract_function_from_call) puts it.
A `lambda` that returns a value as it is gets a `get_` name, others are named like a predicate.

## 📛 Example of incorrect code

```py
is_method = createTypeChecker(
    [
        ('+: node.func', lambda func: func.value in METHODS),
    ]
)
```

## 🍏 Example of correct code

```py
def is_known_method(func):
    return func.value in METHODS


is_method = createTypeChecker(
    [
        ('+: node.func', is_known_method),
    ]
)
```
