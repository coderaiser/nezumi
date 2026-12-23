import io
import os
import sys

from tqdm import tqdm


def create_progress_class(out=None, *, is_ci=None):
    out = out or sys.stderr
    is_ci = bool(os.environ.get('CI')) if is_ci is None else is_ci

    class Progress(tqdm):
        def __init__(self, *args, **kwargs):
            kwargs.pop('name', None)
            self.percent = None
            self.transferred = 0
            super().__init__(*args, **{**kwargs, 'disable': False, 'file': io.StringIO()})

        def update(self, n=1):
            super().update(n)
            self._print()

        def update_transfer(self, n):
            self.transferred += n
            self._print()

        def set_transfer_postfix_str(self, *args, **kwargs):
            pass

        def _print(self):
            if is_ci or not self.total:
                return
            percent = min(int(max(self.n, self.transferred) * 100 // self.total), 100)
            if self.percent is None or percent > self.percent:
                self.percent = percent
                out.write(f'\r\x1b[2Knezumi: downloading model... {percent}%')

        def close(self):
            if getattr(self, 'percent', None) is not None:
                out.write('\n')
                self.percent = None
            super().close()

    return Progress
