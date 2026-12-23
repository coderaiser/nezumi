from splin.test import create_test

from nezumi.plugins import PLUGIN

test = create_test(__file__, PLUGIN)

NAME = 'nezumi/extract-constant-from-number'
NAMES = {
    'names': {
        'age >= 18': 'ADULT_AGE',
        '65 < age': 'RETIREMENT_AGE',
        'temperature < -30.5': 'MIN_TEMPERATURE',
    }
}


@test(f'{NAME}: transform: constants go after imports, in order')
def _(t):
    t.transform_with_options('number', NAMES)
    t.end()


@test(f'{NAME}: transform: negative number, one constant')
def _(t):
    t.transform_with_options('negative', NAMES)
    t.end()


@test(f'{NAME}: report: message')
def _(t):
    message = "Magic number: move it to 'MIN_TEMPERATURE'"
    t.report_with_options('negative', [message, message], NAMES)
    t.end()


@test(f'{NAME}: no transform: no name')
def _(t):
    t.no_transform('number')
    t.end()


@test(f'{NAME}: no report: small numbers, no comparison, two numbers')
def _(t):
    t.no_report('kept')
    t.end()


@test(f'{NAME}: no report: numbers of a test are not magic')
def _(t):
    t.no_report_with_options('number', {'is_test': True})
    t.end()
