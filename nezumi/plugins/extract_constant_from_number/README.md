# extract-constant-from-number

A number in a comparison becomes a constant of the module.

## 📛 Example of incorrect code

```py
def is_adult(age):
    return age >= 18
```

## 🍏 Example of correct code

```py
ADULT_AGE = 18


def is_adult(age):
    return age >= ADULT_AGE
```

## When the code stays

The number is `0`, `1`, `2` or `-1`, or both sides are numbers.
