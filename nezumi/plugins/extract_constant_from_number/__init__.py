import libcst as cst
from splin.babel._draft import Draft
from splin.babel._table import Table
from splin.operator import createTypeChecker, replace_with

from nezumi.plugins._code import code_of, context_of, raw, statement_of
from nezumi.plugins._imports import add_constant
from nezumi.plugins._lambda import path_of
from nezumi.plugins.extract_constant_from_number._bound import bound_name
from nezumi.plugins.extract_constant_from_number.prompt import build_prompt

_OBVIOUS = (0, 1, 2)

_is_number = createTypeChecker(
    [
        '+: -> Integer',
        '+: -> Float',
        '-: -> !UnaryOperation',
        '-: operator -> !Minus',
        '+: expression -> Integer',
        '+: expression -> Float',
    ]
)


def traverse(*, push, options):
    def visit(path):
        number = _number(raw(path))
        if not number or options.get('is_test'):
            return
        if 'names' not in options or code_of(raw(path)) in options['names']:
            push(path_of(number, path))

    return {'Comparison': visit}


def report(path, options):
    source = code_of(raw(path.parent))
    if 'names' in options:
        return f"Magic number: move it to '{options['names'][source]}'"
    statement = statement_of(path.parent) or path.parent
    context = context_of(raw(statement))
    number = code_of(raw(path))
    return {
        'key': source,
        'style': 'constant',
        'mechanical': None,
        'simple': bound_name(raw(path.parent)),
        'prompt': lambda avoid: build_prompt(context, source, number, avoid),
    }


def fix(path, options):
    name = options.get('names', {}).get(code_of(raw(path.parent)))
    if not name:
        return
    number = code_of(raw(path))
    replace_with(path, Draft(cst.Name(name), Table(None)))
    add_constant(path.parent, f'{name} = {number}')


def _number(comparison):
    """The magic side of 'value > 18'."""
    if len(comparison.comparisons) != 1:
        return None
    sides = [comparison.left, comparison.comparisons[0].comparator]
    numbers = [side for side in sides if _is_number(side)]
    if len(numbers) != 1:
        return None
    number = numbers[0]
    literal = number.expression if isinstance(number, cst.UnaryOperation) else number
    return None if literal.evaluated_value in _OBVIOUS else number
