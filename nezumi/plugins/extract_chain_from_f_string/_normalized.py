import re

import libcst as cst
from splin.operator import createTypeChecker

_CAMEL = re.compile(r'(?<=[a-z0-9])(?=[A-Z])')
_CLEANING = frozenset(
    (
        'capitalize',
        'casefold',
        'lower',
        'lstrip',
        'removeprefix',
        'removesuffix',
        'replace',
        'rstrip',
        'strip',
        'title',
        'upper',
    )
)

_is_method_call = createTypeChecker(
    [
        '-: -> !Call',
        '+: func -> Attribute',
    ]
)


def _substituted(call):
    owner = call.func.value
    if call.func.attr.value != 'sub' or not isinstance(owner, cst.Name):
        return None
    if owner.value == 're':
        index = 2
    elif owner.value.isupper():
        index = 1
    else:
        return None
    return call.args[index].value if len(call.args) > index else None


def _subject_of(node):
    while _is_method_call(node):
        if node.func.attr.value not in _CLEANING:
            return _substituted(node)
        node = node.func.value
    return node


def normalized_name(chain):
    subject = _subject_of(chain)
    if isinstance(subject, cst.Attribute):
        subject = subject.attr
    if not isinstance(subject, cst.Name):
        return None
    words = _CAMEL.sub('_', subject.value).lower().strip('_')
    return f'normalized_{words}'
