"""The part the two lambda rules have in common."""

import libcst as cst
from splin import operator
from splin.babel import table_of
from splin.babel._draft import Draft
from splin.babel._path import NodePath
from splin.babel._table import Table
from splin.operator import replace_with

from nezumi.plugins._code import (
    ancestors,
    code_of,
    is_already_defined,
    movable_before,
    parenthesized,
    raw,
)


def path_of(node, parent):
    return NodePath(Draft(node, table_of(parent.node)), parent)


def name_of(path, options):
    return options.get('names', {}).get(code_of(raw(path)))


def is_outer_first(path, options):
    """A lambda inside of a lambda that is moved waits for the next round."""
    if not options.get('is_fix'):
        return False
    names = options['names']
    return any(
        isinstance(raw(current), cst.Lambda) and code_of(raw(current)) in names
        for current in ancestors(path.parent)
    )


def _definition(name, function):
    body = cst.SimpleStatementLine([cst.Return(parenthesized(function.body))])
    return cst.FunctionDef(cst.Name(name), function.params, cst.IndentedBlock([body]))


def extract_function(path, name):
    function = raw(path)
    statement = movable_before(path.parent, function)
    definition = _definition(name, function)
    replace_with(path, Draft(cst.Name(name), Table(None)))
    if not is_already_defined(statement, code_of(definition)):
        operator.insert_before(statement, Draft(definition, Table(None)))
