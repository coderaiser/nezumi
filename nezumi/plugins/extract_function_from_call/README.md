# extract-function-from-call

A `lambda` passed to `map`, `filter`, `reduce` or `re.sub`, or as the `key` of `sorted`, `min`, `max`,
`groupby` and `.sort`, becomes a named function. The name of a key function starts with `get_`.

## 📛 Example of incorrect code

```py
kept = filter(lambda x: x > 0, items)
users.sort(key=lambda u: u.age)
product = reduce(lambda a, b: a * b, items)
loud = re.sub(pattern, lambda m: m[0].upper(), text)
```

## 🍏 Example of correct code

```py
def is_positive(x):
    return x > 0


def get_age(u):
    return u.age


def multiply_pair(a, b):
    return a * b


def replace_upper(m):
    return m[0].upper()


kept = filter(is_positive, items)
users.sort(key=get_age)
product = reduce(multiply_pair, items)
loud = re.sub(pattern, replace_upper, text)
```

The local model names the function. The name of a key function starts with `get_`.

## Negated `filter`

### 📛 Example of incorrect code

```py
kept = filter(lambda a: not is_space(a), items)
```

### 🍏 Example of correct code

```py
from itertools import filterfalse

kept = filterfalse(is_space, items)
```

No call to the model. The import of `filterfalse` is added when it is missing.

## Simple names

### 📛 Example of incorrect code

```py
kept = filter(lambda x: x > 0, items)
emails = map(lambda user: user.email, users)
```

### 🍏 Example of correct code

```py
def is_positive(x):
    return x > 0


def get_email(user):
    return user.email


kept = filter(is_positive, items)
emails = map(get_email, users)
```

No call to the model when the shape of the `lambda` gives the name. `isinstance(x, Call)` is `is_call`,
`x.name in BUILTINS` is `is_builtin`, and in `reduce` `a + b` is `add`, `a * b` is `multiply`.
The first two work in a `createTypeChecker` list too. A predicate with `not` never
gets `not` or `non` in its name.

## Tuple and entry

### 📛 Example of incorrect code

```py
pairs = map(lambda id, pid: (id, pid), ids, pids)
by_name = dict(map(lambda x: (x.name, x), items))
```

### 🍏 Example of correct code

```py
def create_id_pid_tuple(id, pid):
    return (id, pid)


def create_entry(x):
    return (x.name, x)


pairs = map(create_id_pid_tuple, ids, pids)
by_name = dict(map(create_entry, items))
```

`nezumi` builds the name from the parameters, with no call to the model.

## Local variables

### 📛 Example of incorrect code

```py
def get(base, items):
    return map(lambda item: base + item, items)
```

### 🍏 Example of correct code

```py
from functools import partial


def add_base(base, item):
    return base + item


def get(base, items):
    return map(partial(add_base, base), items)
```

The locals the `lambda` reads become the first parameters of the function. `partial` takes the
value at once, so when a local can get another value later, the `def` stays before the statement
and sees the variable itself. The same happens when `partial` or the function name is already used.

In a test file (`*.spec.py`, `*_spec.py`, `test_*.py`, `*_test.py`, `conftest.py`, `tests/`) the
`def` always stays before the statement.

## When the code stays

- A `key` function reads a local: the `lambda` is more clear than `partial`.
- The `lambda` uses a variable of a comprehension, or of a `lambda` around it.
- The `lambda` is in a class body, or in a one line `def`.
- The `lambda` has a default value or a `yield`.
