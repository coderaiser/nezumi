def _visible_len(text):
    return sum((2 if unicodedata.east_asian_width(char) in 'WF' or ord(char) > 65535 else 1 for char in text))
