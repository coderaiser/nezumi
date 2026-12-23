"""An expression moves before its statement only when it runs there once and every time."""

import libcst as cst

from nezumi.plugins._code import ancestors, descendants, is_in_class, raw, statement_of

_LATER = (cst.Lambda, cst.ListComp, cst.SetComp, cst.DictComp, cst.GeneratorExp)
_SMALL = (cst.Expr, cst.Assign, cst.AnnAssign, cst.AugAssign, cst.Return, cst.Raise)


def _is_skipped(node, child):
    if isinstance(node, _LATER):
        return True
    if isinstance(node, cst.IfExp):
        return child is not node.test
    if isinstance(node, cst.BooleanOperation):
        return child is not node.left
    if isinstance(node, cst.Comparison):
        return child is not node.left and child is not node.comparisons[0]
    return False


def statement_to_split(path):
    child = raw(path)
    for current in ancestors(path.parent):
        if _is_skipped(raw(current), child):
            return None
        child = raw(current)
    statement = statement_of(path)
    if not statement or is_in_class(statement):
        return None
    line = raw(statement)
    if not isinstance(line, cst.SimpleStatementLine) or len(line.body) != 1:
        return None
    is_walrus = any(isinstance(node, cst.NamedExpr) for node in descendants(line))
    if is_walrus or not isinstance(line.body[0], _SMALL):
        return None
    return statement
