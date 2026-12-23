def short(text, room):
    text = str(text)
    if len(text) <= room:
        return text
    if room < 5:
        return text[:room]
    keep = room - 1
    head = keep // 2
    return text[:head] + '…' + text[-(keep - head):]
