def send(user):
    # who can get mail
    if user.email and user.is_active and not user.banned:
        notify(user)
