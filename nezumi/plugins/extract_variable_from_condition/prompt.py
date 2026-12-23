def build_prompt(context, source, avoid):
    return '\n'.join(
        (
            'Code:',
            context,
            f'Name a Python boolean variable for the condition: {source}',
            'Look at what the code does when the condition is True. In a few words, why? '
            'Turn the answer into one snake_case name.',
            "Examples: 'x is None or x < 0' then 'return False' is is_invalid, "
            "'in_class or not writable or is_public' then 'return False' is is_protected, "
            "'now > end and not forever' is is_expired.",
            'The name starts with is_, has_, can_ or should_.',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
