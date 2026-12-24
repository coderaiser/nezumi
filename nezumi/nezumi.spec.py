from tapify import stub, test

from nezumi import nezumi

SOURCE = 'kept = filter(lambda x: x > 1, items)\n'
FIXED = 'def is_positive(x):\n    return x > 1\n\n\nkept = filter(is_positive, items)\n'


@test('nezumi: fix')
def _(t):
    code, _places = nezumi(SOURCE, fix=True, generate=stub().returns('is_positive'))
    t.equal(code, FIXED)
    t.end()


@test('nezumi: report: source stays')
def _(t):
    code, _places = nezumi(SOURCE, fix=False, generate=stub().returns('is_positive'))
    t.equal(code, SOURCE)
    t.end()


@test('nezumi: report: message')
def _(t):
    _code, places = nezumi(SOURCE, fix=False, generate=stub().returns('is_positive'))
    message = "Inline lambda passed to 'filter': extract and name it 'is_positive'"
    result = places[0].message
    t.equal(result, message)
    t.end()


@test('nezumi: nothing to find: no model call')
def _(t):
    generate = stub()
    nezumi('a = 1\n', fix=True, generate=generate)
    t.not_called(generate)
    t.end()


@test('nezumi: retry with the next attempt')
def _(t):
    def generate(prompt, attempt):
        return 'positive' if attempt < 2 else 'is_positive'

    code, _places = nezumi(SOURCE, fix=True, generate=generate)
    t.equal(code, FIXED)
    t.end()


@test('nezumi: no valid name: the code stays')
def _(t):
    generate = stub().returns('positive')
    code, places = nezumi(SOURCE, fix=True, generate=generate)
    expected = [SOURCE, [], 10]
    t.deep_equal([code, places, generate.call_count], expected)
    t.end()


@test('nezumi: two rules share the list of names')
def _(t):
    source = (
        'a = filter(lambda x: x > 1, items)\n'
        "b = createTypeChecker([('+: node', lambda y: y > 1)])\n"
    )

    def generate(prompt, attempt):
        return ['is_big', 'is_small'][attempt]

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def is_big(x)' in code and 'def is_small(y)' in code)
    t.end()


@test('nezumi: the prompt has the taken names')
def _(t):
    prompts = []

    def generate(prompt, attempt):
        prompts.append(prompt)
        return 'is_positive'

    nezumi(SOURCE, fix=True, generate=generate)
    t.ok('items, kept, x' in prompts[0])
    t.end()


@test('nezumi: mechanical name is taken: a suffix')
def _(t):
    source = 'create_entry = 1\ncreate_entry_2 = 2\nd = dict(map(lambda x: (x.a, x), items))\n'
    code, _places = nezumi(source, fix=True, generate=stub())
    t.ok('def create_entry_3(x):' in code)
    t.end()


@test('nezumi: filterfalse is used for something else: ask the model')
def _(t):
    source = 'filterfalse = 1\na = filter(lambda x: not f(x), items)\n'
    code, _places = nezumi(source, fix=True, generate=stub().returns('is_left'))
    t.ok('filter(is_left, items)' in code)
    t.end()


@test('nezumi: chain')
def _(t):
    source = "url = f'{base.strip().lower()}/api'\n"
    code, _places = nezumi(source, fix=True, generate=stub().returns('normalizedBase'))
    expected = "normalized_base = base.strip().lower()\nurl = f'{normalized_base}/api'\n"
    t.equal(code, expected)
    t.end()


@test('nezumi: chain with a line break gets parentheses')
def _(t):
    source = "url = f'''{base.strip()\n.lower()}'''\n"
    code, _places = nezumi(source, fix=True, generate=stub().returns('not a name'))
    t.ok(code.startswith('normalized_base = (base.strip()\n.lower())\n'))
    t.end()


@test('nezumi: the same lambda in an inner block: one def')
def _(t):
    source = 'a = sorted(u, key=lambda x: x.age)\nif a:\n    b = sorted(u, key=lambda x: x.age)\n'
    code, _places = nezumi(source, fix=True, generate=stub().returns('get_age'))
    result = code.count('def get_age')
    t.equal(result, 1)
    t.end()


@test('nezumi: nested lambdas')
def _(t):
    source = 'a = map(lambda row: sorted(row, key=lambda c: c.id), rows)\n'

    def generate(prompt, attempt):
        return 'get_id' if 'Lambda: lambda c' in prompt else 'sort_row'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('map(sort_row, rows)' in code and 'key=get_id' in code)
    t.end()


@test('nezumi: a taken name is told to the model')
def _(t):
    source = 'a = filter(lambda x: x > 1, items)\nb = filter(lambda x: x > 2, items)\n'

    def generate(prompt, attempt):
        return 'is_big' if 'Rejected: is_positive' in prompt else 'is_positive'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def is_big(x):' in code)
    t.end()


def _reply(name):
    def generate(prompt, attempt, **options):
        return name

    return generate


@test('nezumi: constant goes after a negative one')
def _(t):
    source = 'LOW = -5\n\nis_high = level > 100\n'
    code, _places = nezumi(source, fix=True, generate=_reply('max_level'))
    expected = 'LOW = -5\nMAX_LEVEL = 100\n\nis_high = level > MAX_LEVEL\n'
    t.equal(code, expected)
    t.end()


@test('nezumi: constant goes after a docstring, before an assignment')
def _(t):
    source = '"""Doc."""\nlimit = get()\nis_high = level > 100\n'
    code, _places = nezumi(source, fix=True, generate=_reply('max_level'))
    expected = '"""Doc."""\n\nMAX_LEVEL = 100\n\nlimit = get()\nis_high = level > MAX_LEVEL\n'
    t.equal(code, expected)
    t.end()


@test('nezumi: regex gets a pattern')
def _(t):
    source = "import re\n\nfound = re.search(r'@', text)\n"
    code, _places = nezumi(source, fix=True, generate=_reply('at'))
    expected = "import re\n\nAT_PATTERN = re.compile(r'@')\n\nfound = AT_PATTERN.search(text)\n"
    t.equal(code, expected)
    t.end()


@test('nezumi: constant without a valid name stays')
def _(t):
    source = 'is_high = level == 100\n'
    code, places = nezumi(source, fix=True, generate=_reply('not a name'))
    result = [code, places]
    expected = [source, []]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: log: a line for every place the model names')
def _(t):
    lines = []
    nezumi(SOURCE, fix=True, generate=stub().returns('is_positive'), log=lines.append)
    t.ok(lines[0].startswith('lambda x: x > 1 -> is_positive ('))
    t.end()


@test('nezumi: log: a place without a name')
def _(t):
    lines = []
    nezumi(SOURCE, fix=True, generate=stub().returns('positive'), log=lines.append)
    t.ok(lines[0].startswith('lambda x: x > 1 -> no name ('))
    t.end()


@test('nezumi: regex is named after what it matches')
def _(t):
    source = "import re\n\nfound = re.search(r'->', text)\n"

    def generate(prompt, attempt, max_tokens=16):
        if prompt.startswith('In one short sentence'):
            return f'an arrow, {max_tokens} tokens'
        return 'arrow' if 'an arrow, 60 tokens' in prompt else 'text'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('ARROW_PATTERN = re.compile' in code)
    t.end()


@test('nezumi: a taken name with a filler word is told to the model')
def _(t):
    source = 'a = filter(lambda x: x > 1, items)\nb = filter(lambda x: x > 2, items)\n'

    def generate(prompt, attempt):
        if 'Rejected: is_positive_value' in prompt:
            return 'is_big'
        is_taken = 'is_positive' in prompt.split('different one:')[-1]
        return 'is_positive_value' if is_taken else 'is_positive'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def is_big(x):' in code)
    t.end()


@test('nezumi: regex: the model sees the code to name the pattern')
def _(t):
    prompts = []

    def generate(prompt, attempt, **options):
        prompts.append(prompt)
        return 'SPACES'

    nezumi("import re\n\nclean = re.sub(' {2,}', ' ', text)\n", fix=True, generate=generate)
    t.ok("Code: clean = re.sub(' {2,}', ' ', text)" in prompts[-1])
    t.end()


@test('nezumi: a taken name: the model is asked for a word from the code')
def _(t):
    source = 'a = filter(lambda x: x > 1, items)\nb = filter(lambda x: x > 2, items)\n'
    prompts = []

    def generate(prompt, attempt):
        prompts.append(prompt)
        return 'is_positive'

    nezumi(source, fix=True, generate=generate)
    t.ok('Add a word from the parameters or the code.' in prompts[-1])
    t.end()


@test('nezumi: type checker: a taken name gets the other parameter in front')
def _(t):
    source = (
        "a = createTypeChecker([('+', lambda _value, options: options)])\n"
        "b = createTypeChecker([('-', lambda _path, options: options)])\n"
    )
    code, _places = nezumi(source, fix=True, generate=_reply('get_options'))
    t.ok('def get_path_options(_path, options):' in code)
    t.end()


@test('nezumi: type checker: no other parameter, no name of its own')
def _(t):
    source = "get_options = 1\na = createTypeChecker([('+', lambda options: options)])\n"
    code, _places = nezumi(source, fix=True, generate=_reply('get_options'))
    t.equal(code, source)
    t.end()


@test('nezumi: regex: the word the pattern starts with stays in the name')
def _(t):
    source = "import re\n\na = re.match('is[A-Z]', name)\n"
    code, _places = nezumi(source, fix=True, generate=_reply('UPPERCASE_LETTER'))
    t.ok("IS_UPPERCASE_PATTERN = re.compile('is[A-Z]')" in code)
    t.end()


@test('nezumi: regex: the word of the pattern is in the name')
def _(t):
    source = "import re\n\na = re.match('^is[A-Z]', name)\n"
    code, _places = nezumi(source, fix=True, generate=_reply('IS_PREDICATE'))
    t.ok('IS_PREDICATE_PATTERN = re.compile(' in code)
    t.end()


@test('nezumi: log: the name that goes to the code')
def _(t):
    source = "import re\n\na = re.match('is[A-Z]', name)\n"
    lines = []
    nezumi(source, fix=True, generate=_reply('UPPERCASE_LETTER'), log=lines.append)
    t.ok('-> IS_UPPERCASE_PATTERN' in lines[0])
    t.end()


@test('nezumi: a simple name needs no model')
def _(t):
    source = 'a = filter(lambda x: x > 0, items)\n'

    def generate(prompt, attempt):
        raise AssertionError(prompt)

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def is_positive(x):' in code)
    t.end()


@test('nezumi: a simple name that is taken: ask the model')
def _(t):
    source = 'is_positive = 1\na = filter(lambda x: x > 0, items)\n'
    code, _places = nezumi(source, fix=True, generate=_reply('is_big'))
    t.ok('def is_big(x):' in code)
    t.end()


@test('nezumi: a negation is not named with not')
def _(t):
    source = 'a = filter(lambda line: not line.strip(), lines)\n'

    def generate(prompt, attempt):
        return 'is_blank' if attempt else 'is_not_blank'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def is_blank(line):' in code)
    t.end()


def _traced(source, generate):
    entries = []
    nezumi(source, fix=True, generate=generate, trace=entries.append)
    return entries


@test('nezumi: trace: every reply and why it is rejected')
def _(t):
    source = 'is_big = 1\na = filter(lambda line: not line.strip(), lines)\n'
    replies = ['?', 'is_big', 'is_not_blank', 'is_blank']

    def generate(prompt, attempt):
        return replies[attempt]

    entry = _traced(source, generate)[0]
    result = [(item['reply'], item['rejected']) for item in entry['attempts']]
    expected = [
        ('?', 'invalid'),
        ('is_big', 'taken'),
        ('is_not_blank', 'banned'),
        ('is_blank', None),
    ]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: trace: the code, the prompt and the name')
def _(t):
    entry = _traced('a = filter(lambda x: x > 1, items)\n', _reply('is_big'))[0]
    prompt = entry['attempts'][0]['prompt']
    result = [entry['code'], entry['name'], entry['source'], 'lambda x: x > 1' in prompt]
    expected = ['lambda x: x > 1', 'is_big', 'model', True]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: trace: a name without the model')
def _(t):
    source = 'a = filter(lambda x: x > 0, items)\nb = map(lambda a, b: (a, b), x, y)\n'
    result = [(item['name'], item['source']) for item in _traced(source, _reply('no'))]
    expected = [('is_positive', 'simple'), ('create_a_b_tuple', 'mechanical')]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: trace: the description of a regex')
def _(t):
    source = "import re\n\na = re.match('a+', name)\n"
    entry = _traced(source, _reply('LETTERS'))[0]
    result = entry['description']
    expected = 'LETTERS'
    t.equal(result, expected)
    t.end()


@test('nezumi: a negation is not named with non')
def _(t):
    source = 'a = filter(lambda line: not line.strip(), lines)\n'

    def generate(prompt, attempt):
        return 'is_blank' if attempt else 'is_non_empty'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def is_blank(line):' in code)
    t.end()


@test('nezumi: a vague word: the model is asked for another name')
def _(t):
    source = 'a = map(lambda price: price * 1.2, prices)\n'

    def generate(prompt, attempt):
        return 'add_tax' if 'Rejected: scale_value' in prompt else 'scale_value'

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok('def add_tax(price):' in code)
    t.end()


@test('nezumi: a vague word stays when there is no other name')
def _(t):
    source = 'a = map(lambda price: price * 1.2, prices)\n'
    code, _places = nezumi(source, fix=True, generate=_reply('scale_value'))
    t.ok('def scale_value(price):' in code)
    t.end()


@test('nezumi: trace: a vague word')
def _(t):
    source = 'a = map(lambda price: price * 1.2, prices)\n'
    entry = _traced(source, _reply('scale_value'))[0]
    result = entry['attempts'][0]['rejected']
    expected = 'vague'
    t.equal(result, expected)
    t.end()


@test('nezumi: regex: the constant goes after the lazy imports')
def _(t):
    source = "import re\nlazy import os\nlazy from io import StringIO\n\na = re.match('a+', name)\n"
    code, _places = nezumi(source, fix=True, generate=_reply('LETTERS'))
    t.ok(code.index('lazy from io') < code.index('LETTERS_PATTERN = '))
    t.end()


@test('nezumi: regex: words need no model')
def _(t):
    source = "import re\n\na = re.search('not ok 2', out)\n"

    def generate(prompt, attempt):
        raise AssertionError(prompt)

    code, _places = nezumi(source, fix=True, generate=generate)
    t.ok("NOT_OK_PATTERN = re.compile('not ok 2')" in code)
    t.end()


@test('nezumi: a test file: no call to the model for a number')
def _(t):
    def generate(prompt, attempt):
        raise AssertionError(prompt)

    source = 'ok = result < 40\n'
    code, _places = nezumi(source, fix=True, generate=generate, is_test=True)
    t.equal(code, source)
    t.end()


@test('nezumi: an example of the prompt is not a name')
def _(t):
    source = "import re\n\na = re.match('a+', name)\n"
    entries = _traced(source, _reply('MULTIPLE_SLASHES_PATTERN'))
    result = [entries[0]['name'], entries[0]['attempts'][0]['rejected']]
    expected = [None, 'example']
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: constant: the name from the comparison, no model')
def _(t):
    source = 'is_long = len(path) > 255\n'
    code, _places = nezumi(source, fix=True, generate=_reply('not a name'))
    expected = 'MAX_PATH_LENGTH = 255\n\nis_long = len(path) > MAX_PATH_LENGTH\n'
    t.equal(code, expected)
    t.end()


@test('nezumi: a weak name: the place stays, the model is asked once')
def _(t):
    source = 'is_high = level == 100\n'
    replies = iter(['limit', 'max_level'])

    def generate(prompt, attempt):
        return next(replies)

    code, _places = nezumi(source, fix=True, generate=generate)
    t.equal(code, source)
    t.end()


@test('nezumi: type checker: the name from the code, no model')
def _(t):
    source = "check = createTypeChecker([('+', lambda node: isinstance(node, Call))])\n"
    code, _places = nezumi(source, fix=True, generate=_reply('not a name'))
    t.ok('def is_call(node):' in code)
    t.end()


@test('nezumi: chain: the model names what code cannot')
def _(t):
    source = "url = f'{path.read_text().strip()}/api'\n"
    code, _places = nezumi(source, fix=True, generate=_reply('page'))
    expected = "page = path.read_text().strip()\nurl = f'{page}/api'\n"
    t.equal(code, expected)
    t.end()
