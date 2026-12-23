def multiply_pair(acc, x):
    return acc * x


total = reduce(multiply_pair, items)
other = functools.reduce(multiply_pair, items, 1)
