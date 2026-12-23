import io
import os

from tapify import stub, test

from nezumi.model.session import create_generate


def _llama(requests, options=None):
    class Llama:
        def __init__(self, **kwargs):
            if options is not None:
                options.update(kwargs)

        def create_chat_completion(self, **request):
            requests.append(request)
            return {'choices': [{'message': {'content': ' is_positive '}}]}

    return Llama


def _generate(requests, options=None, err=None):
    ensure = stub().returns('/c/m.gguf')
    err = err or io.StringIO()
    return create_generate(ensure=ensure, llama=_llama(requests, options), err=err, is_ci=False)


@test('nezumi: session: reply')
def _(t):
    result = _generate([])('name it', 0)
    expected = 'is_positive'
    t.equal(result, expected)
    t.end()


@test('nezumi: session: the model loads once')
def _(t):
    ensure = stub().returns('/c/m.gguf')
    generate = create_generate(ensure=ensure, llama=_llama([]), err=io.StringIO())
    generate('one', 0)
    generate('two', 0)
    t.called_once(ensure)
    t.end()


@test('nezumi: session: temperature grows, the history is one message')
def _(t):
    requests = []
    generate = _generate(requests)
    generate('one', 0)
    generate('two', 9)
    result = [(request['temperature'], len(request['messages'])) for request in requests]
    expected = [(0, 1), (1.3, 1)]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: session: a longer reply on request')
def _(t):
    requests = []
    _generate(requests)('describe it', 0, max_tokens=60)
    result = requests[0]['max_tokens']
    t.equal(result, 60)
    t.end()


@test('nezumi: session: the model file and all the cores')
def _(t):
    options = {}
    _generate([], options)('name it', 0)
    result = [options['model_path'], options['n_threads']]
    expected = ['/c/m.gguf', os.cpu_count()]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: session: a line while the model loads, once')
def _(t):
    err = io.StringIO()
    generate = _generate([], err=err)
    generate('one', 0)
    generate('two', 0)
    result = err.getvalue()
    expected = '\r\x1b[2Knezumi: loading the model\n'
    t.equal(result, expected)
    t.end()


@test('nezumi: session: loading on CI: no terminal codes')
def _(t):
    err = io.StringIO()
    ensure = stub().returns('/c/m.gguf')
    create_generate(ensure=ensure, llama=_llama([]), err=err, is_ci=True)('one', 0)
    result = err.getvalue()
    expected = 'nezumi: loading the model\n'
    t.equal(result, expected)
    t.end()
