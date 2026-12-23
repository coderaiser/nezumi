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
uv tool install nezumi
```

The first run that finds a place downloads
[Phi-4-mini-instruct](https://huggingface.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF)
(`Q4_K_M`, about 2.5 GB) into the Hugging Face cache. It needs about 4 GB of free memory.
[mistralrs](https://pypi.org/project/mistralrs/) has wheels for Linux (x86_64, aarch64),
macOS (arm64) and Windows (x86_64), there is none for Intel macOS.

## Use

```sh
nezumi src
nezumi src --fix
```

Report mode prints the places and changes no file. Fix mode rewrites the files.

On CI (when `CI` is set) the default formatter is `stream`, and the download of the model prints no
progress. `SPLIN_PROGRESS_BAR_COLOR` changes the color of the progress bar.

| Flag | Default | Meaning |
|---|---|---|
| `-h`, `--help` | off | print the help |
| `-v`, `--version` | off | print the version |
| `-f`, `--format` | `progress_bar` | a [splin](https://github.com/coderaiser/splin) formatter |
| `--fix` | off | apply the fixes |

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

| 📛 Before | 🍏 After | LLM |
|---|---|---|
| `filter(lambda x: x > 0, items)` | `filter(is_positive, items)` | yes |
| `sorted(users, key=lambda u: u.age)` | `sorted(users, key=get_age)` | yes |
| `reduce(lambda a, b: a * b, items)` | `reduce(multiply_pair, items)` | yes |
| `re.sub(r'a', lambda m: m[0].upper(), text)` | `re.sub(r'a', replace_upper, text)` | yes |
| `filter(lambda a: not is_space(a), items)` | `filterfalse(is_space, items)` | no |
| `map(lambda id, pid: (id, pid), ids, pids)` | `map(create_id_pid_tuple, ids, pids)` | no |
| `dict(map(lambda x: (x.name, x), items))` | `dict(map(create_entry, items))` | no |

The `def` is placed before the statement, so it sees the variables of the function around it.
The import of `filterfalse` is added when it is missing.

#### When the code stays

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

#### When the code stays

The chain must run once and every time its statement runs, so it stays when it is:

- in a `lambda`, a comprehension, or a branch of `x if y else z`, `and`, `or`;
- in the header of `if`, `while`, `for` or `with`, or in an `assert`;
- on a line with several statements, or with a `:=`;
- in a class body;
- printed with `=`, as in `f'{chain=}'`.

### extract-variable-from-condition

The condition of an `if` with three or more parts of `and`, `or` gets a name.

#### 📛 Example of incorrect code

```py
if token.end and now > token.end and not token.forever:
    remove(token)
```

#### 🍏 Example of correct code

```py
is_expired = token.end and now > token.end and not token.forever
if is_expired:
    remove(token)
```

#### When the code stays

It is an `elif`, it is in a class body, or it has a `:=`.

### extract-constant-from-number

A number in a comparison becomes a constant of the module.

#### 📛 Example of incorrect code

```py
def is_adult(age):
    return age >= 18
```

#### 🍏 Example of correct code

```py
ADULT_AGE = 18


def is_adult(age):
    return age >= ADULT_AGE
```

#### When the code stays

The number is `0`, `1`, `2` or `-1`, or both sides are numbers.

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

The call has flags, or `import re` is not at the top of the file.

## Names

- Names are in `snake_case`. A function name starts with a verb, a predicate with `is_`, `has_` or `can_`,
  a `key=` function with `get_`, a constant is in `UPPER_CASE`.
- A function goes under the imports, in a test file it stays next to the place.
- A new name differs from every name in the file, from keywords and from builtins.
- All rules share one list of selected names.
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
