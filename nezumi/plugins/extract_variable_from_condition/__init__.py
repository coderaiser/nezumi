import libcst as cst
from splin.babel._draft import Draft
from splin.babel._table import Table
from splin.operator import replace_with

from nezumi.plugins._code import (
    code_of,
    context_of,
    descendants,
    is_in_class,
    parenthesized,
    raw,
)
from nezumi.plugins._insert import insert_above
from nezumi.plugins._lambda import name_of, path_of
from nezumi.plugins.extract_variable_from_condition.prompt import build_prompt

_MIN_OPERANDS = 3


def traverse(*, push, options):
    def visit(path):
        if not options.get('conditions') or not _is_wanted(path):
            return
        found = path_of(raw(path).test, path)
        if 'names' not in options or name_of(found, options):
            push(found)

    return {'If': visit}


def report(path, options):
    if 'names' in options:
        return f"Long condition: extract and name it '{name_of(path, options)}'"
    source = code_of(raw(path))
    context = context_of(raw(path.parent))
    return {
        'key': source,
        'style': 'predicate',
        'mechanical': None,
        'prompt': lambda avoid: build_prompt(context, source, avoid),
    }


def fix(path, options):
    name = name_of(path, options)
    if not name:
        return
    statement = path.parent
    assign = cst.Assign([cst.AssignTarget(cst.Name(name))], parenthesized(raw(path)))
    replace_with(path, Draft(cst.Name(name), Table(None)))
    insert_above(statement, Draft(cst.SimpleStatementLine([assign]), Table(None)))


def _operands(node):
    if not isinstance(node, cst.BooleanOperation):
        return 1
    return _operands(node.left) + _operands(node.right)


def _is_wanted(path):
    """The condition of an 'elif' cannot have a line above it."""
    test = raw(path).test
    if not isinstance(raw(path.parent), cst.Module | cst.IndentedBlock) or is_in_class(path):
        return False
    if any(isinstance(node, cst.NamedExpr) for node in descendants(test)):
        return False
    return _operands(test) >= _MIN_OPERANDS
