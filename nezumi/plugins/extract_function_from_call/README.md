# extract-function-from-call

A `lambda` passed to `map`, `filter`, `reduce` or `re.sub`, or as the `key` of `sorted`, `min`, `max`,
`groupby` and `.sort`, becomes a named function. The name of a key function starts with `get_`.

| 📛 Before | 🍏 After | LLM |
|---|---|---|
| `filter(lambda x: x > 0, items)` | `filter(is_positive, items)` | yes |
| `sorted(users, key=lambda u: u.age)` | `sorted(users, key=get_age)` | yes |
| `reduce(lambda a, b: a * b, items)` | `reduce(multiply_pair, items)` | yes |
| `re.sub(r'a', lambda m: m[0].upper(), text)` | `re.sub(r'a', replace_upper, text)` | yes |
| `filter(lambda a: not is_space(a), items)` | `filterfalse(is_space, items)` | no |
| `map(lambda id, pid: (id, pid), ids, pids)` | `map(create_id_pid_tuple, ids, pids)` | no |
| `dict(map(lambda x: (x.name, x), items))` | `dict(map(create_entry, items))` | no |

The `def` goes under the imports. The locals the `lambda` reads become its first parameters:

```py
# before
def get(table, found):
    return sorted(found, key=lambda item: table.position(item))


# after
from functools import partial


def get_position(table, item):
    return table.position(item)


def get(table, found):
    return sorted(found, key=partial(get_position, table))
```

`partial` takes the value at once. So when a local can get another value later, the `def` stays
before the statement and sees the variable itself. The same happens when `partial` or the
function name is already used. In a test file (`*.spec.py`, `*_spec.py`, `test_*.py`,
`*_test.py`, `conftest.py`, `tests/`) the `def` always stays before the statement.

The imports of `filterfalse` and `partial` are added when they are missing.

## When the code stays

- The `lambda` uses a variable of a comprehension, or of a `lambda` around it.
- The `lambda` is in a class body, or in a one line `def`.
- The `lambda` has a default value or a `yield`.
