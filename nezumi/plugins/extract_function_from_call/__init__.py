import libcst as cst
from splin.babel._draft import Draft
from splin.babel._table import Table
from splin.operator import replace_with

from nezumi.plugins._code import code_of, context_of, movable_before, raw, statement_of
from nezumi.plugins._imports import FILTERFALSE, FILTERFALSE_IMPORT, add_import
from nezumi.plugins._lambda import extract_function, is_outer_first, name_of, path_of
from nezumi.plugins._locals import passed_locals
from nezumi.plugins.extract_function_from_call._mechanical import mechanical_name, negated
from nezumi.plugins.extract_function_from_call._simple import is_negation, simple_name
from nezumi.plugins.extract_function_from_call.prompt import build_prompt

_FIRST_ARGUMENT = ('map', 'filter')
_KEY_ARGUMENT = ('sorted', 'min', 'max', 'sort', 'groupby')
_MODULES = {'sub': 're', 'subn': 're', 'reduce': 'functools', 'groupby': 'itertools'}


def _method(call):
    func = call.func
    if isinstance(func, cst.Name):
        return None if _MODULES.get(func.value) == 're' else func.value
    if not isinstance(func, cst.Attribute):
        return None
    name = func.attr.value
    if name == 'sort':
        return name
    module = func.value
    is_module = isinstance(module, cst.Name) and module.value == _MODULES.get(name)
    return name if is_module else None


def _positional(call, index):
    found = call.args[index : index + 1]
    return [arg for arg in found if not arg.keyword and not arg.star]


def _key(call):
    return [arg for arg in call.args if arg.keyword and arg.keyword.value == 'key']


def _arguments(call, method):
    if method in (*_FIRST_ARGUMENT, 'reduce'):
        return _positional(call, 0)
    if method in ('sub', 'subn'):
        return _positional(call, 1)
    if method == 'groupby':
        return _key(call) or _positional(call, 1)
    return _key(call) if method in _KEY_ARGUMENT else []


def _lambda(call):
    found = _arguments(call, _method(call))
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
        'style': 'getter' if method in _KEY_ARGUMENT else 'function',
        'mechanical': mechanical_name(path.parent, function),
        'simple': simple_name(method, function),
        'banned': ('not', 'non') if is_negation(function) else (),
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
    if _is_key_of_local(call_path, function):
        return False
    negation = negated(raw(call_path), function)
    name = name_of(found, options)
    if 'names' not in options:
        return bool(negation or movable_before(call_path, function))
    if name == FILTERFALSE:
        return bool(negation)
    return bool(name and movable_before(call_path, function))


def _is_key_of_local(call_path, function):
    statement = movable_before(call_path, function)
    if not statement or _method(raw(call_path)) not in _KEY_ARGUMENT:
        return False
    return passed_locals(statement, function) != []
