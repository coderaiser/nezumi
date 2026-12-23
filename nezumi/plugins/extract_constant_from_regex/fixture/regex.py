import re


def check(text):
    return re.match(r'\d+@\w+', text)


def split(text):
    return re.split(r',\s*', text, 1)


def clean(text):
    return re.sub(r',\s*', ' ', text)
