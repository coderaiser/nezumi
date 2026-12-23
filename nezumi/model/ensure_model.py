import logging
import os
import sys

from huggingface_hub import hf_hub_download, try_to_load_from_cache

from nezumi.model.progress import create_progress_class

REPO_ID = 'bartowski/microsoft_Phi-4-mini-instruct-GGUF'
FILENAME = 'microsoft_Phi-4-mini-instruct-Q4_K_M.gguf'


def _is_not_about_token(record):
    return 'unauthenticated requests' not in record.getMessage()


def ensure_model(*, find=try_to_load_from_cache, download=hf_hub_download, err=None, is_ci=None):
    found = find(REPO_ID, FILENAME)
    if isinstance(found, str):
        return found
    is_ci = bool(os.environ.get('CI')) if is_ci is None else is_ci
    if is_ci:
        print('nezumi: downloading the model, 2.4 GB', file=err or sys.stderr, flush=True)
    logging.getLogger('huggingface_hub.utils._http').addFilter(_is_not_about_token)
    return download(REPO_ID, FILENAME, tqdm_class=create_progress_class())
