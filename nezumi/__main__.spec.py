import sys

from tapify import test

from nezumi.__main__ import main


@test('nezumi: main: exit code')
def _(t):
    previous = sys.argv
    sys.argv = ['nezumi', '--hello']
    try:
        code = main()
    finally:
        sys.argv = previous
    t.equal(code, 2)
    t.end()
