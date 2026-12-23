a = [filter(lambda x: x > n, items) for n in numbers]
b = {n: sorted(items, key=lambda x: x[n]) for n in numbers}
c = lambda n: filter(lambda x: x > n, items)


class A:
    d = sorted(items, key=lambda x: x.age)


class B: e = sorted(items, key=lambda x: x.age)


def f(a): return sorted(a, key=lambda x: a[x])


g = sorted(items, key=lambda x, y=1: x)
h = filter(lambda x: (yield), items)
