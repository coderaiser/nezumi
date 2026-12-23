a = ok and f'{x.b().c()}'
b = f'{x.b().c()}' if ok else ''
b = '' if ok else f'{x.b().c()}'
c = [f'{x.b().c()}' for x in items]
d = lambda x: f'{x.b().c()}'
e = value < other < f'{x.b().c()}'
assert ok, f'{x.b().c()}'
f = (y := 1) and g(f'{y.b().c()}')
h = 1; i = f'{h.b().c()}'
while f'{x.b().c()}':
    pass
if ok: j = f'{x.b().c()}'


class A:
    k = f'{x.b().c()}'
