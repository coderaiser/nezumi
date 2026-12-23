from splin.test import create_test

from nezumi.plugins import PLUGIN

test = create_test(__file__, PLUGIN)

NAME = 'nezumi/extract-constant-from-regex'
NAMES = {'names': {"r'\\d+@\\w+'": 'EMAIL_PATTERN', "r',\\s*'": 'COMMA_PATTERN'}}


@test(f'{NAME}: transform: compiled once')
def _(t):
    t.transform_with_options('regex', NAMES)
    t.end()


@test(f'{NAME}: report: message')
def _(t):
    email = "Inline regular expression: compile it as 'EMAIL_PATTERN'"
    comma = "Inline regular expression: compile it as 'COMMA_PATTERN'"
    t.report_with_options('regex', [email, comma, comma], NAMES)
    t.end()


@test(f'{NAME}: no transform: no name')
def _(t):
    t.no_transform('regex')
    t.end()


@test(f'{NAME}: no report: variables, flags, other objects')
def _(t):
    t.no_report('kept')
    t.end()
