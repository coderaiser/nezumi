def send(user):
    # who can get mail
    can_get_mail = user.email and user.is_active and not user.banned
    if can_get_mail:
        notify(user)
