from tapify import test

from nezumi import nezumi

NAME = 'nezumi: top'


def _fix(source, name='get_position', **options):
    code, _ = nezumi(source, fix=True, generate=lambda prompt, attempt: name, **options)
    return code


@test(f'{NAME}: under the imports, the locals are parameters')
def _(t):
    source = (
        'import os\n\n\n'
        'def run(table, found):\n    return sorted(found, key=lambda item: table.at(item))\n'
    )
    expected = (
        'import os\nfrom functools import partial\n\n\n'
        'def get_position(table, item):\n    return table.at(item)\n\n\n'
        'def run(table, found):\n    return sorted(found, key=partial(get_position, table))\n'
    )
    result = _fix(source)
    t.equal(result, expected)
    t.end()


@test(f'{NAME}: no imports')
def _(t):
    source = 'def run(a):\n    b = a.c\n    return sorted(a, key=lambda x: b[x])\n'
    expected = (
        'from functools import partial\n\n\n'
        'def get_position(b, x):\n    return b[x]\n\n\n'
        'def run(a):\n    b = a.c\n    return sorted(a, key=partial(get_position, b))\n'
    )
    result = _fix(source)
    t.equal(result, expected)
    t.end()


@test(f'{NAME}: a test file keeps the def next to the place')
def _(t):
    source = 'def run(a):\n    return sorted(a, key=lambda x: a[x])\n'
    code = _fix(source, is_test=True)
    t.ok('    def get_position(x):\n        return a[x]\n' in code)
    t.end()


def _is_local(source):
    return '\n    def get_position(x):' in _fix(source)


@test(f'{NAME}: a local that changes later stays a closure')
def _(t):
    sources = [
        'def f(a):\n    b = sorted(a, key=lambda x: a[x])\n    a = None\n',
        'def f(a):\n    b = sorted(a, key=lambda x: c[x])\n    c = 1\n',
        'def f(a):\n    if a:\n        c = 1\n    b = sorted(a, key=lambda x: c[x])\n',
        'def f(a):\n    b = sorted(a, key=lambda x: b[x])\n',
        ('def f(a):\n    def g():\n        nonlocal a\n\n    b = sorted(a, key=lambda x: a[x])\n'),
        'partial = 1\n\n\ndef f(a):\n    b = sorted(a, key=lambda x: a[x])\n',
    ]
    t.deep_equal([_is_local(source) for source in sources], [True] * len(sources))
    t.end()


@test(f'{NAME}: names bound by the headers around are parameters')
def _(t):
    source = (
        'def f(rows):\n    for row in rows:\n        with open(row) as file:\n'
        '            import os.path\n\n'
        '            sorted(row, key=lambda x: os.path.join(file.name, row, x))\n'
    )
    t.ok('partial(get_position, os, file, row)' in _fix(source))
    t.end()


@test(f'{NAME}: the same def is used once')
def _(t):
    source = (
        'def f(a):\n    return sorted(a, key=lambda x: x.b)\n\n\n'
        'def g(a):\n    return min(a, key=lambda x: x.b)\n'
    )
    result = _fix(source).count('def get_position')
    t.equal(result, 1)
    t.end()


@test(f'{NAME}: an import that comes after the def')
def _(t):
    source = 'a = sorted(b, key=lambda x: x.c)\nd = filter(lambda e: not f(e), b)\n'
    t.ok(_fix(source).startswith('from itertools import filterfalse\n\n\ndef get_position'))
    t.end()


@test(f'{NAME}: key: a noun gets the get_ prefix')
def _(t):
    code = _fix('sorted(a, key=lambda x: x.c)\n', name='position')
    t.ok('def get_position(x):' in code)
    t.end()


@test(f'{NAME}: key: another verb is asked again')
def _(t):
    code = _fix('sorted(a, key=lambda x: x.c)\n', name='to_path_node')
    expected = 'sorted(a, key=lambda x: x.c)\n'
    t.equal(code, expected)
    t.end()


def _prompt(source):
    prompts = []

    def generate(prompt, attempt):
        prompts.append(prompt)
        return 'get_options'

    nezumi(source, fix=True, generate=generate)
    return prompts[0]


@test(f'{NAME}: type checker: a returned value is not a predicate')
def _(t):
    prompt = _prompt("createTypeChecker([('+', lambda path, options: options)])\n")
    t.ok('starting with get_' in prompt and 'is_' not in prompt)
    t.end()


@test(f'{NAME}: type checker: a comparison is a predicate')
def _(t):
    prompt = _prompt("createTypeChecker([('+', lambda a: a.b in c)])\n")
    t.ok('starting with is_' in prompt)
    t.end()


@test(f'{NAME}: another function with this name: a closure')
def _(t):
    source = (
        'def f(a):\n    return sorted(a, key=lambda x: a[x])\n\n\n'
        'def g(b):\n    return sorted(b, key=lambda x: a[x])\n'
    )
    code = _fix(source)
    result = code.count('def get_position')
    t.equal(result, 2)
    t.end()


@test(f'{NAME}: a test file: one def for the same lambda')
def _(t):
    source = 'a = sorted(b, key=lambda x: x.c)\nd = min(b, key=lambda x: x.c)\n'
    result = _fix(source, is_test=True).count('def get_position')
    t.equal(result, 1)
    t.end()


@test(f'{NAME}: two defs keep the order')
def _(t):
    source = 'import os\n\na = sorted(b, key=lambda x: x.c)\nd = min(b, key=lambda x: x.e)\n'

    def generate(prompt, attempt):
        return 'get_e' if 'Lambda: lambda x: x.e' in prompt else 'get_c'

    code, _ = nezumi(source, fix=True, generate=generate)
    t.ok(code.index('def get_c') < code.index('def get_e') < code.index('a = sorted'))
    t.end()


@test(f'{NAME}: positional only params come after the locals')
def _(t):
    code = _fix('def f(a):\n    return sorted(a, key=lambda x, /: a[x])\n')
    t.ok('def get_position(a, x, /):' in code)
    t.end()


@test(f'{NAME}: unpacked and matched names are locals')
def _(t):
    source = (
        'def f(value):\n'
        '    a, *b = value\n'
        '    [c] = value\n'
        '    d.e = value\n'
        '    with value as (g, h):\n'
        '        sorted(value, key=lambda x: (a, b, c, d, g, h))\n'
    )
    t.ok('partial(get_position, a, b, c, g, h)' in _fix(source))
    t.end()


@test(f'{NAME}: a match binds names that are not sure to be there')
def _(t):
    source = (
        'def f(value):\n'
        '    match value:\n'
        "        case {'a': 1, **rest}:\n"
        '            pass\n'
        '        case {}:\n'
        '            pass\n'
        '    return sorted(value, key=lambda x: rest[x])\n'
    )
    t.ok(_is_local(source))
    t.end()


@test(f'{NAME}: an empty name is not a name')
def _(t):
    source = 'sorted(a, key=lambda x: x.c)\n'
    result = _fix(source, name='not a name')
    t.equal(result, source)
    t.end()
