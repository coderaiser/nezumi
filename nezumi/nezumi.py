import time

from splin import splin

from nezumi.names import (
    constant_name,
    function_name,
    getter_name,
    is_padded,
    pattern_name,
    taken_names,
    unique_name,
    variable_name,
)
from nezumi.plugins import PLUGIN
from nezumi.plugins._imports import FILTERFALSE, FILTERFALSE_IMPORT

ATTEMPTS = 10
DESCRIPTION_TOKENS = 60
_VALIDATORS = {
    'function': function_name,
    'getter': getter_name,
    'variable': variable_name,
    'constant': constant_name,
    'pattern': pattern_name,
}


def _find(source):
    _, places = splin(source, fix=False, plugins=[PLUGIN])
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


def _prompt_of(record, taken, generate):
    avoid = ', '.join(sorted(taken & record['seen']))
    if 'question' not in record:
        return record['prompt'](avoid)
    description = generate(record['question'], 0, max_tokens=DESCRIPTION_TOKENS)
    return record['prompt'](avoid, description)


def _ask(record, taken, generate):
    prompt = _prompt_of(record, taken, generate)
    rejected = []
    for attempt in range(ATTEMPTS):
        reply = generate(_with_rejected(prompt, rejected), attempt)
        name = _VALIDATORS[record['style']](reply, taken)
        if name and record.get('banned') not in name.split('_'):
            return name
        if (reply in taken or is_padded(reply, taken)) and reply not in rejected:
            rejected.append(reply)
    return None


def _timed_ask(record, taken, generate, log):
    started = time.monotonic()
    name = _ask(record, taken, generate) or _fallback(record, taken)
    name = name and _with_prefix(record, name)
    if log:
        seconds = time.monotonic() - started
        log(f'{record["key"]} -> {name or "no name"} ({seconds:.0f}s)')
    return name


def _name(source, records, generate, log):
    """Every rule takes its names from one list."""
    names = {}
    taken = taken_names(source)
    own = taken - taken_names('')
    for record in records:
        key = record['key']
        if key in names:
            continue
        record['seen'] = own
        name = _mechanical(record, source, taken) or _simple(record, taken, log)
        name = name or _timed_ask(record, taken, generate, log)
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
    found = _find(source)
    names = _name(source, found, generate, options.get('log'))
    _, places = _run(source, names, fix=False, is_test=is_test)
    if not fix or not places:
        return source, places
    code, _ = _run(source, names, fix=True, is_test=is_test)
    return code, places
