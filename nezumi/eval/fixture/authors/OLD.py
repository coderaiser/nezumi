import re


def fix(path):
    text = path.node.value.value
    quote, alias = (text[0], text[1:-1])
    new = re.sub('(\\d*)(M|Q|Y|BM|BQ|BY|SM|CBM)(-[A-Z]{3})?', '\\1\\2E\\3', alias)
    replace_with(path.get('value'), template(f'{quote}{new}{quote}'))
