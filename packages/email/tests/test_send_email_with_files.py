"""Tests of `send_email_with_files`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

START = "  THEN the email See the files. is sent to ann@example.com with subject The report"


def test_send_email_with_files_of_a_glob(project: Any) -> None:
    project.write("out/a.txt", "a")
    project.write("out/b.txt", "b")
    server = project.server()
    run = project.run(f"{START} with the files out/*.txt\n    AS [mail]\n", server)
    assert run.status == "passed", run.explain()
    [(_, sent)] = server.calls
    assert (sent["subject"], sent["body"]) == ("The report", "See the files.")
    assert [Path(path).name for path in sent["attachments"]] == ["a.txt", "b.txt"]
    assert all(Path(path).is_file() for path in sent["attachments"])
    assert run.outputs("mail") == {"id": "<1@example.com>"}


def test_send_email_with_files_that_an_earlier_line_made(project: Any) -> None:
    project.write(
        "steps/local.py",
        "from skein import File, Result, given\n\n\n"
        '@given("two files", outputs={"all": list[File], "none": list[File]})\n'
        "def two_files(ctx):\n"
        '    """Make two files."""\n'
        '    paths = [ctx.workdir / name for name in ("x.txt", "y.txt")]\n'
        "    for path in paths:\n"
        '        path.write_text("made")\n'
        '    return Result(0, outputs={"all": [File(p) for p in paths], "none": []})\n',
    )
    config = project.root / "skein.toml"
    config.write_text(config.read_text().replace("steps = [", 'steps = ["steps/", '))
    server = project.server()
    made = "  GIVEN two files\n    AS [made]\n"
    run = project.run(f"{made}{START} with the files {{made.all}}\n", server)
    assert run.status == "passed", run.explain()
    assert [Path(p).name for p in server.calls[0][1]["attachments"]] == ["x.txt", "y.txt"]

    server = project.server()
    run = project.run(f"{made}{START} with the files {{made.none}}\n", server)
    assert run.status == "failed" and "no file to attach" in run.explain()
    assert server.calls == []
