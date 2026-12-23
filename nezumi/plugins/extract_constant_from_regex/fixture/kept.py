import re

a = re.match(pattern, text)
b = re.match(r'a', text, re.I)
c = re.sub(r'a', 'b', text, flags=re.I)
d = re.escape('a')
e = other.match('a', text)
f = re.match(f'{x}', text)
g = re.split(r'a', text, 0, re.I)
h = re.sub(r'a', 'b', text, 0, re.I)
i = re.search(*parts)
