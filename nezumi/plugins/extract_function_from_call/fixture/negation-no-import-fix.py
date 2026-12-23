from itertools import filterfalse

words = filterfalse(is_space, items)
left = filterfalse(is_dot, items)
