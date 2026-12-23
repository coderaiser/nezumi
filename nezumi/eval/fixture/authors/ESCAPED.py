import re


def literal_name(source):
    found = _BODY.fullmatch(source)
    if not found:
        return None
    text = re.sub('\\\\[^a-zA-Z0-9]', ' ', found[2])
    if _SYNTAX.search(text):
        return None
    words = _WORD.findall(text)[:_WORDS]
    return '_'.join((*words, 'PATTERN')).upper() if words else None
