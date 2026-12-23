import re

import libcst as cst
from splin.babel._draft import Draft
from splin.babel._table import Table
from splin.operator import createTypeChecker

from nezumi.plugins._code import ancestors, code_of, context_of, raw, statement_of
from nezumi.plugins._imports import add_constant, head_of
from nezumi.plugins._lambda import name_of, path_of
from nezumi.plugins.extract_constant_from_regex._literal import literal_name
from nezumi.plugins.extract_constant_from_regex.prompt import build_prompt, build_question

_LITERAL_START = re.compile(r'[rb]*[\'"]+\^?([a-z]{2,})(?=\[|\\)')
_LOOKAROUNDS = ('(?=', '(?!', '(?<=', '(?<!')
_ARGUMENTS_WITHOUT_FLAGS = {
    'match': 2,
    'search': 2,
    'fullmatch': 2,
    'findall': 2,
    'finditer': 2,
    'split': 3,
    'sub': 4,
    'subn': 4,
}

_is_re_call = createTypeChecker(
    [
        ('-: func -> !Attribute',),
        ('-: func.value -> !Name',),
        ('+: func.value.value', '=', 're'),
    ]
)


def traverse(*, push, options):
    def visit(path):
        pattern = _pattern(raw(path))
        if not pattern or not _is_imported(path):
            return
        found = path_of(pattern, path)
        if 'names' not in options or name_of(found, options):
            push(found)

    return {'Call': visit}


def report(path, options):
    if 'names' in options:
        return f"Inline regular expression: compile it as '{name_of(path, options)}'"
    source = code_of(raw(path))
    context = context_of(raw(statement_of(path.parent) or path.parent))
    return {
        'key': source,
        'style': 'pattern',
        'mechanical': None,
        'simple': literal_name(source),
        'prefix': _prefix(raw(path)),
        'question': build_question(source),
        'prompt': lambda avoid, description: build_prompt(context, description, avoid),
    }


def fix(path, options):
    name = name_of(path, options)
    if not name:
        return
    source = code_of(raw(path))
    call = path.parent
    method = raw(call).func.attr
    add_constant(call, f'{name} = re.compile({source})')
    call.node.func = Draft(cst.Attribute(cst.Name(name), method), Table(None))
    call.node.args = call.node.args[1:]


def _prefix(pattern):
    found = _LITERAL_START.match(pattern.value)
    return found[1].upper() if found else None


def _is_imported(path):
    """The constant at the top needs 're' above it."""
    *_, module = ancestors(path)
    return 'import re' in head_of(module.node)


def _pattern(call):
    if not _is_re_call(call):
        return None
    func = call.func
    limit = _ARGUMENTS_WITHOUT_FLAGS.get(func.attr.value)
    args = call.args
    if not limit or not args or len(args) > limit:
        return None
    if any(arg.star or (arg.keyword and arg.keyword.value == 'flags') for arg in args):
        return None
    first = args[0]
    if first.keyword or not isinstance(first.value, cst.SimpleString):
        return None
    is_around = any(item in first.value.value for item in _LOOKAROUNDS)
    return None if is_around else first.value
