def create_entry(x):
    return (x.name, x)


names = dict(map(create_entry, items))
