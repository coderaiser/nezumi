import re


def parse_dsl(text):
    found = re.match('^([+-])(?::\\s*(.*?))??\\s*(?:->\\s*(!?))?$', text)
    if not found:
        return None
    sign, selector, negation = found.groups()
    return (sign, selector or '', negation)
