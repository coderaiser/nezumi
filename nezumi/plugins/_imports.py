import itertools

import libcst as cst
from splin.babel._draft import Draft, unwrap
from splin.babel._table import Table

from nezumi.plugins._code import ancestors, code_of, raw

FILTERFALSE = 'filterfalse'
FILTERFALSE_IMPORT = f'from itertools import {FILTERFALSE}'
PARTIAL = 'partial'
PARTIAL_IMPORT = f'from functools import {PARTIAL}'
_IMPORTS = cst.Import | cst.ImportFrom | cst.LazyImport | cst.LazyImportFrom


def _is_head(statement):
    """A docstring or an import."""
    if not isinstance(statement, cst.SimpleStatementLine):
        return False
    small = statement.body[0]
    if isinstance(small, _IMPORTS):
        return True
    return isinstance(small, cst.Expr) and isinstance(small.value, cst.SimpleString)


def _is_literal(node):
    if isinstance(node, cst.UnaryOperation):
        node = node.expression
    if isinstance(node, cst.Call):
        return code_of(node.func) == 're.compile'
    return isinstance(node, cst.Integer | cst.Float | cst.SimpleString)


def _is_constant(statement):
    if not isinstance(statement, cst.SimpleStatementLine) or len(statement.body) != 1:
        return False
    small = statement.body[0]
    if not isinstance(small, cst.Assign):
        return False
    target = small.targets[0].target
    return isinstance(target, cst.Name) and target.value.isupper() and _is_literal(small.value)


def _blank(count):
    return [cst.EmptyLine(indent=False) for _ in range(count)]


def _head_length(statements):
    index = 0
    while index < len(statements) and _is_head(statements[index]):
        index += 1
    return index


def _module_of(path):
    *_, module = ancestors(path)
    originals = {id(item) for item in raw(module).body}
    body = module.node.body
    return module, body, [unwrap(item) for item in body], originals


def head_of(module):
    """The docstring and the imports, as code."""
    found = itertools.takewhile(_is_head, map(unwrap, module.body))
    return [code_of(statement).strip() for statement in found]


def add_import(path, line):
    module, body, statements, originals = _module_of(path)
    if any(code_of(item).strip() == line for item in statements):
        return
    index = _head_length(statements)
    following = statements[index]
    if id(following) not in originals:
        body[index] = Draft(following.with_changes(leading_lines=_blank(2)), Table(None))
    elif not following.leading_lines:
        body[index].leading_lines = _blank(1)
    added = Draft(cst.parse_statement(line), Table(None))
    module.node.body = [*body[:index], added, *body[index:]]


def _comments(statement):
    lines = list(statement.leading_lines)
    while lines and not lines[0].comment:
        lines.pop(0)
    return lines


def add_at_top(path, definition):
    """Under the imports and the definitions added before. False when the name is in use."""
    module, body, statements, originals = _module_of(path)
    name = definition.name.value
    same = [
        item for item in statements if isinstance(item, cst.FunctionDef) and item.name.value == name
    ]
    if same:
        return code_of(same[0]) == code_of(definition)
    index = _head_length(statements)
    while index < len(statements) and id(statements[index]) not in originals:
        index += 1
    added = definition.with_changes(leading_lines=_blank(2) if index else [])
    body[index].leading_lines = [*_blank(2), *_comments(statements[index])]
    module.node.body = [*body[:index], Draft(added, Table(None)), *body[index:]]
    return True


def add_constant(path, line):
    """Under the imports and the constants added before."""
    module, body, statements, _originals = _module_of(path)
    if any(code_of(item).strip() == line for item in statements):
        return
    index = _head_length(statements)
    while index < len(statements) and _is_constant(statements[index]):
        index += 1
    is_grouped = index and _is_constant(statements[index - 1])
    added = cst.ensure_type(cst.parse_statement(line), cst.SimpleStatementLine)
    if index and not is_grouped:
        added = added.with_changes(leading_lines=_blank(1))
    following = statements[index]
    if not following.leading_lines:
        body[index] = Draft(following.with_changes(leading_lines=_blank(1)), Table(None))
    module.node.body = [*body[:index], Draft(added, Table(None)), *body[index:]]
