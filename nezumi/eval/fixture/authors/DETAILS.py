import re


def syntax_error(source):
    try:
        babel.parse(source)
    except babel.ParseError as error:
        message = re.sub(' at byte range .*$', '', error.message.removeprefix('parser error: '))
        return f'{message} ({error.raw_line}:{error.raw_column})'
    return None
