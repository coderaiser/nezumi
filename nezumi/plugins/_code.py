"""Helpers for the parts of libcst that splin does not wrap."""

import itertools

import libcst as cst
from splin.babel._draft import unwrap

_MODULE = cst.Module(body=[])
_COMPREHENSIONS = (cst.ListComp, cst.SetComp, cst.DictComp, cst.GeneratorExp)
_SCOPES = cst.FunctionDef | cst.ClassDef
_PROMPT_LIMIT = 1000


class _Collect(cst.CSTVisitor):
    def __init__(self):
        super().__init__()
        self.found = []

    def on_visit(self, node):
        self.found.append(node)
        return True


def descendants(node):
    collect = _Collect()
    node.visit(collect)
    return collect.found


def raw(path):
    return unwrap(path.node)


def code_of(node):
    """The code of an expression or a statement, without the outer parentheses and comments."""
    if isinstance(node, cst.BaseExpression):
        node = node.with_changes(lpar=[], rpar=[])
    if isinstance(node, cst.BaseStatement):
        node = node.with_changes(leading_lines=[])
    return _MODULE.code_for_node(node)


def context_of(node):
    return code_of(node)[:_PROMPT_LIMIT]


def parenthesized(node):
    """A line break is not permitted outside of the parentheses it was in."""
    if node.lpar or '\n' not in code_of(node):
        return node
    return node.with_changes(lpar=[cst.LeftParen()], rpar=[cst.RightParen()])


def parameters(function):
    params = function.params
    stars = [params.star_arg, params.star_kwarg]
    found = [*params.posonly_params, *params.params, *params.kwonly_params]
    return [*found, *(item for item in stars if isinstance(item, cst.Param))]


def _read_names(node):
    found = descendants(node)
    labels = {id(item.attr) for item in found if isinstance(item, cst.Attribute)}
    labels |= {id(item.keyword) for item in found if isinstance(item, cst.Arg)}
    return {item.value for item in found if isinstance(item, cst.Name) and id(item) not in labels}


def _bound_by(node):
    """The names a 'def' placed outside of the node cannot see."""
    if isinstance(node, cst.Lambda):
        return {param.name.value for param in parameters(node)}
    if not isinstance(node, _COMPREHENSIONS):
        return set()
    found = set()
    loop = node.for_in
    while loop:
        found |= _read_names(loop.target)
        loop = loop.inner_for_in
    return found


def lambda_reads(function):
    """The names the body takes from outside, in the order of the code."""
    found = descendants(function.body)
    read = _read_names(function.body) - _bound_by(function)
    names = [node.value for node in found if isinstance(node, cst.Name) and node.value in read]
    return list(dict.fromkeys(names))


def ancestors(path):
    """The path and every path above it."""
    while path:
        yield path
        path = path.parent


def statement_of(path):
    """The nearest statement of a block, None when a one line body hides it."""
    current = path
    while not isinstance(raw(current.parent), cst.Module | cst.IndentedBlock):
        parent = raw(current.parent)
        if isinstance(parent, cst.SimpleStatementSuite) and isinstance(
            raw(current.parent.parent), _SCOPES
        ):
            return None
        current = current.parent
    return current


def is_in_class(statement):
    for current in ancestors(statement.parent):
        if isinstance(raw(current), _SCOPES):
            return isinstance(raw(current), cst.ClassDef)
    return False


def movable_before(path, function):
    """The statement a 'def' made from the lambda can be placed before."""
    if any(param.default for param in parameters(function)):
        return None
    if any(isinstance(node, cst.Yield) for node in descendants(function)):
        return None
    used = _read_names(function.body) - _bound_by(function)
    if any(used & _bound_by(raw(current)) for current in ancestors(path)):
        return None
    statement = statement_of(path)
    if not statement or is_in_class(statement):
        return None
    return statement


def _is_before(statement, code):
    """A statement above this one, in the same block, has this code."""
    body = statement.parent.node.body
    above = itertools.takewhile(lambda item: item != statement.node, body)
    return any(code_of(unwrap(item)) == code for item in above)


def is_already_defined(statement, code):
    """The blocks of the same scope have this code above the statement."""
    current = statement
    while not isinstance(raw(current), (_SCOPES, cst.Module)):
        is_in_block = isinstance(raw(current.parent), cst.Module | cst.IndentedBlock)
        if is_in_block and _is_before(current, code):
            return True
        current = current.parent
    return False
