# Nezumi [![PyPI version][PyPIIMGURL]][PyPIURL] [![Build Status][BuildStatusIMGURL]][BuildStatusURL] [![Coverage Status][CoverageIMGURL]][CoverageURL]

[PyPIURL]: https://pypi.org/project/nezumi "PyPI"
[PyPIIMGURL]: https://img.shields.io/pypi/v/nezumi.svg?style=flat
[BuildStatusURL]: https://github.com/coderaiser/nezumi/actions/workflows/ci.yml "Build Status"
[BuildStatusIMGURL]: https://github.com/coderaiser/nezumi/actions/workflows/ci.yml/badge.svg
[CoverageURL]: https://coveralls.io/github/coderaiser/nezumi?branch=master
[CoverageIMGURL]: https://coveralls.io/repos/coderaiser/nezumi/badge.svg?branch=master&service=github

**Nezumi** (鼠, *Japanese "mouse"*) is an AI powered linter for Python.
It finds inline expressions, asks a local LLM to name each one, and moves the expression into
a named definition. It does for Python what [ningen](https://github.com/coderaiser/ningen)
does for JavaScript. It runs on your computer and sends no code to a remote server.

## The name

| Writing | Reading | Meaning |
|---|---|---|
| 鼠 | nezumi | mouse, rat |
| ねずみ | ne-zu-mi | The same word in hiragana |

| Sign | Type | Read here | Other readings | Meaning | Strokes |
|---|---|---|---|---|---|
| 鼠 | kanji | ねずみ (nezumi) | ソ (so), in compound words | mouse, rat | 13 |

| Hiragana | Reading |
|---|---|
| ね | ne |
| ず | zu (す with two dots, which make the sound voiced) |
| み | mi |

- 鼠 is a picture of the animal. The top (臼) shows the head with its teeth. The lower strokes show the legs and the tail.
- The mouse is the first animal of the Japanese zodiac. There it is written 子.
- In folk belief, the mouse is the messenger of Daikokuten (大黒天), a god of good fortune.
- A mouse is small and goes into each corner. `nezumi` goes into each corner of the code and finds what has no name.

## Install

```sh
uv tool install nezumi --index https://abetlen.github.io/llama-cpp-python/whl/cpu
```

With `pip`, add `--extra-index-url` with the same address. PyPI has only the sources of
[llama-cpp-python](https://github.com/abetlen/llama-cpp-python), without the index it is compiled.

The first run that finds a place downloads
[Phi-4-mini-instruct](https://huggingface.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF)
(`Q4_K_M`, about 2.5 GB) into the Hugging Face cache. It needs about 5 GB of free memory.
The index has wheels for Linux (x86_64, aarch64), macOS (arm64) and Windows (x86_64).

## Use

```sh
nezumi src
nezumi src --fix
```

Report mode prints the places and changes no file. Fix mode rewrites the files.

On CI (when `CI` is set) the default formatter is `stream`, and the download of the model prints no
progress bar, only log lines: one before the download, and one for every place the model names,
with the file, the code, the name and the seconds. `SPLIN_PROGRESS_BAR_COLOR` changes the color of the progress bar.

| Flag | Default | Meaning |
|---|---|---|
| `-h`, `--help` | off | print the help |
| `-v`, `--version` | off | print the version |
| `-f`, `--format` | `progress_bar` | a [splin](https://github.com/coderaiser/splin) formatter |
| `--fix` | off | apply the fixes |
| `--trace` | off | write a JSON line for every name to `.nezumi-trace.jsonl`: code, prompts, replies, why a reply is rejected |

A directory is searched for `*.py` files. Hidden directories, `__pycache__` and `fixture`
directories are skipped. A file named on the command line is always linted.

Examine the diff before you commit: a small model can give weak names.

## GitHub Action

```yml
- name: Lint AI
  uses: coderaiser/nezumi@v1
  with:
    paths: .
    fix: "1"
```

The action installs [uv](https://docs.astral.sh/uv/), caches it together with the model,
installs `nezumi` and runs it.

| Input | Default | Meaning |
|---|---|---|
| `run` | `1` | set to `0` to skip running `nezumi` |
| `fix` | `1` | set to `0` to report without rewriting files |
| `paths` | `.` | files or directories to lint |

## Rules

### extract-function-from-type-checker

A `lambda` inside of a `createTypeChecker` list becomes a `def` with a name from the model.
The `def` goes where [extract-function-from-call](#extract-function-from-call) puts it.
A `lambda` that returns a value as it is gets a `get_` name, others are named like a predicate.

#### 📛 Example of incorrect code

```py
is_method = createTypeChecker(
    [
        ('+: node.func', lambda func: func.value in METHODS),
    ]
)
```

#### 🍏 Example of correct code

```py
def is_known_method(func):
    return func.value in METHODS


is_method = createTypeChecker(
    [
        ('+: node.func', is_known_method),
    ]
)
```

### extract-function-from-call

A `lambda` passed to `map`, `filter`, `reduce` or `re.sub`, or as the `key` of `sorted`, `min`, `max`,
`groupby` and `.sort`, becomes a named function. The name of a key function starts with `get_`.

#### 📛 Example of incorrect code

```py
kept = filter(lambda x: x > 0, items)
users.sort(key=lambda u: u.age)
product = reduce(lambda a, b: a * b, items)
loud = re.sub(pattern, lambda m: m[0].upper(), text)
```

#### 🍏 Example of correct code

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

#### Negated `filter`

##### 📛 Example of incorrect code

```py
kept = filter(lambda a: not is_space(a), items)
```

##### 🍏 Example of correct code

```py
from itertools import filterfalse

kept = filterfalse(is_space, items)
```

No call to the model. The import of `filterfalse` is added when it is missing.

#### Simple names

##### 📛 Example of incorrect code

```py
kept = filter(lambda x: x > 0, items)
emails = map(lambda user: user.email, users)
```

##### 🍏 Example of correct code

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

#### Tuple and entry

##### 📛 Example of incorrect code

```py
pairs = map(lambda id, pid: (id, pid), ids, pids)
by_name = dict(map(lambda x: (x.name, x), items))
```

##### 🍏 Example of correct code

```py
def create_id_pid_tuple(id, pid):
    return (id, pid)


def create_entry(x):
    return (x.name, x)


pairs = map(create_id_pid_tuple, ids, pids)
by_name = dict(map(create_entry, items))
```

`nezumi` builds the name from the parameters, with no call to the model.

#### Local variables

##### 📛 Example of incorrect code

```py
def get(base, items):
    return map(lambda item: base + item, items)
```

##### 🍏 Example of correct code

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

#### When the code stays

- A `key` function reads a local: the `lambda` is more clear than `partial`.
- The `lambda` uses a variable of a comprehension, or of a `lambda` around it.
- The `lambda` is in a class body, or in a one line `def`.
- The `lambda` has a default value or a `yield`.

### extract-chain-from-f-string

An f-string with one expression, when that expression is a chain of two or more method calls.

#### 📛 Example of incorrect code

```py
url = f'{base.strip().lower()}/api'
```

#### 🍏 Example of correct code

```py
normalized_base = base.strip().lower()
url = f'{normalized_base}/api'
```

No call to the model when the chain only cleans a string: `base.strip().lower()` is
`normalized_base`, and `_CAMEL.sub('_', name).lower()` is `normalized_name`.

#### When the code stays

The chain must run once and every time its statement runs, so it stays when it is:

- in a `lambda`, a comprehension, or a branch of `x if y else z`, `and`, `or`;
- in the header of `if`, `while`, `for` or `with`, or in an `assert`;
- on a line with several statements, or with a `:=`;
- in a class body;
- printed with `=`, as in `f'{chain=}'`.

### extract-constant-from-number

A number in a comparison becomes a constant of the module.

#### 📛 Example of incorrect code

```py
def is_adult(age):
    return age >= 18
```

#### 🍏 Example of correct code

```py
MIN_AGE = 18


def is_adult(age):
    return age >= MIN_AGE
```

No call to the model when the comparison gives the name: `len(path) > 255` is `MAX_PATH_LENGTH`,
`age >= 18` is `MIN_AGE`. The model names a number compared with `==` or `!=`, and a subject that
says nothing, such as `x` or `value`.

#### When the code stays

The number is `0`, `1`, `2` or `-1`, or both sides are numbers.
The name from the model is weak, such as `LIMIT` or `MAX_VALUE`.

### extract-constant-from-regex

A literal regular expression passed to a function of `re` is compiled once.

#### 📛 Example of incorrect code

```py
import re


def check(text):
    return re.match(r'\S+@\S+', text)
```

#### 🍏 Example of correct code

```py
import re

EMAIL_PATTERN = re.compile(r'\S+@\S+')


def check(text):
    return EMAIL_PATTERN.match(text)
```

#### When the code stays

The call has flags, or `import re` is not at the top of the file. An expression with a lookaround,
such as `(?=x)`, stays too: the model has no good name for it. A name has one or two words before
`_PATTERN`. A weak name, such as `MATCHED_PATTERN`, is not taken: the expression stays.

## Names

- Names are in `snake_case`. A function name starts with a verb, a predicate with `is_`, `has_` or `can_`,
  a `key=` function with `get_`, a constant is in `UPPER_CASE`.
- A function goes under the imports, in a test file it stays next to the place.
- A new name differs from every name in the file, from keywords and from builtins.
- All rules share one list of selected names.
- A function or variable name with a vague word, `value`, `items` or `string`, is asked again. It stays
  when the model has no other name.
- A weak constant name is not asked again: the place stays.
- A name that is not valid is asked again with a higher temperature, up to 10 times. Then the place stays.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | fix mode, or report mode found nothing |
| `1` | report mode found a place |
| `2` | unknown option |
| `3` | a path matches no file |
| `5` | unknown formatter |

A file that cannot be parsed is printed and skipped.

## License

MIT
