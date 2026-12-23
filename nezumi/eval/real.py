from pathlib import Path

_ACCEPTED = {
    'PLACEHOLDER': ('PLACEHOLDER_PATTERN',),
    'FRAME_SECONDS': ('FRAME_SECONDS', 'FRAME_INTERVAL', 'MIN_FRAME_INTERVAL'),
    'MAX_BMP': ('MAX_BMP', 'MAX_BMP_CODE', 'MAX_BMP_CODE_POINT', 'BMP_LIMIT'),
    'DETAILS': ('DETAILS_PATTERN', 'BYTE_RANGE_PATTERN', 'ERROR_DETAILS_PATTERN'),
    'ARROW': ('ARROW_PATTERN', 'ARROW_SPACE_PATTERN'),
    'BRANCHES': ('BRANCHES', 'MIN_BRANCHES', 'MIN_CASES', 'MIN_CASE_COUNT'),
    'is_useless': ('is_useless', 'is_useless_argument', 'is_useless_arg'),
    'DSL': ('DSL_PATTERN', 'RULE_PATTERN', 'SELECTOR_PATTERN'),
    'is_type': ('is_type', 'is_type_name', 'is_type_check'),
    'MULTIPLE_SPACES_PATTERN': ('MULTIPLE_SPACES_PATTERN',),
    'SUCCESS': ('SUCCESS_PATTERN', 'USELESS_SUCCESS_PATTERN'),
    'TARGET': ('TARGET_PATTERN', 'RETURN_TYPE_PATTERN'),
    'BOOLEAN': ('BOOLEAN_PATTERN', 'RESULT_PATTERN'),
    'is_compared': ('is_compared', 'is_comparison'),
    'SCOPE_RE': ('SCOPE_PATTERN',),
}
_FIXTURES = Path(__file__).parent / 'fixture' / 'real'

REAL = [((_FIXTURES / f'{stem}.py').read_text(), names) for stem, names in _ACCEPTED.items()]
