import re


def _snake_case(reply):
    line = reply.strip().partition('\n')[0]
    name = line.strip().strip('`\'"').removesuffix('()')
    name = _CAMEL.sub('_', name).lower()
    return name if re.fullmatch('[a-z_][a-z0-9_]*', name) else None
