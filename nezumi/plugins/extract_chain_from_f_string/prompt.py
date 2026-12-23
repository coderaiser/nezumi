def build_prompt(context, source, avoid):
    return '\n'.join(
        (
            'Name a Python variable that holds the value of the chain inside of the f-string.',
            'It is a derived value, not a predicate: never start with is_, has_ or can_.',
            'Pick a short, concrete noun in snake_case. Examples: base_name, parent_path, query.',
            f'Context: {context}',
            f'Expression: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
