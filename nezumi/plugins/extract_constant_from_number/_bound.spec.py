import libcst as cst
from tapify import test

from nezumi.plugins.extract_constant_from_number._bound import bound_name

NAME = 'nezumi: bound'


def _names(sources):
    return [bound_name(cst.parse_expression(source)) for source in sources]


@test(f'{NAME}: the operator says which bound it is')
def _(t):
    result = _names(['age > 100', 'age <= 100', 'age < 13', 'age >= 18'])
    expected = ['MAX_AGE', 'MAX_AGE', 'MIN_AGE', 'MIN_AGE']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: a number on the left turns the operator around')
def _(t):
    result = _names(['65 < age', '13 > age', '-30.5 >= self.temperature'])
    expected = ['MAX_AGE', 'MIN_AGE', 'MAX_TEMPERATURE']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: a length')
def _(t):
    sources = ['len(path) > 255', 'len(password) < 8', 'len(self.files) > 100', 'len(status) > 9']
    result = _names(sources)
    expected = ['MAX_PATH_LENGTH', 'MIN_PASSWORD_LENGTH', 'MAX_FILES', 'MAX_STATUS_LENGTH']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: camel case, a private name, a word of the bound')
def _(t):
    result = _names(['node.ageSeconds > 60', 'self._room < 5', 'max_depth > 9'])
    expected = ['MAX_AGE_SECONDS', 'MIN_ROOM', 'MAX_DEPTH']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: a counter that reaches the number is at the maximum')
def _(t):
    result = _names(['retries >= 5', 'attempts < 3'])
    expected = ['MAX_RETRIES', 'MAX_ATTEMPTS']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: no name: no bound, or a subject that says nothing')
def _(t):
    sources = [
        'response.status == 404',
        'code != 7',
        'x > 5',
        'value < 10',
        'len(items) > 9',
        'ord(char) > 65535',
        'now - drawn < 0.1',
        'sizes[0] > 9',
        'len(a, b) > 9',
    ]
    result = _names(sources)
    t.deep_equal(result, [None] * len(sources))
    t.end()
