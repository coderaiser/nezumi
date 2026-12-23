from tapify import test

from nezumi.plugins.extract_constant_from_regex._literal import literal_name

NAME = 'nezumi: literal'


def _names(sources):
    return [literal_name(source) for source in sources]


@test(f'{NAME}: a regex of words is named after them')
def _(t):
    sources = [
        "r'not ok 2 should be truthy'",
        r"r'expected: \|-'",
        "'# fail'",
        "r'^TAP version 13$'",
        "'ok 1'",
    ]
    expected = [
        'NOT_OK_PATTERN',
        'EXPECTED_PATTERN',
        'FAIL_PATTERN',
        'TAP_VERSION_PATTERN',
        'OK_PATTERN',
    ]
    result = _names(sources)
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: the model names a regex with syntax or without words')
def _(t):
    sources = ["'a+'", r"r'\d items'", "'[a-z]'", "'13: '", "'one|two'", "'item.'", 'name']
    result = _names(sources)
    t.deep_equal(result, [None] * len(sources))
    t.end()
