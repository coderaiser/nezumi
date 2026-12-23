def get_age(u):
    return u.age


def get(users):
    users.sort(key=get_age)
    return min(users, key=get_age)
