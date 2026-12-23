def bar_line(ratio, label, width, paint=lambda _code, text: text):
    avail = width - 1
    size = max(MIN_BAR_WIDTH, min(BAR_WIDTH, avail - 3 - 1 - 6))
    room = avail - (3 + size + 1 + 6 + 2)
    filled = int(size * ratio)
    body = paint('32', '█' * filled) + paint('2', '░' * (size - filled))
    suffix = f'  {short(label, room)}' if label and room >= 8 else ''
    return f'   {body} {ratio * 100:5.1f}%{suffix}'
