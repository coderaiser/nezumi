import io

from tapify import test

from nezumi.model.progress import create_progress_class


def _bar(out, total=100):
    return create_progress_class(out)(total=total)


@test('nezumi: progress: percent once')
def _(t):
    out = io.StringIO()
    bar = _bar(out, 1000)
    bar.update(500)
    bar.update(1)
    written = out.getvalue()
    bar.close()
    expected = '\rnezumi: downloading model... 50%'
    t.equal(written, expected)
    t.end()


@test('nezumi: progress: close ends the line')
def _(t):
    out = io.StringIO()
    with _bar(out) as bar:
        bar.update(100)

    t.ok(out.getvalue().endswith('100%\n'))
    t.end()


@test('nezumi: progress: unknown size')
def _(t):
    out = io.StringIO()
    bar = _bar(out, None)
    bar.update(1)
    bar.close()
    t.not_ok(out.getvalue())
    t.end()
