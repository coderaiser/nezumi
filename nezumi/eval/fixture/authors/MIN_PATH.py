def _detail(item, room, look, lead=()):
    head = [] if item.ok else [item.reason]
    head += lead
    tail = [f"keep {', '.join(item.kept)}"] if look.verbose and item.kept else []
    path = tilde(item.path, look.home) if look.verbose and item.path else ''
    path_room = room - len(GAP.join(head + tail)) - len(GAP) * bool(head or tail)
    path = short_left(path, path_room) if path_room >= 8 else ''
    return short(GAP.join((part for part in [*head, path, *tail] if part)), room)
