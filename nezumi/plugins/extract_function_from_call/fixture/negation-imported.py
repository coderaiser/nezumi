from itertools import filterfalse

words = filter(lambda a: not is_space(a), items)
