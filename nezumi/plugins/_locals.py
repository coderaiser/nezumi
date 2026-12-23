"""The local names a 'def' at the top of a module gets as parameters."""

import itertools

import libcst as cst

from nezumi.plugins._code import ancestors, descendants, lambda_reads, parameters, raw

_NESTED = (cst.FunctionDef, cst.ClassDef, cst.Lambda)


def _targets(node):
    if isinstance(node, cst.Name):
        return [node]
    if isinstance(node, cst.Tuple | cst.List):
        return [*_targets(element.value) for element in node.elements]
    return []


def _root_of(node):
    while isinstance(node, cst.Attribute):
        node = node.value
    return node


def _bound_names(node):
    """The names this one node binds."""
    if isinstance(node, cst.AssignTarget | cst.AnnAssign | cst.AugAssign | cst.NamedExpr | cst.For):
        return _targets(node.target)
    if isinstance(node, cst.AsName):
        return _targets(node.name)
    if isinstance(node, cst.ImportAlias):
        return [] if node.asname else [_root_of(node.name)]
    if isinstance(node, cst.MatchAs | cst.MatchStar | cst.FunctionDef | cst.ClassDef):
        return [node.name] if node.name else []
    if isinstance(node, cst.MatchMapping):
        return [node.rest] if node.rest else []
    return []


class _Bindings(cst.CSTVisitor):
    """The bindings of one scope, a nested scope binds only its own name."""

    def __init__(self, scope):
        super().__init__()
        self.scope = scope
        self.found = []

    def on_visit(self, node):
        self.found += _bound_names(node)
        return node is self.scope or not isinstance(node, _NESTED)


def _bindings(node):
    visitor = _Bindings(node)
    node.visit(visitor)
    return visitor.found


def _local_bindings(function):
    body = _bindings(function.body)
    return [*(param.name for param in parameters(function)), *body]


def _headers(node):
    if isinstance(node, cst.For):
        return _targets(node.target)
    if isinstance(node, cst.With):
        return [name for item in node.items if item.asname for name in _targets(item.asname.name)]
    if isinstance(node, cst.FunctionDef):
        return [param.name for param in parameters(node)]
    return []


def _above(current):
    """The bindings that ran for sure: lines, definitions and 'with' above in the block."""
    above = itertools.takewhile(lambda item: item is not raw(current), raw(current.parent).body)
    for item in above:
        if isinstance(item, cst.ClassDef | cst.FunctionDef):
            yield item.name
        elif isinstance(item, cst.SimpleStatementLine | cst.With):
            yield from _bindings(item)


def _bound_before(statement):
    for current in ancestors(statement):
        if current is not statement:
            yield from _headers(raw(current))
        parent = current.parent
        if parent and isinstance(raw(parent), cst.Module | cst.IndentedBlock):
            yield from _above(current)


def _declared(functions, kind):
    found = [*descendants(function) for function in functions]
    return {item.name.value for node in found if isinstance(node, kind) for item in node.names}


def passed_locals(statement, function):
    """None when a local has another value later, then the 'def' has to be a closure."""
    functions = [
        raw(current)
        for current in ancestors(statement.parent)
        if isinstance(raw(current), cst.FunctionDef)
    ]
    local = {}
    for scope in functions:
        for name in _local_bindings(scope):
            local.setdefault(name.value, set()).add(id(name))
    shared = _declared(functions, cst.Global)
    needed = [name for name in lambda_reads(function) if name in local and name not in shared]
    if not needed:
        return []
    before = {id(name) for name in _bound_before(statement)}
    changed = _declared(functions, cst.Nonlocal)
    if any(name in changed or not local[name] <= before for name in needed):
        return None
    return needed
