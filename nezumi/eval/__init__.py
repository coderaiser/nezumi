from nezumi import nezumi
from nezumi.eval.authors import AUTHORS
from nezumi.eval.cases import CASES
from nezumi.eval.holdout import FRESH, HOLDOUT
from nezumi.eval.real import REAL
from nezumi.model.session import create_generate

_NO_NAME = 'no name'


def report(results):
    bad = [_line(name, case) for name, is_good, case in results if not is_good]
    good = len(results) - len(bad)
    total = f'{good} of {len(results)} names are good'
    left = sum(name is None for name, _is_good, _case in results)
    if left:
        total = f'{total}, {left} left as is'
    return '\n'.join((*bad, total))


def named(source, generate):
    """False when the model is not asked, None when it gives no name."""
    lines = []
    nezumi(source, fix=False, generate=generate, log=lines.append)
    if not lines:
        return False
    name = lines[0].rpartition(' -> ')[2].rpartition(' (')[0]
    return None if name == _NO_NAME else name


def evaluate(cases, generate):
    found = []
    for source, names in cases:
        name = named(source, generate)
        found.append((name, name in names, (source, names)))
    return found


def _line(name, case):
    source, names = case
    place = source.strip().splitlines()[-1].strip()
    return f'{name or _NO_NAME}, not one of {", ".join(names)}: {place}'


_SETS = (
    ('main', CASES),
    ('holdout', HOLDOUT),
    ('fresh', FRESH),
    ('real', REAL),
    ('authors', AUTHORS),
)


def main(*, sets=_SETS, generate=None, write=print):
    generate = generate or create_generate()
    for title, cases in sets:
        write(f'{title}:\n{report(evaluate(cases, generate))}')
