import re


def literal_name(source):
    found = _BODY.fullmatch(source)
    if not found:
        return None
    text = _ESCAPED.sub(' ', found[2])
    if _SYNTAX.search(text):
        return None
    words = re.findall('[a-zA-Z]+', text)[:_WORDS]
    return '_'.join((*words, 'PATTERN')).upper() if words else None
