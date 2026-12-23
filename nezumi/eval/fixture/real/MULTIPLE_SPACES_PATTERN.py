import re


def _change(text):
    if text[:1] not in ('+', '-'):
        return None
    return re.sub(' {2,}', ' ', text).replace(' :', ':')
