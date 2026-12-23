from splin.test import create_test

from nezumi.plugins import PLUGIN

test = create_test(__file__, PLUGIN)

NAME = 'nezumi/extract-function-from-type-checker'
NAMES = {'names': {'lambda func: func.value in METHODS': 'is_known_method'}}


@test(f'{NAME}: transform: lambda')
def _(t):
    t.transform_with_options('lambda', NAMES)
    t.end()


@test(f'{NAME}: no transform: no name')
def _(t):
    t.no_transform('lambda')
    t.end()


@test(f'{NAME}: no report: a lambda without a name')
def _(t):
    t.no_report_with_options('lambda', {'names': {}})
    t.end()


@test(f'{NAME}: no report: other call')
def _(t):
    t.no_report('other-call')
    t.end()
