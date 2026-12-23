from pathlib import Path

_NAMES = (
    'ARROW',
    'BOOLEAN',
    'BRANCHES',
    'DETAILS',
    'DSL',
    'ESCAPED',
    'FRAME_SECONDS',
    'IDENTIFIER',
    'MAX_BMP',
    'MIN_ELLIPSIS_ROOM',
    'MIN_LABEL_ROOM',
    'MIN_PATH',
    'MULTIPLE_SPACES_PATTERN',
    'OLD',
    'PLACEHOLDER',
    'SCOPE_RE',
    'SHORT',
    'SIMPLE',
    'SUCCESS',
    'SYNTAX',
    'TARGET',
    'TEN',
    'VALUE_SUFFIX',
    'WIDE_SCREEN',
    'WORD',
    'is_compared',
    'is_type',
    'is_useless',
)
_FIXTURES = Path(__file__).parent / 'fixture' / 'authors'

AUTHORS = [((_FIXTURES / f'{name}.py').read_text(), (name,)) for name in _NAMES]
