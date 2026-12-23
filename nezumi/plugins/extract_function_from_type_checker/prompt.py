def build_prompt(context, source, avoid):
    return '\n'.join(
        (
            "Name the Python lambda passed to 'createTypeChecker' below.",
            'It returns True or False to decide whether a node matches.',
            'Name it like a predicate in snake_case, starting with is_, has_ or can_.',
            'Examples: is_known_method, has_name, is_import.',
            f'Context: {context}',
            f'Lambda: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
