import io
import logging

from tapify import stub, test

from nezumi.model.ensure_model import FILENAME, REPO_ID, ensure_model


@test('nezumi: model: cached: no download')
def _(t):
    download = stub()
    ensure_model(find=stub().returns('/cache/model.gguf'), download=download)
    t.not_called(download)
    t.end()


@test('nezumi: model: cached: path')
def _(t):
    path = ensure_model(find=stub().returns('/cache/model.gguf'))
    expected = '/cache/model.gguf'
    t.equal(path, expected)
    t.end()


@test('nezumi: model: download')
def _(t):
    calls = []

    def download(repo_id, filename, tqdm_class):
        calls.append((repo_id, filename))
        return '/cache/new.gguf'

    path = ensure_model(find=stub().returns(None), download=download)
    expected = ['/cache/new.gguf', [(REPO_ID, FILENAME)]]
    t.deep_equal([path, calls], expected)
    t.end()


def _logged(message):
    records = []

    class Records(logging.Handler):
        def emit(self, record):
            records.append(record)

    handler = Records()
    logger = logging.getLogger('huggingface_hub.utils._http')
    propagate, logger.propagate = logger.propagate, False
    logger.addHandler(handler)

    def download(repo_id, filename, tqdm_class):
        logger.warning(message)
        return '/cache/new.gguf'

    try:
        ensure_model(find=stub().returns(None), download=download)
    finally:
        logger.removeHandler(handler)
        logger.propagate = propagate
    return len(records)


@test('nezumi: model: download: no warning about the token')
def _(t):
    result = _logged('Warning: You are sending unauthenticated requests to the HF Hub.')
    t.equal(result, 0)
    t.end()


@test('nezumi: model: download: other warnings stay')
def _(t):
    result = _logged('the disk is almost full')
    t.equal(result, 1)
    t.end()


def _download_log(is_ci):
    err = io.StringIO()
    download = stub().returns('/cache/new.gguf')
    ensure_model(find=stub().returns(None), download=download, err=err, is_ci=is_ci)
    return err.getvalue()


@test('nezumi: model: download: CI: a line before it starts')
def _(t):
    result = _download_log(True)
    expected = 'nezumi: downloading the model, 2.4 GB\n'
    t.equal(result, expected)
    t.end()


@test('nezumi: model: download: no CI: the bar is enough')
def _(t):
    t.not_ok(_download_log(False))
    t.end()
