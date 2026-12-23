def get_age(u):
    return u.age


first = groupby(users, get_age)
second = itertools.groupby(users, key=get_age)
