import contextlib
import io
import json
import os
import tempfile
from pathlib import Path

from tapify import stub, test

from nezumi.cli import main

SOURCE = 'kept = filter(lambda x: x > 1, items)\n'


class _Terminal(io.StringIO):
    def isatty(self):
        return True


@contextlib.contextmanager
def _environment(**variables):
    previous = dict(os.environ)
    for name in ('CI', 'NO_COLOR', 'SPLIN_PROGRESS_BAR', 'SPLIN_PROGRESS_BAR_COLOR'):
        os.environ.pop(name, None)
    os.environ.update(variables)
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(previous)


def _bar_of(args=(), *, stream=io.StringIO, **variables):
    with _environment(**variables):
        _code, output, _files = _run([*args], {'a.py': SOURCE}, stream=stream)
    return output


def _run(args, files=None, *, stream=io.StringIO):
    out, err = io.StringIO(), stream()
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as directory:
        os.chdir(directory)
        try:
            for name, source in (files or {}).items():
                Path(name).parent.mkdir(parents=True, exist_ok=True)
                Path(name).write_text(source)
            code = main(args, out=out, err=err, generate=stub().returns('get_positive'))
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
    t.ok('get_positive' in output)
    t.end()


@test('nezumi: cli: fix: file and exit code')
def _(t):
    code, _output, files = _run(['a.py', '--fix', '-f', 'dump'], {'a.py': SOURCE})
    t.ok(code == 0 and 'def get_positive' in files['a.py'])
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


@test('nezumi: cli: progress bar outside of CI')
def _(t):
    output = _bar_of()
    t.ok('█' in output)
    t.end()


@test('nezumi: cli: no progress bar on CI')
def _(t):
    output = _bar_of(CI='1')
    t.not_ok('█' in output)
    t.end()


@test('nezumi: cli: CI: the places are printed')
def _(t):
    output = _bar_of(CI='1')
    t.ok('get_positive' in output)
    t.end()


@test('nezumi: cli: CI: a named formatter wins')
def _(t):
    output = _bar_of(['-f', 'progress_bar'], CI='1')
    t.ok('█' in output)
    t.end()


@test('nezumi: cli: progress bar has the color of ningen')
def _(t):
    output = _bar_of(stream=_Terminal)
    t.ok('38;2;124;58;237m' in output)
    t.end()


@test('nezumi: cli: the color of the progress bar can be changed')
def _(t):
    output = _bar_of(stream=_Terminal, SPLIN_PROGRESS_BAR_COLOR='#000000')
    t.ok('38;2;0;0;0m' in output)
    t.end()


@test('nezumi: cli: several paths')
def _(t):
    files = {'a.py': SOURCE, 'b.py': SOURCE, 'c.py': SOURCE}
    _code, _output, found = _run(['a.py', 'b.py', 'c.py', '--fix', '-f', 'dump'], files)
    t.ok(all('def get_' in source for source in found.values()))
    t.end()


@test('nezumi: cli: test files keep the def next to the place')
def _(t):
    source = 'def f(a):\n    return map(lambda x: a[x], a)\n'
    names = ['a.spec.py', 'a_test.py', 'test_a.py', 'conftest.py', 'tests/a.py']
    _code, _output, found = _run(['.', '--fix', '-f', 'dump'], dict.fromkeys(names, source))
    t.ok(all('\n    def get_' in code for code in found.values()))
    t.end()


def _log_of(**env):
    err = io.StringIO()
    names = ('CI', 'SPLIN_PROGRESS_BAR_COLOR')
    old = {name: os.environ.pop(name, None) for name in names}
    os.environ.update(env)
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as directory:
        os.chdir(directory)
        try:
            Path('a.py').write_text(SOURCE)
            main(['a.py'], out=io.StringIO(), err=err, generate=stub().returns('get_positive'))
        finally:
            os.chdir(previous)
            os.environ.pop('CI', None)
            os.environ.update({name: value for name, value in old.items() if value is not None})
    return err.getvalue()


@test('nezumi: cli: CI: log of the model')
def _(t):
    t.ok('nezumi: a.py: lambda x: x > 1 -> ' in _log_of(CI='1'))
    t.end()


@test('nezumi: cli: no CI: no log')
def _(t):
    t.not_ok('nezumi: a.py: lambda' in _log_of())
    t.end()


@test('nezumi: cli: trace: a JSON line for every name')
def _(t):
    files = {'a.py': SOURCE, '.nezumi-trace.jsonl': 'old\n'}
    _code, _output, found = _run(['a.py', '--trace', '-f', 'dump'], files)
    lines = [json.loads(line) for line in found['.nezumi-trace.jsonl'].splitlines()]
    result = [(line['path'], line['name']) for line in lines]
    expected = [('a.py', 'get_positive')]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: cli: no trace without the flag')
def _(t):
    files = {'a.py': SOURCE, '.nezumi-trace.jsonl': 'old\n'}
    _code, _output, found = _run(['a.py', '-f', 'dump'], files)
    result = found['.nezumi-trace.jsonl']
    expected = 'old\n'
    t.equal(result, expected)
    t.end()
