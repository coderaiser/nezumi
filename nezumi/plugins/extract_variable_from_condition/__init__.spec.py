from splin.test import create_test

from nezumi.plugins import PLUGIN

test = create_test(__file__, PLUGIN)

NAME = 'nezumi/extract-variable-from-condition'
NAMES = {
    'conditions': True,
    'names': {
        'user.email and user.is_active and not user.banned': 'can_get_mail',
        'first and second or third': 'is_ready',
    },
}


@test(f'{NAME}: transform: comment stays above')
def _(t):
    t.transform_with_options('condition', NAMES)
    t.end()


@test(f'{NAME}: transform: mixed operators')
def _(t):
    t.transform_with_options('mixed', NAMES)
    t.end()


@test(f'{NAME}: report: message')
def _(t):
    message = "Long condition: extract and name it 'is_ready'"
    t.report_with_options('mixed', message, NAMES)
    t.end()


@test(f'{NAME}: no transform: no name')
def _(t):
    t.no_transform_with_options('mixed', {'conditions': True})
    t.end()


@test(f'{NAME}: no report: short, elif, while, class, walrus')
def _(t):
    t.no_report_with_options('kept', {'conditions': True})
    t.end()


@test(f'{NAME}: no report: off by default')
def _(t):
    t.no_report('mixed')
    t.end()
