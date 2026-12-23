import libcst as cst

from nezumi.plugins._code import code_of, context_of, movable_before, raw
from nezumi.plugins._lambda import extract_function, is_outer_first, name_of, path_of
from nezumi.plugins.extract_function_from_type_checker.prompt import build_prompt

_VALUES = (cst.Name, cst.Attribute, cst.Subscript)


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
        'prompt': lambda avoid: build_prompt(style, context, source, avoid),
    }


def fix(path, options):
    name = name_of(path, options)
    if name:
        extract_function(path, name, options)


def _lambdas(call):
    if not isinstance(call.func, cst.Name) or call.func.value != 'createTypeChecker':
        return
    if not call.args or not isinstance(call.args[0].value, cst.List):
        return
    for element in call.args[0].value.elements:
        if isinstance(element.value, cst.List | cst.Tuple):
            for item in element.value.elements:
                if isinstance(item.value, cst.Lambda):
                    yield item.value
