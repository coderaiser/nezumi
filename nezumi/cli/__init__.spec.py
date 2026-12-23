import io
import os
import tempfile
from pathlib import Path

from tapify import stub, test

from nezumi.cli import main

SOURCE = 'kept = filter(lambda x: x > 0, items)\n'


def _run(args, files=None):
    out, err = io.StringIO(), io.StringIO()
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as directory:
        os.chdir(directory)
        try:
            for name, source in (files or {}).items():
                Path(name).parent.mkdir(parents=True, exist_ok=True)
                Path(name).write_text(source)
            code = main(args, out=out, err=err, generate=stub().returns('is_positive'))
            found = {name: Path(name).read_text() for name in files or {}}
        finally:
            os.chdir(previous)
    return code, out.getvalue() + err.getvalue(), found


@test('nezumi: cli: report: exit code')
def _(t):
    code, _output, _files = _run(['-f', 'dump'], {'a.py': SOURCE})
    t.equal(code, 1)
    t.end()


@test('nezumi: cli: report: output')
def _(t):
    _code, output, _files = _run(['.', '-f', 'dump'], {'a.py': SOURCE})
    t.ok('is_positive' in output)
    t.end()


@test('nezumi: cli: fix: file and exit code')
def _(t):
    code, _output, files = _run(['a.py', '--fix', '-f', 'dump'], {'a.py': SOURCE})
    t.ok(code == 0 and 'def is_positive' in files['a.py'])
    t.end()


@test('nezumi: cli: fixture directory is skipped')
def _(t):
    code, _output, _files = _run(['.', '-f', 'dump'], {'fixture/a.py': SOURCE})
    t.equal(code, 0)
    t.end()


@test('nezumi: cli: a named fixture is linted')
def _(t):
    code, _output, _files = _run(['fixture/a.py', '-f', 'dump'], {'fixture/a.py': SOURCE})
    t.equal(code, 1)
    t.end()


@test('nezumi: cli: a parse error does not stop the run')
def _(t):
    files = {'a.py': 'def (\n', 'b.py': SOURCE}
    code, output, _files = _run(['-f', 'dump'], files)
    t.ok(code == 1 and 'nezumi: a.py:' in output)
    t.end()


@test('nezumi: cli: default formatter')
def _(t):
    code, _output, _files = _run([], {'a.py': 'a = 1\n'})
    t.equal(code, 0)
    t.end()


@test('nezumi: cli: no files')
def _(t):
    code, output, _files = _run(['missing'])
    t.ok(code == 3 and 'missing' in output)
    t.end()


@test('nezumi: cli: unknown formatter')
def _(t):
    code, _output, _files = _run(['-f', 'hello'])
    t.equal(code, 5)
    t.end()


@test('nezumi: cli: invalid option')
def _(t):
    code, _output, _files = _run(['--hello'])
    t.equal(code, 2)
    t.end()


@test('nezumi: cli: help')
def _(t):
    _code, output, _files = _run(['-h'])
    t.ok(output.startswith('Usage: nezumi'))
    t.end()


@test('nezumi: cli: version')
def _(t):
    _code, output, _files = _run(['-v'])
    t.ok(output.startswith('v'))
    t.end()
