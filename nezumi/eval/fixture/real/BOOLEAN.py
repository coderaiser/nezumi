import re


def _inverted_target(text):
    found = re.match('^-(.*->\\s*)([+-])$', text)
    if found:
        return f'+{found[1]}{_FLIP[found[2]]}'
    found = _TARGET.match(text)
    if found:
        negation = '' if found[2] else '!'
        return f'+{found[1]}{negation}{found[3]}'
    return None
