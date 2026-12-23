# extract-constant-from-number

A number in a comparison becomes a constant of the module.

## 📛 Example of incorrect code

```py
def is_adult(age):
    return age >= 18
```

## 🍏 Example of correct code

```py
MIN_AGE = 18


def is_adult(age):
    return age >= MIN_AGE
```

## Names from the comparison

No call to the model when the comparison gives the name:

| Code | Name |
|---|---|
| `len(path) > 255` | `MAX_PATH_LENGTH` |
| `len(files) > 100` | `MAX_FILES` |
| `age >= 18` | `MIN_AGE` |
| `retries >= 5` | `MAX_RETRIES` |

The model names a number compared with `==` or `!=`, and a subject that says nothing, such as
`x` or `value`.

## When the code stays

The number is `0`, `1`, `2` or `-1`, or both sides are numbers.
The name from the model is weak, such as `LIMIT` or `MAX_VALUE`.
