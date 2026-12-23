def get(users):
    def get_age(u):
        return u.age

    users.sort(key=get_age)
    return min(users, key=get_age)
