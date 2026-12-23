def get(table, found):
    return sorted(found, key=lambda item: table.position(item))
