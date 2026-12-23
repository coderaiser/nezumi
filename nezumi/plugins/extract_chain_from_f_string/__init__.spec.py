from splin.test import create_test

from nezumi.plugins import PLUGIN

test = create_test(__file__, PLUGIN)

NAME = 'nezumi/extract-chain-from-f-string'
NAMES = {'names': {'base.strip().lower()': 'normalized_base'}}


@test(f'{NAME}: transform: chain')
def _(t):
    t.transform_with_options('chain', NAMES)
    t.end()


@test(f'{NAME}: transform: in function, comment stays with the new line')
def _(t):
    t.transform_with_options('function', NAMES)
    t.end()


@test(f'{NAME}: report: evaluated always')
def _(t):
    message = 'Inline chain in f-string: extract and name it'
    record = t.report_with_options
    record('first-operand', [f"{message} 'normalized_base'"] * 3, NAMES)
    t.end()


@test(f'{NAME}: no transform: no name')
def _(t):
    t.no_transform('chain')
    t.end()


@test(f'{NAME}: no report: a chain without a name')
def _(t):
    t.no_report_with_options('chain', {'names': {}})
    t.end()


@test(f'{NAME}: no report: shallow')
def _(t):
    t.no_report('shallow')
    t.end()


@test(f'{NAME}: no report: the moved chain would run at another time')
def _(t):
    t.no_report('not-movable')
    t.end()
