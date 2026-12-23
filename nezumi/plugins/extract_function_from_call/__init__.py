import libcst as cst
from splin.babel._draft import Draft
from splin.babel._table import Table
from splin.operator import replace_with

from nezumi.plugins._code import code_of, context_of, movable_before, raw, statement_of
from nezumi.plugins._imports import FILTERFALSE, FILTERFALSE_IMPORT, add_import
from nezumi.plugins._lambda import extract_function, is_outer_first, name_of, path_of
from nezumi.plugins.extract_function_from_call._mechanical import mechanical_name, negated
from nezumi.plugins.extract_function_from_call.prompt import build_prompt

_FIRST_ARGUMENT = ('map', 'filter')
_KEY_ARGUMENT = ('sorted', 'min', 'max')
_KEY_METHODS = (*_KEY_ARGUMENT, 'sort')


def _method(call):
    if isinstance(call.func, cst.Name):
        return call.func.value
    if isinstance(call.func, cst.Attribute) and call.func.attr.value == 'sort':
        return 'sort'
    return None


def _lambda(call):
    method = _method(call)
    if method in _FIRST_ARGUMENT:
        found = [arg for arg in call.args[:1] if not arg.keyword and not arg.star]
    elif method in _KEY_METHODS:
        found = [arg for arg in call.args if arg.keyword and arg.keyword.value == 'key']
    else:
        return None
    if found and isinstance(found[0].value, cst.Lambda):
        return found[0].value
    return None


def traverse(*, push, options):
    def visit(path):
        function = _lambda(raw(path))
        if not function:
            return
        found = path_of(function, path)
        if _is_wanted(path, found, options) and not is_outer_first(found, options):
            push(found)

    return {'Call': visit}


def report(path, options):
    method = _method(raw(path.parent))
    if 'names' in options:
        name = name_of(path, options)
        prefix = f"Inline lambda passed to '{method}':"
        if name != FILTERFALSE:
            return f"{prefix} extract and name it '{name}'"
        callee = negated(raw(path.parent), raw(path))
        return f"{prefix} replace with '{FILTERFALSE}({callee}, ...)'"
    function = raw(path)
    source = code_of(function)
    statement = statement_of(path.parent) or path.parent
    context = context_of(raw(statement))
    return {
        'key': source,
        'style': 'getter' if method in _KEY_METHODS else 'function',
        'mechanical': mechanical_name(path.parent, function),
        'prompt': lambda avoid: build_prompt(method, context, source, avoid),
    }


def fix(path, options):
    name = name_of(path, options)
    if not name:
        return
    if name != FILTERFALSE:
        extract_function(path, name, options)
        return
    call = path.parent
    callee = negated(raw(call), raw(path))
    replace_with(path, Draft(cst.Name(callee), Table(None)))
    replace_with(path_of(raw(call).func, call), Draft(cst.Name(FILTERFALSE), Table(None)))
    add_import(call, FILTERFALSE_IMPORT)


def _is_wanted(call_path, found, options):
    function = raw(found)
    negation = negated(raw(call_path), function)
    name = name_of(found, options)
    if 'names' not in options:
        return bool(negation or movable_before(call_path, function))
    if name == FILTERFALSE:
        return bool(negation)
    return bool(name and movable_before(call_path, function))
