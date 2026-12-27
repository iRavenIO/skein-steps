"""Tests of `transcribe` for video and with timings (T10.10)."""

from __future__ import annotations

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
LINE = "  WHEN the audio data/clip.mp4 is transcribed\n    AS [t]\n"


def make_video(path: Path, sound: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i"]
    command.append("testsrc=duration=3:size=160x120:rate=10")
    if sound:
        command += ["-f", "lavfi", "-i", "sine=duration=3", "-c:a", "aac", "-shortest"]
    command += ["-c:v", "mpeg4", "-y", str(path)]
    subprocess.run(command, check=True, timeout=60)


def test_transcribe_a_video_sends_the_audio_track(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4")
    speech = project.speech(transcribe=HEARD)
    run = project.run(LINE, drivers={"speech": speech})
    assert run.status == "passed", run.explain()
    assert run.outputs("t")["text"] == "Hello."
    [(_, sent)] = speech.calls
    audio = Path(sent["audio"])
    assert audio.suffix == ".m4a" and audio.is_file() and not sent.get("segments")


def test_transcribe_a_video_without_sound_fails(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4", sound=False)
    speech = project.speech()
    run = project.run(LINE, drivers={"speech": speech})
    assert run.status == "failed" and "no audio track" in run.explain()
    assert speech.calls == []
