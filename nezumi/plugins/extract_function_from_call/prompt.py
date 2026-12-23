_PREDICATE = (
    'It returns True or False. Name it like a predicate, starting with is_, has_ or can_. '
    "Examples: 'lambda x: x > 0' is is_positive, 'lambda u: u.owner' is has_owner."
)
_KEY = (
    'It returns the value to order by. The name starts with get_ and says what that value is: '
    'the result of the last call or attribute, not the object it is taken from. '
    'Examples: for "u: u.age" answer get_age, for "x: store.price(x.id)" answer get_price.'
)
_GUIDANCE = {
    'filter': _PREDICATE,
    'map': (
        'It transforms each item. It is not a predicate: never start with is_, has_ or can_. '
        "Examples: 'lambda x: x.id' is extract_id, 'lambda v: v * factor' is scale_value."
    ),
    'sorted': _KEY,
    'sort': _KEY,
    'min': _KEY,
    'max': _KEY,
    'groupby': _KEY,
    'sub': (
        'It returns the text that replaces a match. '
        "Examples: 'lambda m: m.group().upper()' is replace_upper."
    ),
    'subn': 'It returns the text that replaces a match. Examples: replace_upper, replace_space.',
    'reduce': (
        'It combines the result so far with the next item. '
        "Examples: 'lambda a, b: a * b' is multiply_pair, 'lambda a, b: a | b' is merge_pair."
    ),
}


def build_prompt(method, context, source, avoid):
    return '\n'.join(
        (
            f"Name the Python lambda passed to '{method}' below.",
            _GUIDANCE[method],
            'The name is in snake_case and starts with a verb.',
            f'Context: {context}',
            f'Lambda: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
