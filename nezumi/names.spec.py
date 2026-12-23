from tapify import test

from nezumi.names import (
    constant_name,
    function_name,
    getter_name,
    pattern_name,
    predicate_name,
    taken_names,
    variable_name,
)


@test('nezumi: names: snake_case from camelCase and quotes')
def _(t):
    result = function_name('`getUserAge`\n', set())
    expected = 'get_user_age'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: the verb goes first')
def _(t):
    result = function_name('path_check', set())
    expected = 'check_path'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: a function name without a verb')
def _(t):
    t.not_ok(function_name('user_age', set()))
    t.end()


@test('nezumi: names: taken')
def _(t):
    t.not_ok(function_name('get_age', {'get_age'}))
    t.end()


@test('nezumi: names: not an identifier')
def _(t):
    t.not_ok(function_name('get the age', set()))
    t.end()


@test('nezumi: names: variable')
def _(t):
    result = variable_name('baseName', set())
    expected = 'base_name'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: variable is not a predicate')
def _(t):
    t.not_ok(variable_name('is_base', set()))
    t.end()


@test('nezumi: names: keyword, soft keyword and builtin are taken')
def _(t):
    names = taken_names('a = b.c\n')
    t.ok({'a', 'b', 'c', 'class', 'match', 'list'} <= names)
    t.end()


@test('nezumi: names: a key function starts with get')
def _(t):
    result = getter_name('get_age', set())
    expected = 'get_age'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: a key function with other verb')
def _(t):
    t.not_ok(getter_name('check_age', set()))
    t.end()


@test('nezumi: names: predicate')
def _(t):
    result = predicate_name('isReady', set())
    expected = 'is_ready'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: predicate without prefix')
def _(t):
    t.not_ok(predicate_name('ready', set()))
    t.end()


@test('nezumi: names: constant')
def _(t):
    result = constant_name('adultAge', set())
    expected = 'ADULT_AGE'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: constant is taken')
def _(t):
    t.not_ok(constant_name('ADULT_AGE', {'ADULT_AGE'}))
    t.end()


@test('nezumi: names: constant is not an identifier')
def _(t):
    t.not_ok(constant_name('adult age', set()))
    t.end()


@test('nezumi: names: constant without its value')
def _(t):
    result = constant_name('MAX_RETRIES_5', set())
    expected = 'MAX_RETRIES'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: pattern gets the suffix')
def _(t):
    result = pattern_name('email', set())
    expected = 'EMAIL_PATTERN'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: pattern is taken or not an identifier')
def _(t):
    result = [pattern_name('EMAIL_PATTERN', {'EMAIL_PATTERN'}), pattern_name('an email', set())]
    expected = [None, None]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: names: the first line of the reply')
def _(t):
    result = function_name('replace_upper\n\nReply with', set())
    expected = 'replace_upper'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: predicate that says nothing')
def _(t):
    t.not_ok(predicate_name('is_condition_met', set()))
    t.end()
