import builtins
import keyword
import re

import libcst as cst

from nezumi.plugins._code import descendants

_PATTERN_WORDS = 2
_VAGUE = frozenset(('COUNT', 'VALUE', 'STRING', 'TEXT', 'PATTERN'))
_NOISE = frozenset(('RE', 'REGEX'))
_WEAK_STYLES = ('constant', 'pattern')
_MATCHED = frozenset(('MATCH', 'MATCHED', 'MATCHING'))
_EMPTY = frozenset(
    (
        *_VAGUE,
        *_NOISE,
        *_MATCHED,
        'CONST',
        'CONSTANT',
        'LENGTH',
        'LIMIT',
        'MAGIC',
        'MAX',
        'MIN',
        'NUM',
        'NUMBER',
        'SIZE',
        'THRESHOLD',
    )
)
_FILLERS = frozenset(('value', 'result', 'new', 'func', 'function', 'custom', 'other', 'alt'))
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
            'negate',
            'reduce',
            'remove',
            'render',
            'replace',
            'resolve',
            'reverse',
            'round',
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


def is_padded(name, taken):
    stem, _, last = name.rpartition('_')
    return last.lower() in _FILLERS and stem in taken


def _is_free(name, taken):
    return name not in taken and not is_padded(name, taken)


def function_name(reply, taken):
    name = _snake_case(reply)
    if not name:
        return None
    words = name.split('_')
    index = next((i for i, word in enumerate(words) if word in VERBS), None)
    if index is None:
        return None
    name = '_'.join([words[index], *words[:index], *words[index + 1 :]])
    return name if _is_free(name, taken) else None


def getter_name(reply, taken):
    """A bare noun gets the 'get_' prefix, any other verb is not a getter."""
    name = _snake_case(reply)
    if not name:
        return None
    if name.split('_')[0] not in VERBS:
        name = f'get_{name}'
    return name if name.startswith('get_') and _is_free(name, taken) else None


def variable_name(reply, taken):
    name = _snake_case(reply)
    if not name or not _is_free(name, taken) or name.split('_')[0] in PREDICATES:
        return None
    return name


def constant_name(reply, taken):
    name = _snake_case(reply)
    name = name and _VALUE_SUFFIX.sub('', name).upper()
    return name if name and _is_free(name, taken) else None


def is_weak(reply, style):
    name = style in _WEAK_STYLES and constant_name(reply, set())
    if not name:
        return False
    words = set(name.split('_'))
    return bool(words & _MATCHED) or words <= _EMPTY


def pattern_name(reply, taken):
    name = constant_name(reply, set())
    if not name:
        return None
    words = [word for word in name.removesuffix('_PATTERN').split('_') if word not in _NOISE]
    if not words or len(words) > _PATTERN_WORDS or _VAGUE & set(words):
        return None
    name = '_'.join((*words, 'PATTERN'))
    return None if name in taken else name


def unique_name(name, taken):
    found = name
    number = 2
    while found in taken:
        found = f'{name}_{number}'
        number += 1
    return found
