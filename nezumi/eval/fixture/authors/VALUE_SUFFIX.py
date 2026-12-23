import re


def constant_name(reply, taken):
    name = _snake_case(reply)
    name = name and re.sub('(_[0-9]+)+$', '', name).upper()
    return name if name and _is_free(name, taken) else None
