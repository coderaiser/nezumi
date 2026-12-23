def compact_size(size):
    value = float(size)
    unit = 0
    while value >= KILO and unit < len(UNITS) - 1:
        value /= KILO
        unit += 1
    if unit == 0:
        return f'{int(value)}B'
    return f'{value:.1f}{UNITS[unit]}' if value < 10 else f'{value:.0f}{UNITS[unit]}'
