"""A step that fails inside a `with files.writer(...)` block raises `Failed`, so the writer
is aborted and no half-written file is left; the step turns it into `Result.fail`."""


class Failed(Exception):
    """The line fails with this message (reason `failed`: running it again cannot help)."""
