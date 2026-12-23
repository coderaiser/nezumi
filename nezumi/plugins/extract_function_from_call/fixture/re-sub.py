import re

text = re.sub(r'a', lambda found: found.group().upper(), source)
