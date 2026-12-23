import libcst as cst
from tapify import test

from nezumi.plugins.extract_function_from_call._simple import is_negation, simple_name

NAME = 'nezumi: simple'


def _names(method, sources):
    return [simple_name(method, cst.parse_expression(source)) for source in sources]


@test(f'{NAME}: predicates')
def _(t):
    sources = [
        'lambda x: x > 0',
        'lambda x: x < 0',
        'lambda x: x % 2 == 0',
        'lambda item: item is not None',
        'lambda item: item is None',
        'lambda node: node.parent is None',
        'lambda s: s.isdigit()',
        'lambda s: s.is_file()',
    ]
    expected = [
        'is_positive',
        'is_negative',
        'is_even',
        'is_not_none',
        'is_none',
        'has_no_parent',
        'is_digit',
        'is_file',
    ]
    result = _names('filter', sources)
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: transforms')
def _(t):
    sources = [
        'lambda user: user.email',
        'lambda x: x * 2',
        'lambda x: x ** 2',
        'lambda row: int(row)',
        'lambda name: name.strip()',
        'lambda path: path.read_text()',
    ]
    expected = ['get_email', 'double', 'square', 'to_int', 'strip_name', 'read_text']
    result = _names('map', sources)
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: keys')
def _(t):
    sources = ['lambda u: u.age', 'lambda w: len(w)', 'lambda name: name.lower()']
    expected = ['get_age', 'get_length', 'get_lower']
    result = _names('sort', sources)
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: the model names the rest')
def _(t):
    sources = [
        'lambda a, b: a.b',
        'lambda x: y.c',
        'lambda x: x > 1',
        'lambda x: y > 0',
        'lambda x: x.m(1)',
        'lambda x: f(x)',
        'lambda x: x.lower()',
        'lambda x: x * 3',
        'lambda x: x + 1',
        'lambda x: x.a.b',
        'lambda x: x == 0',
    ]
    result = _names('map', sources)
    t.deep_equal(result, [None] * len(sources))
    t.end()


@test(f'{NAME}: no predicate from a value, no value from a predicate')
def _(t):
    result = [
        *_names('filter', ['lambda u: u.owner', 'lambda x: x * 2']),
        *_names('sort', ['lambda x: x > 0']),
        *_names('reduce', ['lambda x: x.a']),
    ]
    t.deep_equal(result, [None] * 4)
    t.end()


@test(f'{NAME}: negation')
def _(t):
    sources = ['lambda x: not x.a', 'lambda x: x.a', 'lambda x: -x']
    result = [is_negation(cst.parse_expression(source)) for source in sources]
    expected = [True, False, False]
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: a type check and a membership in a constant')
def _(t):
    sources = [
        'lambda node: isinstance(node, Call)',
        'lambda item: isinstance(item.value, cst.SimpleString)',
        'lambda path: path.node.name in BUILTINS',
        'lambda word: word in ALLOWED',
    ]
    result = _names('filter', sources)
    expected = ['is_call', 'is_simple_string', 'is_builtin', 'is_allowed']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: no name: another subject, several types, not a constant')
def _(t):
    sources = [
        'lambda node: isinstance(other, Call)',
        'lambda node: isinstance(node, (Call, Name))',
        'lambda node: issubclass(node, Call)',
        'lambda node: node not in SEEN',
        'lambda node: node in seen',
        'lambda node: other.name in SEEN',
        'lambda node: 0 < node < LIMIT',
    ]
    result = _names('filter', sources)
    t.deep_equal(result, [None] * len(sources))
    t.end()


@test(f'{NAME}: reduce: a sum and a product of two parameters')
def _(t):
    sources = [
        'lambda a, b: a + b',
        'lambda a, b: a * b',
        'lambda a, b: a - b',
        'lambda a, b: a + 1',
    ]
    result = _names('reduce', sources)
    expected = ['add', 'multiply', None, None]
    t.deep_equal(result, expected)
    t.end()
