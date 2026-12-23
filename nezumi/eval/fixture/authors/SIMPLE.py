import re


def _is_simple(variables, _path):
    pattern = variables['__b'].value
    return isSimpleString(pattern) and re.fullmatch('[\\w\\s-]+', pattern.evaluated_value) is not None
