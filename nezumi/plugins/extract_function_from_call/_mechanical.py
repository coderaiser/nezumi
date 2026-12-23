"""Names that do not need the model."""

import libcst as cst

from nezumi.plugins._code import raw

_PAIR = 2


def _plain_params(function):
    params = function.params
    others = (params.posonly_params, params.kwonly_params)
    if any(others) or params.star_kwarg or isinstance(params.star_arg, cst.Param | cst.ParamStar):
        return None
    return [param.name.value for param in params.params]


def _plain_names(items):
    values = [item.value for item in items if not getattr(item, 'star', '')]
    if len(values) != len(items) or not all(isinstance(value, cst.Name) for value in values):
        return None
    return [value.value for value in values]


def negated(call, function):
    """'filter(lambda a: not f(a), items)' gives 'f'."""
    body = function.body
    if not isinstance(call.func, cst.Name) or call.func.value != 'filter':
        return None
    if not isinstance(body, cst.UnaryOperation) or not isinstance(body.operator, cst.Not):
        return None
    inner = body.expression
    if not isinstance(inner, cst.Call) or not isinstance(inner.func, cst.Name):
        return None
    params = _plain_params(function)
    if not params or len(params) != 1 or any(arg.keyword for arg in inner.args):
        return None
    if _plain_names(inner.args) != params or inner.func.value in params:
        return None
    return inner.func.value


def _tuple_name(function):
    params = _plain_params(function)
    if not params or len(params) < _PAIR or not isinstance(function.body, cst.Tuple):
        return None
    if _plain_names(function.body.elements) != params:
        return None
    return f'create_{"_".join(params)}_tuple'


def _entry_name(call_path, function):
    params = _plain_params(function)
    outer = call_path.parent and call_path.parent.parent
    if not params or len(params) != 1 or not outer:
        return None
    wrapper = raw(outer)
    if not isinstance(wrapper, cst.Call) or not isinstance(wrapper.func, cst.Name):
        return None
    if wrapper.func.value != 'dict' or raw(call_path).func.value != 'map':
        return None
    if not isinstance(function.body, cst.Tuple) or len(function.body.elements) != _PAIR:
        return None
    return 'create_entry'


def mechanical_name(call_path, function):
    if negated(raw(call_path), function):
        return 'filterfalse'
    if not isinstance(raw(call_path).func, cst.Name):
        return None
    return _tuple_name(function) or _entry_name(call_path, function)
