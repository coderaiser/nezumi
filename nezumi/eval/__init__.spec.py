from tapify import test

from nezumi.eval import evaluate, main, named, report
from nezumi.eval.authors import AUTHORS
from nezumi.eval.cases import CASES
from nezumi.eval.holdout import FRESH, HOLDOUT
from nezumi.eval.real import REAL


def _reply(name):
    def generate(prompt, attempt, **options):
        return name

    return generate


CASE = ('a = filter(lambda x: x > 1, items)\n', ('is_positive',))


@test('nezumi: eval: the name the model gave')
def _(t):
    result = named(CASE[0], _reply('is_positive'))
    expected = 'is_positive'
    t.equal(result, expected)
    t.end()


@test('nezumi: eval: a place without a name')
def _(t):
    t.not_ok(named(CASE[0], _reply('!')))
    t.end()


@test('nezumi: eval: the model is not asked')
def _(t):
    result = named('a = 1\n', _reply('is_positive'))
    t.not_ok(result)
    t.end()


@test('nezumi: eval: run as a module, nothing runs on import')
def _(t):
    import nezumi.eval.__main__ as module

    result = module.main

    t.equal(result, main)
    t.end()


@test('nezumi: eval: score')
def _(t):
    cases = [CASE, (CASE[0], ('is_above_zero',))]
    result = evaluate(cases, _reply('is_positive'))
    expected = [('is_positive', True), ('is_positive', False)]
    t.deep_equal([(name, is_good) for name, is_good, _case in result], expected)
    t.end()


@test('nezumi: eval: report: the bad names and the count')
def _(t):
    cases = [CASE, (CASE[0], ('is_above_zero',))]
    result = report(evaluate(cases, _reply('is_positive')))
    expected = (
        'is_positive, not one of is_above_zero: a = filter(lambda x: x > 1, items)\n'
        '1 of 2 names are good'
    )
    t.equal(result, expected)
    t.end()


@test('nezumi: eval: the model is asked about every case')
def _(t):
    silent = [
        source
        for source, _names in [*CASES, *HOLDOUT, *FRESH]
        if named(source, _reply('!')) is False
    ]
    expected = []
    t.deep_equal(silent, expected)
    t.end()


@test('nezumi: eval: there are cases enough')
def _(t):
    t.ok(30 <= len(CASES) <= 50)
    t.end()


@test('nezumi: eval: main prints the report')
def _(t):
    lines = []
    main(sets=[('main', [CASE])], generate=_reply('is_positive'), write=lines.append)
    expected = ['main:\n1 of 1 names are good']
    t.deep_equal(lines, expected)
    t.end()


@test('nezumi: eval: real code with the names of its authors')
def _(t):
    silent = [source for source, _names in REAL if named(source, _reply('!')) is False]
    expected = []
    t.deep_equal(silent, expected)
    t.end()


@test('nezumi: eval: every author case asks the model for its name')
def _(t):
    silent = [source for source, _names in AUTHORS if named(source, _reply('!')) is False]
    expected = []
    t.deep_equal(silent, expected)
    t.end()


@test('nezumi: eval: report: the places without a name are counted')
def _(t):
    result = report(evaluate([CASE], _reply('!')))
    expected = (
        'no name, not one of is_positive: a = filter(lambda x: x > 1, items)\n'
        '0 of 1 names are good, 1 left as is'
    )
    t.equal(result, expected)
    t.end()
