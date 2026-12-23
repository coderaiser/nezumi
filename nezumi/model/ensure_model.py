import logging

from huggingface_hub import hf_hub_download, try_to_load_from_cache

from nezumi.model.progress import create_progress_class

REPO_ID = 'bartowski/microsoft_Phi-4-mini-instruct-GGUF'
FILENAME = 'microsoft_Phi-4-mini-instruct-Q4_K_M.gguf'


def _is_not_about_token(record):
    return 'unauthenticated requests' not in record.getMessage()


def ensure_model(*, find=try_to_load_from_cache, download=hf_hub_download):
    found = find(REPO_ID, FILENAME)
    if isinstance(found, str):
        return found
    logging.getLogger('huggingface_hub.utils._http').addFilter(_is_not_about_token)
    return download(REPO_ID, FILENAME, tqdm_class=create_progress_class())
