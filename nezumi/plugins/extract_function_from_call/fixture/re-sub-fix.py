import re


def replace_upper(found):
    return found.group().upper()


text = re.sub(r'a', replace_upper, source)
