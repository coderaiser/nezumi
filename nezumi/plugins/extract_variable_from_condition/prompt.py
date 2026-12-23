def build_prompt(context, source, avoid):
    return '\n'.join(
        (
            f'Name a Python boolean variable for the condition: {source}',
            "Read it carefully: 'now > end' means the time is over.",
            "Examples: 'now > end' is is_expired, 'not items' is is_empty, "
            "'age >= 18 and passport' is can_vote.",
            'The name starts with is_, has_, can_ or should_.',
            f'Context: {context}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
