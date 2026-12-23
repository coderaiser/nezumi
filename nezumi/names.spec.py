from tapify import test

from nezumi.names import (
    constant_name,
    function_name,
    getter_name,
    is_weak,
    pattern_name,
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


@test('nezumi: names: pattern of two words')
def _(t):
    result = pattern_name('SPACE_REPEAT_PATTERN', set())
    expected = 'SPACE_REPEAT_PATTERN'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: pattern that is a sentence')
def _(t):
    t.not_ok(pattern_name('UPPER_CASE_LETTER_FOLLOWER_PATTERN', set()))
    t.end()


@test('nezumi: names: a filler word does not tell a taken name apart')
def _(t):
    result = [
        getter_name('get_options_value', {'get_options'}),
        function_name('check_result', {'check'}),
        variable_name('user_new', {'user'}),
        constant_name('LIMIT_VALUE', {'LIMIT'}),
    ]
    expected = [None, None, None, None]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: names: a filler word stays when the short name is free')
def _(t):
    result = getter_name('get_default_value', set())
    expected = 'get_default_value'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: pattern: a vague word says nothing about the text')
def _(t):
    result = [pattern_name('SPACE_COUNT', set()), pattern_name('VALUE_PATTERN', set())]
    expected = [None, None]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: names: round and negate are verbs')
def _(t):
    result = [function_name('round_values', set()), function_name('negate_number', set())]
    expected = ['round_values', 'negate_number']
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: names: pattern: words about the regex say nothing')
def _(t):
    result = [
        pattern_name('PATTERN_MATCHING_PATTERN', set()),
        pattern_name('REGEX_PATTERN', set()),
    ]
    expected = [None, None]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: names: pattern: the noise word is dropped')
def _(t):
    result = pattern_name('ANSI_RE_PATTERN', set())
    expected = 'ANSI_PATTERN'
    t.equal(result, expected)
    t.end()


@test('nezumi: names: weak: a constant that says nothing')
def _(t):
    replies = ['LIMIT', 'MAX_VALUE', 'number_1', 'MATCHED_PATTERN', 'MATCHING_ARROW_PATTERN']
    result = [is_weak(reply, 'constant') for reply in replies]
    t.deep_equal(result, [True] * len(replies))
    t.end()


@test('nezumi: names: weak: a word of the subject is enough, a function is not checked')
def _(t):
    result = [
        is_weak('MAX_RETRIES', 'constant'),
        is_weak('EMAIL_PATTERN', 'pattern'),
        is_weak('!', 'constant'),
        is_weak('get_value', 'getter'),
    ]
    t.deep_equal(result, [False] * len(result))
    t.end()
