import re

EMAIL_PATTERN = re.compile(r'\d+@\w+')
COMMA_PATTERN = re.compile(r',\s*')


def check(text):
    return EMAIL_PATTERN.match(text)


def split(text):
    return COMMA_PATTERN.split(text, 1)


def clean(text):
    return COMMA_PATTERN.sub(' ', text)
