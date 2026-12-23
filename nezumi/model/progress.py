import io
import os
import sys

from tqdm import tqdm


def create_progress_class(out=None, *, is_ci=None):
    out = out or sys.stderr
    if is_ci is None:
        is_ci = bool(os.environ.get('CI'))

    class Progress(tqdm):
        def __init__(self, *args, **kwargs):
            kwargs.pop('name', None)
            self.percent = None
            super().__init__(*args, **{**kwargs, 'disable': False, 'file': io.StringIO()})

        def update(self, n=1):
            super().update(n)
            if is_ci or not self.total:
                return
            percent = int(self.n * 100 // self.total)
            if percent != self.percent:
                self.percent = percent
                out.write(f'\rnezumi: downloading model... {percent}%')

        def close(self):
            if getattr(self, 'percent', None) is not None:
                out.write('\n')
                self.percent = None
            super().close()

    return Progress
