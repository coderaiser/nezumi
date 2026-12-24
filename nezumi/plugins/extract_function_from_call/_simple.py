import re

import libcst as cst
from splin.operator import createTypeChecker

from nezumi.plugins._code import code_of

_KEYS = ('sorted', 'min', 'max', 'sort', 'groupby')
_COMPARED = {
    '{} > 0': 'is_positive',
    '{} < 0': 'is_negative',
    '{} % 2 == 0': 'is_even',
    '{} is None': 'is_none',
    '{} is not None': 'is_not_none',
}
_COMPUTED = {'{} * 2': 'double', '{} ** 2': 'square'}
_CONVERSIONS = ('int', 'float', 'str', 'bool', 'list', 'tuple', 'set')
_SHORT = 3
_PAIR = 2
_REDUCED = {'{} + {}': 'add', '{} * {}': 'multiply'}
_CAMEL = re.compile(r'(?<=[a-z0-9])(?=[A-Z])')

_is_bare_call = createTypeChecker(
    [
        ('-: -> !Call',),
        ('+: args.length', '=', 0),
    ]
)

_is_named_call = createTypeChecker(
    [
        ('-: -> !Call',),
        ('-: args.length', '!=', 1),
        ('+: func -> Name',),
    ]
)

_is_type_check = createTypeChecker(
    [
        ('-: -> !Call',),
        ('-: func -> !Name',),
        ('-: func.value', '!=', 'isinstance'),
        ('-: args.length', '!=', 2),
        ('+: args.1.value -> Name',),
        ('+: args.1.value -> Attribute',),
    ]
)

_is_membership = createTypeChecker(
    [
        ('-: -> !Comparison',),
        ('-: comparisons.length', '!=', 1),
        ('-: comparisons.0.operator -> !In',),
        ('+: comparisons.0.comparator -> Name',),
    ]
)


def is_negation(function):
    body = function.body
    return isinstance(body, cst.UnaryOperation) and isinstance(body.operator, cst.Not)


def _attribute_of(node, param):
    if not isinstance(node, cst.Attribute) or code_of(node.value) != param:
        return None
    return node.attr.value


def _method_of(node, param):
    if not _is_bare_call(node):
        return None
    return _attribute_of(node.func, param)


def _only_argument(node, param):
    if not _is_named_call(node) or code_of(node.args[0].value) != param:
        return None
    return node.func.value


def _root_of(node):
    while isinstance(node, cst.Attribute):
        node = node.value
    return code_of(node)


def _checked_type(body, param):
    if not _is_type_check(body) or _root_of(body.args[0].value) != param:
        return None
    kind = body.args[1].value
    name = kind.attr.value if isinstance(kind, cst.Attribute) else kind.value
    attribute_code = _CAMEL.sub('_', name).lower()
    return f'is_{attribute_code}'


def _member_of(body, param):
    if not _is_membership(body) or _root_of(body.left) != param:
        return None
    constant = body.comparisons[0].comparator.value
    return f'is_{constant.lower().removesuffix("s")}' if constant.isupper() else None


def _predicate(body, param):
    source = code_of(body)
    for shape, name in _COMPARED.items():
        if source == shape.format(param):
            return name
    method = _method_of(body, param)
    if method and method.startswith('is'):
        attribute_of = method.removeprefix('is').removeprefix('_')
        return f'is_{attribute_of}'
    if isinstance(body, cst.Comparison) and source.endswith(' is None'):
        attribute = _attribute_of(body.left, param)
        return attribute and f'has_no_{attribute}'
    return _checked_type(body, param) or _member_of(body, param)


def predicate_name(function):
    params = function.params.params
    if len(params) != 1:
        return None
    return _predicate(function.body, params[0].name.value)


def _reduced(function):
    params = [param.name.value for param in function.params.params]
    if len(params) != _PAIR:
        return None
    source = code_of(function.body)
    found = (name for shape, name in _REDUCED.items() if source == shape.format(*params))
    return next(found, None)


def _key(body, param):
    if _only_argument(body, param) == 'len':
        return 'get_length'
    found = _attribute_of(body, param) or _method_of(body, param)
    return found and f'get_{found}'


def _transform(body, param):
    source = code_of(body)
    for shape, name in _COMPUTED.items():
        if source == shape.format(param):
            return name
    converted = _only_argument(body, param)
    if converted in _CONVERSIONS:
        return f'to_{converted}'
    attribute = _attribute_of(body, param)
    if attribute:
        return f'get_{attribute}'
    method = _method_of(body, param)
    if method and '_' in method:
        return method
    return f'{method}_{param}' if method and len(param) >= _SHORT else None


def simple_name(method, function):
    if method == 'reduce':
        return _reduced(function)
    params = function.params.params
    if len(params) != 1:
        return None
    param = params[0].name.value
    if method == 'filter':
        return predicate_name(function)
    if method in _KEYS:
        return _key(function.body, param)
    return _transform(function.body, param) if method == 'map' else None
