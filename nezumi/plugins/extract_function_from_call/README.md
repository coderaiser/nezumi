# extract-function-from-call

A `lambda` passed to `map` or `filter`, or as the `key` of `sorted`, `min`, `max` and `.sort`,
becomes a named function.

| 📛 Before | 🍏 After | LLM |
|---|---|---|
| `filter(lambda x: x > 0, items)` | `filter(is_positive, items)` | yes |
| `sorted(users, key=lambda u: u.age)` | `sorted(users, key=get_age)` | yes |
| `filter(lambda a: not is_space(a), items)` | `filterfalse(is_space, items)` | no |
| `map(lambda id, pid: (id, pid), ids, pids)` | `map(create_id_pid_tuple, ids, pids)` | no |
| `dict(map(lambda x: (x.name, x), items))` | `dict(map(create_entry, items))` | no |

The `def` is placed before the statement, so it sees the variables of the function around it.
The import of `filterfalse` is added when it is missing.

## When the code stays

- The `lambda` uses a variable of a comprehension, or of a `lambda` around it.
- The `lambda` is in a class body, or in a one line `def`.
- The `lambda` has a default value or a `yield`.
