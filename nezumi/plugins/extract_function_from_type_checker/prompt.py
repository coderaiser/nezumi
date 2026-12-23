_GUIDANCE = {
    'function': (
        'It returns True or False to decide whether a node matches.\n'
        'Name it like a predicate in snake_case, starting with is_, has_ or can_.\n'
        "Examples: 'lambda func: func.value in METHODS' is is_known_method, "
        "'lambda node: node.name' is has_name."
    ),
    'getter': (
        'It returns a value as it is, it does not decide anything.\n'
        'Name it in snake_case, starting with get_, after the value it returns.\n'
        'Examples: for "node, state: state" answer get_state, '
        'for "path: path.node" answer get_node.'
    ),
}


def build_prompt(style, context, source, avoid):
    return '\n'.join(
        (
            "Name the Python lambda passed to 'createTypeChecker' below.",
            _GUIDANCE[style],
            f'Context: {context}',
            f'Lambda: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
