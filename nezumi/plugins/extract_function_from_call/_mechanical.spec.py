from splin import splin
from tapify import test

from nezumi.plugins import PLUGIN

NAME = 'nezumi: mechanical'


def _names(source):
    _, places = splin(source, fix=False, plugins=[PLUGIN])
    return [
        place.message['mechanical']  # ty: ignore[invalid-argument-type]
        for place in places
    ]


def _all(t, sources, expected):
    t.deep_equal([_names(source) for source in sources], [[expected]] * len(sources))


@test(f'{NAME}: not a negation')
def _(t):
    _all(
        t,
        [
            'map(lambda a: not f(a), x)\n',
            'filter(lambda a: -f(a), x)\n',
            'filter(lambda a: not a, x)\n',
            'filter(lambda a: not o.f(a), x)\n',
            'filter(lambda a, b: not f(a, b), x)\n',
            'filter(lambda a: not f(key=a), x)\n',
            'filter(lambda a: not f(*a), x)\n',
            'filter(lambda a: not f(b), x)\n',
            'filter(lambda a: not f(1), x)\n',
            'filter(lambda a: not a(a), x)\n',
            'filter(lambda *a: not f(a), x)\n',
            'filter(lambda a, /: not f(a), x)\n',
        ],
        None,
    )
    t.end()


@test(f'{NAME}: not a tuple')
def _(t):
    _all(
        t,
        [
            'map(lambda a: (a,), x)\n',
            'map(lambda a, b: (b, a), x, y)\n',
            'map(lambda a, b: [a, b], x, y)\n',
            'map(lambda *, a, b: (a, b), x, y)\n',
            'x.sort(key=lambda a, b: (a, b))\n',
        ],
        None,
    )
    t.end()


@test(f'{NAME}: not an entry')
def _(t):
    _all(
        t,
        [
            'map(lambda a: (a.b, a), x)\n',
            'list(map(lambda a: (a.b, a), x))\n',
            'o.dict(map(lambda a: (a.b, a), x))\n',
            'dict(filter(lambda a: (a.b, a), x))\n',
            'dict(map(lambda a: (a.b, a, 1), x))\n',
            'dict(map(lambda a: [a.b, a], x))\n',
        ],
        None,
    )
    t.end()


@test(f'{NAME}: found')
def _(t):
    result = [
        _names('filter(lambda a: not f(a), x)\n'),
        _names('map(lambda id, pid: (id, pid), x, y)\n'),
        _names('dict(map(lambda a: (a.b, a), x))\n'),
    ]
    expected = [['filterfalse'], ['create_id_pid_tuple'], ['create_entry']]
    t.deep_equal(result, expected)
    t.end()
