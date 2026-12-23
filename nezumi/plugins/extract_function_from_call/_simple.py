import libcst as cst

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


def is_negation(function):
    body = function.body
    return isinstance(body, cst.UnaryOperation) and isinstance(body.operator, cst.Not)


def _attribute_of(node, param):
    if not isinstance(node, cst.Attribute) or code_of(node.value) != param:
        return None
    return node.attr.value


def _method_of(node, param):
    if not isinstance(node, cst.Call) or node.args:
        return None
    return _attribute_of(node.func, param)


def _only_argument(node, param):
    if not isinstance(node, cst.Call) or len(node.args) != 1:
        return None
    if code_of(node.args[0].value) != param or not isinstance(node.func, cst.Name):
        return None
    return node.func.value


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
    return None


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
    params = function.params.params
    if len(params) != 1:
        return None
    param = params[0].name.value
    if method == 'filter':
        return _predicate(function.body, param)
    if method in _KEYS:
        return _key(function.body, param)
    return _transform(function.body, param) if method == 'map' else None
