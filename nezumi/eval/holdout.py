def _filter(body, *names):
    return f'found = filter(lambda {body}, items)\n', names


def _map(body, *names):
    return f'found = map(lambda {body}, items)\n', names


def _key(body, *names):
    return f'items.sort(key=lambda {body})\n', names


def _regex(call, *names):
    return f'import re\n\nfound = re.{call}\n', names


HOLDOUT = [
    _filter('n: n < 0', 'is_negative'),
    _filter('item: item is not None', 'is_not_none', 'is_present', 'is_defined', 'has_value'),
    _filter('s: s.isdigit()', 'is_digit', 'is_number', 'is_numeric', 'is_digits'),
    _filter('file: file.stat().st_size == 0', 'is_empty', 'is_empty_file'),
    _map('name: name.strip()', 'strip_name', 'trim_name', 'strip_whitespace', 'trim_whitespace'),
    _map('n: n ** 2', 'square', 'square_number'),
    _map('row: int(row)', 'to_int', 'parse_int', 'convert_to_int', 'to_integer', 'parse_integer'),
    _map('user: user.full_name', 'get_full_name', 'extract_full_name'),
    _key('book: book.price', 'get_price', 'get_book_price'),
    _key(
        'name: name.lower()', 'get_lower', 'get_lower_name', 'get_lowercase', 'get_lowercase_name'
    ),
    (
        'total = reduce(lambda a, b: a * b, factors)\n',
        ('multiply', 'multiply_pair', 'multiply_factors'),
    ),
    _regex("search(r'https?://\\S+', text)", 'URL_PATTERN', 'HTTP_URL_PATTERN', 'LINK_PATTERN'),
    _regex(
        "match(r'^[A-Z][a-z]+$', word)",
        'CAPITALIZED_WORD_PATTERN',
        'CAPITALIZED_PATTERN',
        'TITLE_WORD_PATTERN',
    ),
    _regex("findall(r'\\b\\w+\\b', text)", 'WORD_PATTERN', 'WORDS_PATTERN'),
    (
        'def check(age):\n    return age < 13\n',
        ('MIN_AGE', 'MINIMUM_AGE', 'TEEN_AGE', 'CHILD_AGE_LIMIT'),
    ),
    (
        'def check(response):\n    return response.status == 200\n',
        ('OK', 'OK_STATUS', 'STATUS_OK', 'HTTP_OK', 'SUCCESS_STATUS'),
    ),
    (
        'def check(files):\n    return len(files) > 100\n',
        ('MAX_FILES', 'MAX_FILE_COUNT', 'FILE_LIMIT', 'MAX_FILES_COUNT'),
    ),
    ("key = f'{name.strip().upper()}_ID'\n", ('normalized_name', 'clean_name', 'upper_name')),
]

FRESH = [
    _filter('n: n % 2 != 0', 'is_odd'),
    _filter('user: user.is_active', 'is_active', 'is_active_user'),
    _filter('word: len(word) > 3', 'is_long', 'is_long_word'),
    _filter('value: value in ALLOWED', 'is_allowed', 'is_allowed_value'),
    _filter('line: line.startswith("#")', 'is_comment', 'is_comment_line'),
    _map('item: item.id', 'get_id', 'get_item_id', 'extract_id'),
    _map('n: -n', 'negate', 'negate_number'),
    _map('s: s.replace(" ", "_")', 'replace_spaces', 'to_snake_case', 'replace_space'),
    _map('d: d["name"]', 'get_name', 'extract_name'),
    _map('x: round(x, 2)', 'round_value', 'round_to_cents', 'round_two', 'round_to_two'),
    _key('item: item["price"]', 'get_price', 'get_item_price'),
    _key('v: abs(v)', 'get_abs', 'get_absolute', 'get_magnitude', 'get_absolute_value'),
    (
        'total = reduce(lambda a, b: max(a, b), numbers)\n',
        ('pick_largest', 'pick_max', 'get_max', 'find_max', 'max_pair'),
    ),
    _regex("match(r'^\\s*$', line)", 'BLANK_PATTERN', 'BLANK_LINE_PATTERN', 'EMPTY_LINE_PATTERN'),
    _regex("search(r'\\d+\\.\\d+\\.\\d+', text)", 'VERSION_PATTERN', 'SEMVER_PATTERN'),
    _regex("sub(r'[^a-z0-9]+', '-', title)", 'NON_ALPHANUMERIC_PATTERN', 'SLUG_PATTERN'),
    (
        'def check(temperature):\n    return temperature > 100\n',
        ('MAX_TEMPERATURE', 'BOILING_POINT'),
    ),
    (
        'path = f\'{root.strip().rstrip("/")}/data\'\n',
        ('normalized_root', 'clean_root', 'root_path'),
    ),
]
