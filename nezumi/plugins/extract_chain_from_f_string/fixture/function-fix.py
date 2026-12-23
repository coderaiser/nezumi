def get(base):
    """doc"""

    # build
    normalized_base = base.strip().lower()
    return f'{normalized_base!r:>10}/api'
