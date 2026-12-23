# extract-constant-from-regex

A literal regular expression passed to a function of `re` is compiled once.

## 📛 Example of incorrect code

```py
import re


def check(text):
    return re.match(r'\S+@\S+', text)
```

## 🍏 Example of correct code

```py
import re

EMAIL_PATTERN = re.compile(r'\S+@\S+')


def check(text):
    return EMAIL_PATTERN.match(text)
```

## When the code stays

The call has flags, or `import re` is not at the top of the file. An expression with a lookaround,
such as `(?=x)`, stays too: the model has no good name for it. A name has one or two words before
`_PATTERN`.

## Plain text

A regular expression that is plain text gets its name from the first two words, with no call to the
model: `'not ok 2'` is `NOT_OK_PATTERN`.
