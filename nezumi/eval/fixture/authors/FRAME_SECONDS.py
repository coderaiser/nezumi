class ProgressBarFormatter:

    def __init__(self, stream, color=BLUE, min_count=0, colors=False, columns=None):
        self.stream = stream
        self.color = color
        self.min_count = min_count
        self.columns = columns
        self.dump = create_dump(colors)
        self.texts = []
        self.is_started = False
        self.pending = None
        self.drawn = float('-inf')

    def tick(self):
        now = time.monotonic()
        if self.pending is None or now - self.drawn < 0.1:
            return
        self.stream.write(self.pending)
        self.stream.flush()
        self.pending = None
        self.drawn = now

    def _draw(self, line):
        if not _is_tty(self.stream):
            self.stream.write(line)
            return
        self.pending = line
        self.tick()

    def _name(self, event):
        prefix = f'{Path.cwd()}{os.sep}'
        return event.name.removeprefix(prefix)

    def _start(self):
        if not self.is_started and _is_tty(self.stream):
            self.stream.write('\x1b[?25l\x1b[?7l')
        self.is_started = True

    def stop(self):
        self.pending = None
        self.drawn = float('-inf')
        if self.is_started and _is_tty(self.stream):
            self.stream.write('\r\x1b[2K\x1b[?7h\x1b[?25h')
        self.is_started = False
        texts, self.texts = (self.texts, [])
        return '\r' + ''.join(texts) if texts else None

    def report(self, event: FileEvent):
        text = self.dump.report(event)
        if event.count <= self.min_count:
            return text
        if text:
            self.texts.append(text)
        self._start()
        enabled = _is_tty(self.stream)
        erase = '\x1b[K' if enabled else ''
        line = render(event, self._name(event), self.color, enabled=enabled, columns=self.columns)
        self._draw(f'\r{line}{erase}')
        if event.index + 1 < event.count:
            return None
        self.drawn = float('-inf')
        self.tick()
        return self.stop()
