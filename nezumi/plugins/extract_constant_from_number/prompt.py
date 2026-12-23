def build_prompt(context, source, number, avoid):
    return '\n'.join(
        (
            f'Name a Python constant for the number {number} in the comparison below.',
            'The name says what the number means, not its value.',
            'Name it in UPPER_CASE.',
            "Examples: 'age >= 18' is ADULT_AGE, 'retries > 5' is MAX_RETRIES.",
            f'Context: {context}',
            f'Comparison: {source}',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
