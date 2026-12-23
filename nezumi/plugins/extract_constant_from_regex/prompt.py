def build_prompt(context, source, avoid):
    return '\n'.join(
        (
            'Name a Python constant that holds the compiled regular expression below.',
            'The name says what the expression finds, in UPPER_CASE, and ends with _PATTERN.',
            "Examples: r'\\d{4}-\\d{2}' is MONTH_PATTERN, r'\\s+' is SPACES_PATTERN.",
            f'Context: {context}',
            f'Regular expression: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
