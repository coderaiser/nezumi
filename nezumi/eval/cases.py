def _filter(body, *names):
    return f'found = filter(lambda {body}, items)\n', names


def _map(body, *names):
    return f'found = map(lambda {body}, items)\n', names


def _key(body, *names):
    return f'items.sort(key=lambda {body})\n', names


def _regex(call, *names):
    return f'import re\n\nfound = re.{call}\n', names


CASES = [
    _filter('x: x > 0', 'is_positive'),
    _filter('x: x % 2 == 0', 'is_even'),
    _filter('user: user.age >= 18', 'is_adult'),
    _filter('name: name.startswith("_")', 'is_private', 'is_private_name'),
    _filter('path: path.suffix == ".py"', 'is_python', 'is_python_file'),
    _filter('line: not line.strip()', 'is_blank', 'is_empty_line', 'is_blank_line', 'is_empty'),
    _filter('node: node.parent is None', 'is_root', 'is_root_node', 'has_no_parent'),
    _filter('order: order.total > order.limit', 'is_over_limit', 'has_exceeded_limit'),
    _map('x: x * 2', 'double', 'double_value', 'multiply_by_two', 'double_number'),
    _map('word: word.lower()', 'to_lower', 'lower_word', 'to_lowercase', 'convert_to_lowercase'),
    _map('user: user.email', 'get_email', 'extract_email', 'get_user_email'),
    _map('price: price * 1.2', 'apply_markup', 'add_tax', 'apply_tax', 'scale_price'),
    _map('line: line.split(",")', 'split_line', 'split_by_comma', 'split_csv_line'),
    _map('path: path.read_text()', 'read_text', 'read_file', 'read_content'),
    _key('user: user.age', 'get_age'),
    _key('file: file.stat().st_size', 'get_size', 'get_file_size'),
    _key('pair: pair[1]', 'get_second', 'get_value', 'get_second_item', 'get_second_element'),
    _key('word: len(word)', 'get_length', 'get_word_length'),
    _key('task: task.due_date', 'get_due_date'),
    (
        'total = reduce(lambda a, b: a + b, prices)\n',
        ('add', 'sum_pair', 'add_pair', 'add_prices', 'sum_prices'),
    ),
    (
        'loud = re.sub(pattern, lambda match: match[0].upper(), text)\n',
        ('replace_upper', 'to_upper', 'uppercase_match', 'replace_with_upper'),
    ),
    (
        "check = createTypeChecker([('+', lambda path: path.node.name in BUILTINS)])\n",
        ('is_builtin', 'is_builtin_name'),
    ),
    (
        "check = createTypeChecker([('+', lambda node: isinstance(node, Call))])\n",
        ('is_call', 'is_call_node'),
    ),
    _regex(
        "match(r'^\\d+$', text)",
        'NUMBER_PATTERN',
        'DIGITS_PATTERN',
        'INTEGER_PATTERN',
        'DIGIT_ONLY_PATTERN',
    ),
    _regex("sub(r'\\s+', ' ', text)", 'WHITESPACE_PATTERN', 'MULTIPLE_SPACES_PATTERN'),
    _regex("split(r'[,;]', text)", 'SEPARATOR_PATTERN', 'DELIMITER_PATTERN'),
    _regex("search(r'\\d{4}-\\d{2}-\\d{2}', text)", 'DATE_PATTERN', 'ISO_DATE_PATTERN'),
    _regex("match(r'is[A-Z]', name)", 'IS_UPPERCASE_PATTERN', 'IS_NAME_PATTERN'),
    _regex("findall(r'#[0-9a-fA-F]{6}', css)", 'HEX_COLOR_PATTERN', 'COLOR_PATTERN'),
    _regex("search(r'\\S+@\\S+\\.\\w+', text)", 'EMAIL_PATTERN', 'EMAIL_ADDRESS_PATTERN'),
    _regex("sub(r'<[^>]+>', '', html)", 'HTML_TAG_PATTERN', 'TAG_PATTERN'),
    (
        'def check(password):\n    return len(password) < 8\n',
        ('MIN_PASSWORD_LENGTH', 'MINIMUM_PASSWORD_LENGTH'),
    ),
    (
        'def check(response):\n    return response.status == 404\n',
        ('NOT_FOUND', 'NOT_FOUND_STATUS', 'STATUS_NOT_FOUND', 'HTTP_NOT_FOUND', 'NOT_FOUND_CODE'),
    ),
    (
        'def is_late(age_seconds):\n    return age_seconds > 86400\n',
        ('SECONDS_PER_DAY', 'ONE_DAY_SECONDS', 'MAX_AGE_SECONDS'),
    ),
    (
        'def check(retries):\n    return retries >= 5\n',
        ('MAX_RETRIES', 'MAX_RETRY_COUNT', 'RETRY_LIMIT'),
    ),
    ("url = f'{base.strip().lower()}/api'\n", ('normalized_base', 'clean_base', 'base_url')),
]
