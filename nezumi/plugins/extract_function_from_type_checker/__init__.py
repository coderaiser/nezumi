import libcst as cst
from splin.operator import createTypeChecker

from nezumi.plugins._code import code_of, context_of, movable_before, parameters, raw
from nezumi.plugins._lambda import extract_function, is_outer_first, name_of, path_of
from nezumi.plugins.extract_function_from_call._simple import predicate_name
from nezumi.plugins.extract_function_from_type_checker.prompt import build_prompt

_VALUES = (cst.Name, cst.Attribute, cst.Subscript)

_is_type_checker = createTypeChecker(
    [
        ('-: func -> !Name',),
        ('-: func.value', '!=', 'createTypeChecker'),
        ('-: args.length', '=', 0),
        ('+: args.0.value -> List',),
    ]
)


def traverse(*, push, options):
    def visit(path):
        for function in _lambdas(raw(path)):
            found = path_of(function, path)
            if not movable_before(path, function) or is_outer_first(found, options):
                continue
            if 'names' not in options or name_of(found, options):
                push(found)

    return {'Call': visit}


def report(path, options):
    if 'names' in options:
        name = name_of(path, options)
        return f"Inline lambda passed to 'createTypeChecker': extract and name it '{name}'"
    function = raw(path)
    source = code_of(function)
    context = context_of(raw(movable_before(path.parent, function)))
    style = 'getter' if isinstance(function.body, _VALUES) else 'function'
    return {
        'key': source,
        'style': style,
        'mechanical': None,
        'simple': predicate_name(function),
        'fallback': _fallback(function),
        'prompt': lambda avoid: build_prompt(style, context, source, avoid),
    }


def fix(path, options):
    name = name_of(path, options)
    if name:
        extract_function(path, name, options)


def _fallback(function):
    body = function.body
    names = [param.name.value for param in parameters(function)]
    if not isinstance(body, cst.Name) or body.value not in names:
        return None
    others = [item.strip('_') for item in names if item != body.value and item.strip('_')]
    return f'get_{others[0]}_{body.value}' if others else None


def _lambdas(call):
    if not _is_type_checker(call):
        return
    for element in call.args[0].value.elements:
        if isinstance(element.value, cst.List | cst.Tuple):
            for item in element.value.elements:
                if isinstance(item.value, cst.Lambda):
                    yield item.value
