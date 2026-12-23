import builtins
import keyword
import re

import libcst as cst

from nezumi.plugins._code import descendants

PREDICATES = ('is', 'has', 'can', 'should', 'will')
VERBS = frozenset(
    (
        *PREDICATES,
        *[
            'add',
            'apply',
            'append',
            'build',
            'calculate',
            'check',
            'clamp',
            'clean',
            'clone',
            'collect',
            'combine',
            'compare',
            'compute',
            'contains',
            'convert',
            'copy',
            'count',
            'create',
            'decode',
            'double',
            'encode',
            'ends',
            'ensure',
            'enable',
            'disable',
            'extract',
            'fetch',
            'filter',
            'find',
            'flatten',
            'format',
            'generate',
            'get',
            'group',
            'handle',
            'includes',
            'join',
            'load',
            'make',
            'map',
            'matches',
            'merge',
            'normalize',
            'pair',
            'parse',
            'process',
            'read',
            'multiply',
            'reduce',
            'remove',
            'render',
            'replace',
            'resolve',
            'reverse',
            'run',
            'sanitize',
            'save',
            'scale',
            'search',
            'select',
            'send',
            'set',
            'sort',
            'split',
            'square',
            'starts',
            'strip',
            'sum',
            'test',
            'to',
            'toggle',
            'transform',
            'trim',
            'update',
            'validate',
            'verify',
            'wrap',
            'write',
        ],
    )
)
_IDENTIFIER = re.compile(r'[a-z_][a-z0-9_]*')
_CAMEL = re.compile(r'(?<=[a-z0-9])(?=[A-Z])')
_VALUE_SUFFIX = re.compile(r'(_[0-9]+)+$')


def taken_names(source):
    """A new name must differ from every name of the file."""
    found = descendants(cst.parse_module(source))
    names = {node.value for node in found if isinstance(node, cst.Name)}
    return names | set(keyword.kwlist) | set(keyword.softkwlist) | set(dir(builtins))


def _snake_case(reply):
    line = reply.strip().partition('\n')[0]
    name = line.strip().strip('`\'"').removesuffix('()')
    name = _CAMEL.sub('_', name).lower()
    return name if _IDENTIFIER.fullmatch(name) else None


def function_name(reply, taken):
    name = _snake_case(reply)
    if not name:
        return None
    words = name.split('_')
    index = next((i for i, word in enumerate(words) if word in VERBS), None)
    if index is None:
        return None
    name = '_'.join([words[index], *words[:index], *words[index + 1 :]])
    return None if name in taken else name


def getter_name(reply, taken):
    """A bare noun gets the 'get_' prefix, any other verb is not a getter."""
    name = _snake_case(reply)
    if not name:
        return None
    if name.split('_')[0] not in VERBS:
        name = f'get_{name}'
    return name if name.startswith('get_') and name not in taken else None


def variable_name(reply, taken):
    name = _snake_case(reply)
    if not name or name in taken or name.split('_')[0] in PREDICATES:
        return None
    return name


def predicate_name(reply, taken):
    name = _snake_case(reply)
    if not name or name in taken or name.split('_')[0] not in PREDICATES:
        return None
    if 'condition' in name.split('_'):
        return None
    return name


def constant_name(reply, taken):
    name = _snake_case(reply)
    name = name and _VALUE_SUFFIX.sub('', name).upper()
    return None if not name or name in taken else name


def pattern_name(reply, taken):
    name = constant_name(reply, set())
    if not name:
        return None
    name = f'{name.removesuffix("_PATTERN")}_PATTERN'
    return None if name in taken else name


def unique_name(name, taken):
    found = name
    number = 2
    while found in taken:
        found = f'{name}_{number}'
        number += 1
    return found
