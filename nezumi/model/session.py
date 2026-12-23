import functools
import os
import sys

lazy from llama_cpp import Llama

from nezumi.model.ensure_model import ensure_model

TEMPERATURES = (0, 0.3, 0.5, 0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.3)
MAX_NAME_TOKENS = 16
CONTEXT_SIZE = 4096


def create_generate(*, ensure=ensure_model, llama=None, err=None, is_ci=None):
    """The model loads on the first request, a run without places does not pay for it."""

    @functools.cache
    def load():
        path = str(ensure())
        clear = '' if (os.environ.get('CI') if is_ci is None else is_ci) else '\r\x1b[2K'
        print(f'{clear}nezumi: loading the model', file=err or sys.stderr, flush=True)
        return (llama or Llama)(
            model_path=path,
            n_ctx=CONTEXT_SIZE,
            n_threads=os.cpu_count(),
            verbose=False,
        )

    def generate(prompt, attempt, max_tokens=MAX_NAME_TOKENS):
        response = load().create_chat_completion(
            messages=[{'role': 'user', 'content': prompt}],
            max_tokens=max_tokens,
            temperature=TEMPERATURES[attempt],
        )
        return response['choices'][0]['message']['content'].strip()

    return generate
