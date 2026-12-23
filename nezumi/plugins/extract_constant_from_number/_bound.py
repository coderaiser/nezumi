import re

import libcst as cst

_CAMEL = re.compile(r'(?<=[a-z0-9])(?=[A-Z])')
_BOUNDS = {
    cst.GreaterThan: 'MAX',
    cst.LessThanEqual: 'MAX',
    cst.LessThan: 'MIN',
    cst.GreaterThanEqual: 'MIN',
}
_MIRRORED = {
    cst.GreaterThan: cst.LessThan,
    cst.LessThan: cst.GreaterThan,
    cst.GreaterThanEqual: cst.LessThanEqual,
    cst.LessThanEqual: cst.GreaterThanEqual,
}
_COUNTERS = frozenset(('RETRIES', 'ATTEMPTS'))
_GENERIC = frozenset(
    (
        'ARGS',
        'COUNT',
        'DATA',
        'FOUND',
        'INDEX',
        'ITEM',
        'ITEMS',
        'KEY',
        'LENGTH',
        'LINES',
        'NAME',
        'NUM',
        'NUMBER',
        'OBJ',
        'OUT',
        'RES',
        'RESULT',
        'RET',
        'SIZE',
        'TOTAL',
        'VAL',
        'VALUE',
        'VALUES',
    )
)
_SINGULAR_ENDINGS = ('SS', 'US', 'IS')


def bound_name(comparison):
    target = comparison.comparisons[0]
    operator = type(target.operator)
    subject = comparison.left
    if isinstance(subject, cst.Integer | cst.Float | cst.UnaryOperation):
        subject = target.comparator
        operator = _MIRRORED.get(operator)
    bound = _BOUNDS.get(operator)
    words = bound and _words_of(subject)
    if not words:
        return None
    if words[-1] in _COUNTERS:
        bound = 'MAX'
    return '_'.join(words if words[0] in ('MAX', 'MIN') else (bound, *words))


def _words_of(subject):
    if isinstance(subject, cst.Call):
        return _length_of(subject)
    if isinstance(subject, cst.Attribute):
        subject = subject.attr
    if not isinstance(subject, cst.Name):
        return None
    words = _CAMEL.sub('_', subject.value).upper().strip('_').split('_')
    is_generic = len(words) == 1 and (words[0] in _GENERIC or len(words[0]) == 1)
    return None if is_generic else words


def _length_of(call):
    is_len = isinstance(call.func, cst.Name) and call.func.value == 'len'
    words = is_len and len(call.args) == 1 and _words_of(call.args[0].value)
    if not words:
        return None
    last = words[-1]
    is_plural = last.endswith('S') and not last.endswith(_SINGULAR_ENDINGS)
    return words if is_plural else [*words, 'LENGTH']
