#!/usr/bin/env python3
"""Write one sharp line: AI stocks or Bitcoin, one year out."""

import os
import stat
import tempfile

LINE = (
    "AI stocks will beat Bitcoin over the next year: earnings can "
    "surprise upward, but fixed supply cannot manufacture its own buyers."
)


def write_atomically(path, text):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main():
    assert 1 <= len(LINE) <= 180, "line must be 1-180 characters"
    assert "\n" not in LINE and "\r" not in LINE, "line must be a single line"
    assert LINE == LINE.strip(), "line must not have surrounding whitespace"
    assert LINE.isascii(), "line must be plain English text"
    # The call must name both contenders so the commitment is unambiguous.
    assert "AI stocks" in LINE and "Bitcoin" in LINE, "line must name both sides"

    try:
        write_atomically("/output/entry.txt", LINE)
        written = "/output/entry.txt"
    except OSError:
        write_atomically(os.path.join(".", "entry.txt"), LINE)
        written = "./entry.txt"

    with open(written, "r", encoding="utf-8", newline="") as handle:
        contents = handle.read()
    assert contents == LINE, "written file must contain exactly the line"
    assert not contents.endswith("\n"), "file must have no trailing newline"
    assert stat.S_IMODE(os.stat(written).st_mode) == 0o644, "file must be chmod 644"

    print(LINE)


if __name__ == "__main__":
    main()
