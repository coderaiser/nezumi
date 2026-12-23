import re


def variables_of(text):
    return list(dict.fromkeys(re.findall('(__[A-Za-z]\\w*)', text)))
