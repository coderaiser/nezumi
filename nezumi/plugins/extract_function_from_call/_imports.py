import libcst as cst
from splin.babel._draft import Draft, unwrap
from splin.babel._table import Table

from nezumi.plugins._code import ancestors, code_of

FILTERFALSE = 'filterfalse'
IMPORT = f'from itertools import {FILTERFALSE}'


def _is_head(statement):
    """A docstring or an import."""
    if not isinstance(statement, cst.SimpleStatementLine):
        return False
    small = statement.body[0]
    if isinstance(small, cst.Import | cst.ImportFrom):
        return True
    return isinstance(small, cst.Expr) and isinstance(small.value, cst.SimpleString)


def add_filterfalse(path):
    *_, module = ancestors(path)
    body = module.node.body
    statements = [unwrap(item) for item in body]
    if any(code_of(item).strip() == IMPORT for item in statements):
        return
    index = 0
    while index < len(statements) and _is_head(statements[index]):
        index += 1
    following = body[index]
    if not following.leading_lines:
        following.leading_lines = [cst.EmptyLine(indent=False)]
    added = Draft(cst.parse_statement(IMPORT), Table(None))
    module.node.body = [*body[:index], added, *body[index:]]
