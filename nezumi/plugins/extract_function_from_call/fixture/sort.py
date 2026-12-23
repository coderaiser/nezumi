def get(users):
    users.sort(key=lambda u: u.age)
    return min(users, key=lambda u: u.age)
