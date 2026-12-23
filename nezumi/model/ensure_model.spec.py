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
