import argparse
import contextlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

from splin.babel import ParseError
from splin.cli.get_files import NoFilesError, get_files
from splin.formatter import FileEvent, UnknownFormatterError, create_formatter

from nezumi.model.session import create_generate
from nezumi.nezumi import nezumi

OK = 0
FOUND = 1
INVALID_OPTION = 2
NO_FILES = 3
NO_FORMATTER = 5

PURPLE = '#7C3AED'
TRACE = '.nezumi-trace.jsonl'

HELP = """Usage: nezumi [options] [path]

Options:
  -h, --help          print the help
  -v, --version       print the version
  -f, --format NAME   a splin formatter (default: progress_bar, stream on CI)
      --fix           apply the fixes
      --trace         write the prompts and replies to .nezumi-trace.jsonl
"""


class _InvalidOptionError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise _InvalidOptionError(message)


def _parse(argv):
    parser = _Parser(prog='nezumi', add_help=False)
    parser.add_argument('-h', '--help', action='store_true')
    parser.add_argument('-v', '--version', action='store_true')
    parser.add_argument('-f', '--format')
    parser.add_argument('--fix', action='store_true')
    parser.add_argument('--trace', action='store_true')
    parser.add_argument('paths', nargs='*')
    return parser.parse_intermixed_args(argv)


def _files_of(argument):
    """The fixtures of a directory are the input of specs, they must not change."""
    found = get_files([argument])
    root = Path(argument)
    if root.is_file():
        return found
    base = root if root.is_dir() else Path()
    return [path for path in found if 'fixture' not in path.relative_to(base).parts]


def _collect(paths):
    files = []
    for argument in paths:
        files += [path for path in _files_of(argument) if path not in files]
    return files


def _is_test(path):
    name = path.name
    if name.endswith(('.spec.py', '_spec.py', '_test.py')) or name.startswith('test_'):
        return True
    return name == 'conftest.py' or 'tests' in path.parts


def _log_of(path, err):
    """A run on CI is long and has no progress bar."""
    if not os.environ.get('CI'):
        return None

    def log(line):
        err.write(f'nezumi: {path}: {line}\n')
        err.flush()

    return log


def _trace_of(path, file):
    if not file:
        return None

    def trace(entry):
        file.write(json.dumps({'path': str(path), **entry}, ensure_ascii=False) + '\n')
        file.flush()

    return trace


def _lint(files, *, formatter, out, err, trace_file, **options):
    errors_count = files_count = 0
    for index, path in enumerate(files):
        source, places = '', []
        try:
            source = path.read_bytes().decode()
            log = _log_of(path, err)
            trace = _trace_of(path, trace_file)
            code, places = nezumi(source, is_test=_is_test(path), log=log, trace=trace, **options)
            if code != source:
                path.write_bytes(code.encode())
        except (ParseError, UnicodeDecodeError, OSError) as error:
            err.write(f'nezumi: {path}: {error}\n')
        errors_count += len(places)
        files_count += bool(places)
        event = FileEvent(
            name=str(path),
            source=source,
            places=places,
            index=index,
            count=len(files),
            files_count=files_count,
            errors_count=errors_count,
        )
        text = formatter.report(event)
        if text:
            out.write(text)
    return errors_count


def _formatter_of(name, *, stream, colors):
    default = 'stream' if os.environ.get('CI') else 'progress_bar'
    formatter = create_formatter(name or default, stream=stream, colors=colors)
    if hasattr(formatter, 'color'):
        formatter.color = os.environ.get('SPLIN_PROGRESS_BAR_COLOR', PURPLE)
    return formatter


def main(argv, *, out=None, err=None, generate=None):
    out = out or sys.stdout
    err = err or sys.stderr
    try:
        args = _parse(argv)
    except _InvalidOptionError as error:
        err.write(f'nezumi: {error}\n')
        return INVALID_OPTION
    if args.help:
        out.write(HELP)
        return OK
    if args.version:
        out.write(f'v{version("nezumi")}\n')
        return OK
    colors = getattr(out, 'isatty', lambda: False)() and 'NO_COLOR' not in os.environ
    try:
        formatter = _formatter_of(args.format, stream=err, colors=colors)
        files = _collect(args.paths or ['.'])
    except UnknownFormatterError as error:
        err.write(f'nezumi: Unknown formatter: {error}\n')
        return NO_FORMATTER
    except NoFilesError as error:
        err.write(f"nezumi: No files matching the pattern '{error}' were found\n")
        return NO_FILES
    with Path(TRACE).open('w') if args.trace else contextlib.nullcontext() as trace_file:
        found = _lint(
            files,
            fix=args.fix,
            formatter=formatter,
            out=out,
            err=err,
            trace_file=trace_file,
            generate=generate or create_generate(),
        )
    return FOUND if found and not args.fix else OK
