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
uv tool install --python 3.15 nezumi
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

| Rule | LLM |
|---|---|
| [extract-function-from-type-checker](nezumi/plugins/extract_function_from_type_checker) | yes |
| [extract-function-from-call](nezumi/plugins/extract_function_from_call) | for some places |
| [extract-chain-from-f-string](nezumi/plugins/extract_chain_from_f_string) | yes |

## Names

- Names are in `snake_case`. A function name starts with a verb, a predicate with `is_`, `has_` or `can_`.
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
