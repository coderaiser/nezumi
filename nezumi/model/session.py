import functools
import os
from pathlib import Path

lazy from mistralrs import ChatCompletionRequest, Runner, Which

from nezumi.model.ensure_model import ensure_model

TEMPERATURES = (0, 0.3, 0.5, 0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.3)
MAX_NAME_TOKENS = 16


def create_generate(*, ensure=ensure_model, runner=None, request_of=None):
    """The model loads on the first request, a run without places does not pay for it."""

    @functools.cache
    def load():
        os.environ.setdefault('RUST_LOG', 'error')
        path = Path(ensure())
        which = Which.GGUF(quantized_model_id=str(path.parent), quantized_filename=path.name)
        return (runner or Runner)(which=which, prefix_cache_n=0)  # ty: ignore[invalid-argument-type]

    def generate(prompt, attempt, max_tokens=MAX_NAME_TOKENS):
        model = load()
        request = (request_of or ChatCompletionRequest)(
            model='default',
            messages=[{'role': 'user', 'content': prompt}],
            max_tokens=max_tokens,
            temperature=TEMPERATURES[attempt],
        )
        response = model.send_chat_completion_request(request)
        return response.choices[0].message.content.strip()

    return generate
