# extract-function-from-type-checker

A `lambda` inside of a `createTypeChecker` list becomes a `def` with a name from the model.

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
