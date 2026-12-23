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
    descendants,
    is_already_defined,
    movable_before,
    parenthesized,
    raw,
)
from nezumi.plugins._imports import PARTIAL, PARTIAL_IMPORT, add_at_top, add_import
from nezumi.plugins._locals import passed_locals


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


def _definition(name, function, passed):
    params = function.params
    added = [cst.Param(cst.Name(item)) for item in passed]
    if params.posonly_params:
        params = params.with_changes(posonly_params=[*added, *params.posonly_params])
    else:
        params = params.with_changes(params=[*added, *params.params])
    body = cst.SimpleStatementLine([cst.Return(parenthesized(function.body))])
    return cst.FunctionDef(cst.Name(name), params, cst.IndentedBlock([body]))


def _reference(name, passed):
    if not passed:
        return cst.Name(name)
    args = [cst.Arg(cst.Name(item)) for item in (name, *passed)]
    return cst.Call(cst.Name(PARTIAL), args)


def _is_free(path, name, line):
    """The name is not used, or it is the one of this import."""
    *_, module = ancestors(path)
    source = raw(module).code
    used = any(
        isinstance(node, cst.Name) and node.value == name for node in descendants(raw(module))
    )
    return not used or line in source.splitlines()


def _hoist(path, statement, name):
    """Put the 'def' under the imports, as ningen does."""
    function = raw(path)
    passed = passed_locals(statement, function)
    if passed is None or (passed and not _is_free(path, PARTIAL, PARTIAL_IMPORT)):
        return False
    if not add_at_top(path, _definition(name, function, passed)):
        return False
    if passed:
        add_import(path, PARTIAL_IMPORT)
    replace_with(path, Draft(_reference(name, passed), Table(None)))
    return True


def extract_function(path, name, options):
    """A test keeps the 'def' next to the place it is used."""
    function = raw(path)
    statement = movable_before(path.parent, function)
    if not options.get('is_test') and _hoist(path, statement, name):
        return
    definition = _definition(name, function, [])
    replace_with(path, Draft(cst.Name(name), Table(None)))
    if not is_already_defined(statement, code_of(definition)):
        operator.insert_before(statement, Draft(definition, Table(None)))
