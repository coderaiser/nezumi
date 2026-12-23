import re

_WORDS = 2
_BODY = re.compile(r'[rRbB]*([\'"])\^?(.*?)\$?\1', re.DOTALL)
_ESCAPED = re.compile(r'\\[^a-zA-Z0-9]')
_SYNTAX = re.compile(r'[\\.^$*+?{}\[\]()|]')
_WORD = re.compile('[a-zA-Z]+')


def literal_name(source):
    found = _BODY.fullmatch(source)
    if not found:
        return None
    text = _ESCAPED.sub(' ', found[2])
    if _SYNTAX.search(text):
        return None
    words = _WORD.findall(text)[:_WORDS]
    return '_'.join((*words, 'PATTERN')).upper() if words else None
