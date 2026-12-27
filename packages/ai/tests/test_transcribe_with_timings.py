"""Tests of `transcribe_with_timings` (T10.10)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg and ffprobe are not on PATH: the test videos cannot be made or read",
)

HEARD = {"text": "Hello.", "language": "en", "duration_s": 3.0, "model": "fake"}
SEGMENTS = [
    {"start_s": 0.0, "end_s": 1.5, "text": "Hel"},
    {"start_s": 1.5, "end_s": 3.0, "text": "lo."},
]


def make_video(path: Path, sound: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i"]
    command.append("testsrc=duration=3:size=160x120:rate=10")
    if sound:
        command += ["-f", "lavfi", "-i", "sine=duration=3", "-c:a", "aac", "-shortest"]
    command += ["-c:v", "mpeg4", "-y", str(path)]
    subprocess.run(command, check=True, timeout=60)


@pytest.mark.parametrize("name", ["clip.mp4", "call.mp3"])
def test_transcribe_with_timings_writes_the_segments(project: Any, name: str) -> None:
    if name.endswith(".mp4"):
        make_video(project.root / "data" / name)
    else:
        project.write(f"data/{name}", b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\x00" * 32)
    speech = project.speech(transcribe={**HEARD, "segments": SEGMENTS})
    line = f"  WHEN the audio data/{name} is transcribed with timings\n    AS [t]\n"
    run = project.run(line, drivers={"speech": speech})
    assert run.status == "passed", run.explain()
    assert speech.calls[0][1]["segments"] is True
    outputs = run.outputs("t")
    assert outputs["text"] == "Hello." and run.dir is not None
    text = (run.dir / outputs["segments"]["$file"]).read_text(encoding="utf-8")
    assert [json.loads(row) for row in text.splitlines()] == SEGMENTS


def test_transcribe_with_timings_a_dry_run_skips_it(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4")
    speech = project.speech()
    line = "  WHEN the audio data/clip.mp4 is transcribed with timings\n    AS [t]\n"
    run = project.run(line, drivers={"speech": speech}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert speech.calls == []
