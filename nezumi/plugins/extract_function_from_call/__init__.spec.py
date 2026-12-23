from splin.test import create_test

from nezumi.plugins import PLUGIN

test = create_test(__file__, PLUGIN)

NAME = 'nezumi/extract-function-from-call'
NAMES = {
    'names': {
        'lambda x: x > 0': 'is_positive',
        'lambda u: u.age': 'get_age',
        'lambda id, pid: (id, pid)': 'create_id_pid_tuple',
        'lambda x: (x.name, x)': 'create_entry',
    }
}


@test(f'{NAME}: transform: filter')
def _(t):
    t.transform_with_options('filter', NAMES)
    t.end()


@test(f'{NAME}: transform: key of sort and min, one def')
def _(t):
    t.transform_with_options('sort', NAMES)
    t.end()


@test(f'{NAME}: transform: negation to filterfalse, import after imports')
def _(t):
    t.transform_with_options('negation', {'names': {'lambda a: not is_space(a)': 'filterfalse'}})
    t.end()


@test(f'{NAME}: transform: negation without imports, one import')
def _(t):
    names = {
        'lambda a: not is_space(a)': 'filterfalse',
        'lambda b: not is_dot(b)': 'filterfalse',
    }
    t.transform_with_options('negation-no-import', {'names': names})
    t.end()


@test(f'{NAME}: transform: negation, filterfalse is imported')
def _(t):
    t.transform_with_options(
        'negation-imported', {'names': {'lambda a: not is_space(a)': 'filterfalse'}}
    )
    t.end()


@test(f'{NAME}: transform: tuple')
def _(t):
    t.transform_with_options('tuple', NAMES)
    t.end()


@test(f'{NAME}: transform: entry')
def _(t):
    t.transform_with_options('entry', NAMES)
    t.end()


@test(f'{NAME}: transform: multiline body gets parentheses')
def _(t):
    names = {'lambda x: x.is_file()\n    and x.exists()': 'is_present'}
    t.transform_with_options('multiline', {'names': names})
    t.end()


@test(f'{NAME}: no transform: no name')
def _(t):
    t.no_transform('filter')
    t.end()


@test(f'{NAME}: transform: import goes above the code')
def _(t):
    names = {'lambda a: not f(a)': 'filterfalse'}
    t.transform_with_options('negation-compound', {'names': names})
    t.end()


@test(f'{NAME}: no report: a def cannot replace the lambda')
def _(t):
    t.no_report('not-movable')
    t.end()


@test(f'{NAME}: no report: not a target')
def _(t):
    t.no_report('not-target')
    t.end()


@test(f'{NAME}: report: negation is a replacement')
def _(t):
    message = "Inline lambda passed to 'filter': replace with 'filterfalse(is_space, ...)'"
    names = {'lambda a: not is_space(a)': 'filterfalse'}
    t.report_with_options('negation', message, {'names': names})
    t.end()


@test(f'{NAME}: transform: replacement of re.sub')
def _(t):
    names = {'lambda found: found.group().upper()': 'replace_upper'}
    t.transform_with_options('re-sub', {'names': names})
    t.end()


@test(f'{NAME}: transform: reduce')
def _(t):
    t.transform_with_options('reduce', {'names': {'lambda acc, x: acc * x': 'multiply_pair'}})
    t.end()


@test(f'{NAME}: transform: groupby')
def _(t):
    t.transform_with_options('groupby', NAMES)
    t.end()


@test(f'{NAME}: no report: methods of other objects')
def _(t):
    t.no_report('other-sub')
    t.end()


@test(f'{NAME}: no report: a key that reads a local stays')
def _(t):
    t.no_report('key-local')
    t.end()


@test(f'{NAME}: no transform: a key that reads a local stays, even with a name')
def _(t):
    names = {'lambda item: table.position(item)': 'get_position'}
    t.no_transform_with_options('key-local', {'names': names})
    t.end()
