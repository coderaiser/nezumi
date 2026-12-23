import time

from splin import splin

from nezumi.names import (
    constant_name,
    function_name,
    getter_name,
    is_padded,
    is_weak,
    pattern_name,
    taken_names,
    unique_name,
    variable_name,
)
from nezumi.plugins import PLUGIN
from nezumi.plugins._imports import FILTERFALSE, FILTERFALSE_IMPORT

ATTEMPTS = 10
DESCRIPTION_TOKENS = 60
_EXAMPLES = frozenset(('MULTIPLE_SLASHES_PATTERN', 'LEADING_DIGIT_PATTERN', 'QUOTED_WORD_PATTERN'))
_VAGUE_WORDS = frozenset(('value', 'items', 'string'))
_VAGUE_STYLES = ('function', 'variable')
_VALIDATORS = {
    'function': function_name,
    'getter': getter_name,
    'variable': variable_name,
    'constant': constant_name,
    'pattern': pattern_name,
}


def _find(source, *, is_test):
    rules = {PLUGIN.name: ['on', {'is_test': is_test}]}
    _, places = splin(source, fix=False, plugins=[PLUGIN], rules=rules)
    return [place.message for place in places]


def _mechanical(record, source, taken):
    name = record['mechanical']
    if name != FILTERFALSE:
        return name and unique_name(name, taken)
    is_free = name not in taken or FILTERFALSE_IMPORT in source.splitlines()
    return name if is_free else None


def _fallback(record, taken):
    name = record.get('fallback')
    return None if name in taken else name


def _rejection(record, reply, name, taken):
    if is_weak(reply, record['style']):
        return 'weak'
    if name:
        if name in _EXAMPLES:
            return 'example'
        if set(record.get('banned', ())) & set(name.split('_')):
            return 'banned'
        is_vague = record['style'] in _VAGUE_STYLES and _VAGUE_WORDS & set(name.split('_'))
        return 'vague' if is_vague else None
    return 'taken' if reply in taken or is_padded(reply, taken) else 'invalid'


def _simple(record, taken, log):
    name = record.get('simple')
    if not name or name in taken:
        return None
    if log:
        log(f'{record["key"]} -> {name} (0s)')
    return name


def _with_prefix(record, name):
    prefix = record.get('prefix')
    words = name.split('_')
    if not prefix or prefix in words:
        return name
    return f'{prefix}_{words[0]}_PATTERN'


def _with_rejected(prompt, rejected):
    if not rejected:
        return prompt
    names = ', '.join(rejected)
    return f'{prompt}\nRejected: {names}. Add a word from the parameters or the code.'


def _prompt_of(record, taken, generate, entry):
    avoid = ', '.join(sorted(taken & record['seen']))
    if 'question' not in record:
        return record['prompt'](avoid)
    description = generate(record['question'], 0, max_tokens=DESCRIPTION_TOKENS)
    entry['description'] = description
    return record['prompt'](avoid, description)


def _ask(record, taken, generate, entry):
    prompt = _prompt_of(record, taken, generate, entry)
    rejected = []
    spare = None
    for attempt in range(ATTEMPTS):
        asked = _with_rejected(prompt, rejected)
        reply = generate(asked, attempt)
        name = _VALIDATORS[record['style']](reply, taken)
        rejection = _rejection(record, reply, name, taken)
        entry['attempts'].append({'prompt': asked, 'reply': reply, 'rejected': rejection})
        if not rejection:
            return name
        if rejection == 'weak':
            break
        if rejection == 'vague':
            spare = spare or name
        if rejection in ('taken', 'vague', 'example') and reply not in rejected:
            rejected.append(reply)
    return spare


def _timed_ask(record, taken, generate, log, entry):
    started = time.monotonic()
    name = _ask(record, taken, generate, entry) or _fallback(record, taken)
    name = name and _with_prefix(record, name)
    if log:
        seconds = time.monotonic() - started
        log(f'{record["key"]} -> {name or "no name"} ({seconds:.0f}s)')
    return name


def _choose(source, record, taken, generate, log):
    entry = {'code': record['key'], 'source': 'mechanical', 'attempts': []}
    name = _mechanical(record, source, taken)
    if not name:
        entry['source'] = 'simple'
        name = _simple(record, taken, log)
    if not name:
        entry['source'] = 'model'
        name = _timed_ask(record, taken, generate, log, entry)
    return name, {**entry, 'name': name}


def _name(source, records, generate, *, log, trace):
    """Every rule takes its names from one list."""
    names = {}
    taken = taken_names(source)
    own = taken - taken_names('')
    for record in records:
        key = record['key']
        if key in names:
            continue
        record['seen'] = own
        name, entry = _choose(source, record, taken, generate, log)
        if trace:
            trace(entry)
        if name:
            names[key] = name
            taken.add(name)
            own.add(name)
    return names


def _run(source, names, *, fix, is_test):
    rules = {PLUGIN.name: ['on', {'names': names, 'is_fix': fix, 'is_test': is_test}]}
    return splin(source, fix=fix, plugins=[PLUGIN], rules=rules)


def nezumi(source, *, fix, generate, **options):
    """'generate(prompt, attempt)' is the reply of the model."""
    is_test = options.get('is_test', False)
    found = _find(source, is_test=is_test)
    names = _name(source, found, generate, log=options.get('log'), trace=options.get('trace'))
    _, places = _run(source, names, fix=False, is_test=is_test)
    if not fix or not places:
        return source, places
    code, _ = _run(source, names, fix=True, is_test=is_test)
    return code, places
