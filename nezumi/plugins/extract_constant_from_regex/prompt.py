def build_question(source):
    return f'In one short sentence, what text does the Python regular expression {source} match?'


def build_prompt(description, avoid):
    return '\n'.join(
        (
            f'A regular expression matches this: {description}',
            'Name a constant for it in UPPER_CASE, ending with _PATTERN, 2 to 4 words.',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
