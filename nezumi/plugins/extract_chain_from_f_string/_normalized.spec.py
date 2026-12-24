import libcst as cst
from tapify import test

from nezumi.plugins.extract_chain_from_f_string._normalized import normalized_name

NAME = 'nezumi: normalized'


def _names(sources):
    return [normalized_name(cst.parse_expression(source)) for source in sources]


@test(f'{NAME}: a chain that only cleans a string')
def _(t):
    sources = [
        'base.strip().lower()',
        'name.strip().upper()',
        "root.strip().rstrip('/')",
        "self.userName.removeprefix('x').casefold()",
    ]
    result = _names(sources)
    expected = ['normalized_base', 'normalized_name', 'normalized_root', 'normalized_user_name']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: the subject of a substitution')
def _(t):
    result = _names(["_CAMEL.sub('_', name).lower()", "re.sub('a', 'b', title).strip()"])
    expected = ['normalized_name', 'normalized_title']
    t.deep_equal(result, expected)
    t.end()


@test(f'{NAME}: no name: another method, or a subject that is not a name')
def _(t):
    sources = [
        "path.read_text().split(',')",
        'get().strip().lower()',
        "editor.sub('_', name).lower()",
        "_CAMEL.sub('_').lower()",
        "re.sub('a', 'b', get()).lower()",
    ]
    result = _names(sources)
    t.deep_equal(result, [None] * len(sources))
    t.end()
