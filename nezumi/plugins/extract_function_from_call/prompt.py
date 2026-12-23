_PREDICATE = (
    'It returns True or False. Name it like a predicate, starting with is_, has_ or can_. '
    'Examples: is_positive, has_owner.'
)
_KEY = 'It returns the key to order by. Examples: get_age, get_name.'
_GUIDANCE = {
    'filter': _PREDICATE,
    'map': (
        'It transforms each item. It is not a predicate: never start with is_, has_ or can_. '
        'Examples: to_label, extract_id, format_date.'
    ),
    'sorted': _KEY,
    'sort': _KEY,
    'min': _KEY,
    'max': _KEY,
}


def build_prompt(method, context, source, avoid):
    return '\n'.join(
        (
            f"Name the Python lambda passed to '{method}' below.",
            _GUIDANCE[method],
            'The name is in snake_case, the verb comes first: check_path, never path_check.',
            f'Context: {context}',
            f'Lambda: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
