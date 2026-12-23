def build_question(source):
    return f'In one short sentence, what text does the Python regular expression {source} match?'


_EXAMPLES = (
    "Examples: 'one or more slashes' is MULTIPLE_SLASHES_PATTERN, "
    "'a digit at the start' is LEADING_DIGIT_PATTERN, "
    "'a word in quotes' is QUOTED_WORD_PATTERN."
)


def build_prompt(context, description, avoid):
    return '\n'.join(
        (
            f'Code: {context}',
            f'The regular expression in this code matches: {description}',
            _EXAMPLES,
            'Name a constant for it in UPPER_CASE, ending with _PATTERN, '
            '2 words that say what is matched in this code.',
            f'These names are taken, pick a different one: {avoid}.',
            'Reply with the identifier only.',
        )
    )
