import re


def literal_name(source):
    found = _BODY.fullmatch(source)
    if not found:
        return None
    text = _ESCAPED.sub(' ', found[2])
    if re.search('[\\\\.^$*+?{}\\[\\]()|]', text):
        return None
    words = _WORD.findall(text)[:_WORDS]
    return '_'.join((*words, 'PATTERN')).upper() if words else None
