first = groupby(users, lambda u: u.age)
second = itertools.groupby(users, key=lambda u: u.age)
