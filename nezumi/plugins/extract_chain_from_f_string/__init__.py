import libcst as cst
from splin.babel._draft import Draft
from splin.babel._table import Table
from splin.operator import replace_with

from nezumi.plugins._code import code_of, context_of, parenthesized, raw
from nezumi.plugins._lambda import name_of, path_of
from nezumi.plugins.extract_chain_from_f_string._evaluation import statement_to_split
from nezumi.plugins.extract_chain_from_f_string._normalized import normalized_name
from nezumi.plugins.extract_chain_from_f_string.prompt import build_prompt

_MIN_DEPTH = 2


def traverse(*, push, options):
    def visit(path):
        chain = _chain(raw(path))
        if not chain or not statement_to_split(path):
            return
        found = path_of(chain, path)
        if 'names' not in options or name_of(found, options):
            push(found)

    return {'FormattedString': visit}


def report(path, options):
    if 'names' in options:
        return f"Inline chain in f-string: extract and name it '{name_of(path, options)}'"
    source = code_of(raw(path))
    context = context_of(raw(statement_to_split(path.parent)))
    return {
        'key': source,
        'style': 'variable',
        'mechanical': None,
        'simple': normalized_name(raw(path)),
        'prompt': lambda avoid: build_prompt(context, source, avoid),
    }


def fix(path, options):
    name = name_of(path, options)
    if not name:
        return
    statement = statement_to_split(path.parent)
    target = cst.AssignTarget(cst.Name(name))
    assign = cst.Assign([target], parenthesized(raw(path)))
    line = Draft(cst.SimpleStatementLine([assign]), Table(None))
    replace_with(path, Draft(cst.Name(name), Table(None)))
    _insert_above(statement, line)


def _depth(node):
    depth = 0
    while isinstance(node, cst.Call) and isinstance(node.func, cst.Attribute):
        depth += 1
        node = node.func.value
    return depth


def _chain(string):
    found = [part for part in string.parts if isinstance(part, cst.FormattedStringExpression)]
    if len(found) != 1:
        return None
    part = found[0]
    spec = part.format_spec or ()
    if part.equal or any(isinstance(item, cst.FormattedStringExpression) for item in spec):
        return None
    return part.expression if _depth(part.expression) >= _MIN_DEPTH else None


def _insert_above(statement, line):
    """The comments and blank lines go above the new line."""
    holder = statement.parent.node
    body = holder.body
    index = body.index(statement.node)
    line.leading_lines = statement.node.leading_lines
    statement.node.leading_lines = []
    holder.body = [*body[:index], line, *body[index:]]
