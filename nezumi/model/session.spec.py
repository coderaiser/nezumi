from types import SimpleNamespace

from tapify import stub, test

from nezumi.model.session import create_generate


def _deps(replies):
    class Runner:
        def __init__(self, which, prefix_cache_n):
            self.which = which
            self.prefix_cache_n = prefix_cache_n

        def send_chat_completion_request(self, request):
            replies.append(request)
            message = SimpleNamespace(content=' is_positive ')
            return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    return Runner


@test('nezumi: session: reply')
def _(t):
    generate = create_generate(
        ensure=stub().returns('/c/m.gguf'), runner=_deps([]), request_of=SimpleNamespace
    )
    result = generate('name it', 0)
    expected = 'is_positive'
    t.equal(result, expected)
    t.end()


@test('nezumi: session: the model loads once')
def _(t):
    ensure = stub().returns('/c/m.gguf')
    generate = create_generate(ensure=ensure, runner=_deps([]), request_of=SimpleNamespace)
    generate('one', 0)
    generate('two', 0)
    t.called_once(ensure)
    t.end()


@test('nezumi: session: temperature grows, the history is one message')
def _(t):
    requests = []
    generate = create_generate(
        ensure=stub().returns('/c/m.gguf'), runner=_deps(requests), request_of=SimpleNamespace
    )
    generate('one', 0)
    generate('two', 9)
    result = [(request.temperature, len(request.messages)) for request in requests]
    expected = [(0, 1), (1.3, 1)]
    t.deep_equal(result, expected)
    t.end()


@test('nezumi: session: no cache of prompts')
def _(t):
    options = {}

    def runner(**kwargs):
        options.update(kwargs)
        return _deps([])(**kwargs)

    create_generate(ensure=stub().returns('/c/m.gguf'), runner=runner, request_of=SimpleNamespace)(
        'name it', 0
    )
    result = options['prefix_cache_n']
    t.equal(result, 0)
    t.end()


@test('nezumi: session: a longer reply on request')
def _(t):
    requests = []
    generate = create_generate(
        ensure=stub().returns('/c/m.gguf'), runner=_deps(requests), request_of=SimpleNamespace
    )
    generate('describe it', 0, max_tokens=60)
    result = requests[0].max_tokens
    t.equal(result, 60)
    t.end()
