total = reduce(lambda acc, x: acc * x, items)
other = functools.reduce(lambda acc, x: acc * x, items, 1)
