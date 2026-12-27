"""Tests of `video_frames_at_scene_changes` (T10.10)."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any

import pytest

pytestmark = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg and ffprobe are not on PATH: the test videos cannot be made or read",
)


def test_video_frames_at_scene_changes(project: Any) -> None:
    target = project.root / "data" / "cut.mp4"
    target.parent.mkdir(parents=True)
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error"]
        + ["-f", "lavfi", "-i", "color=c=black:duration=1:size=160x120:rate=10"]
        + ["-f", "lavfi", "-i", "color=c=white:duration=1:size=160x120:rate=10"]
        + ["-filter_complex", "concat=n=2:v=1:a=0", "-c:v", "mpeg4", "-y", str(target)],
        check=True,
        timeout=60,
    )
    run = project.run("  GIVEN the frames of data/cut.mp4 at scene changes\n    AS [v]\n")
    assert run.status == "passed", run.explain()
    assert [
        r["time_s"]
        for r in [
            json.loads(line)
            for line in (run.dir / run.outputs("v")["frames"]["$file"]).read_text().splitlines()
        ]
    ] == pytest.approx([0.0, 1.0])
