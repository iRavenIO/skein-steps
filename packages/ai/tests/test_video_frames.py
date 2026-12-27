"""Tests of `video_frames` (T10.10). The test videos are made with ffmpeg."""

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

LINE = "  GIVEN the frames of data/clip.mp4 every 1 seconds\n    AS [v]\n"


def make_video(path: Path, seconds: int = 3, sound: bool = True, size: str = "160x120") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i"]
    command.append(f"testsrc=duration={seconds}:size={size}:rate=10")
    if sound:
        command += ["-f", "lavfi", "-i", f"sine=duration={seconds}", "-c:a", "aac", "-shortest"]
    command += ["-c:v", "mpeg4", "-y", str(path)]
    subprocess.run(command, check=True, timeout=60)
    return path


def rows(run: Any, outputs: dict[str, Any]) -> list[dict[str, Any]]:
    text = (run.dir / outputs["frames"]["$file"]).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_video_frames_every_second(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4")
    run = project.run(LINE)
    assert run.status == "passed", run.explain()
    outputs = run.outputs("v")
    assert outputs["count"] == 3 and outputs["duration_s"] == pytest.approx(3.0, abs=0.2)
    lines = rows(run, outputs)
    assert [line["time_s"] for line in lines] == [0.0, 1.0, 2.0]
    assert all(Path(line["path"]).is_file() and line["sha256"] for line in lines)
    assert (run.dir / outputs["audio"][0]["$file"]).suffix == ".m4a"
    assert (run.dir / outputs["audio"][0]["$file"]).stat().st_size > 0


def test_video_frames_max_frames_spreads_the_frames(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4", seconds=5)
    line = (
        "  GIVEN the frames of data/clip.mp4 every 1 seconds\n"
        "    | max_frames |\n    | 3 |\n    AS [v]\n"
    )
    run = project.run(line)
    assert run.status == "passed", run.explain()
    assert [r["time_s"] for r in rows(run, run.outputs("v"))] == [0.0, 2.0, 4.0]


def test_video_frames_default_cap_is_32(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4")
    run = project.run("  GIVEN the frames of data/clip.mp4 every 0.05 seconds\n    AS [v]\n")
    assert run.status == "passed", run.explain()
    assert run.outputs("v")["count"] == 32


def test_video_frames_without_sound_has_no_audio(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4", sound=False)
    run = project.run(LINE)
    assert run.status == "passed", run.explain()
    assert run.outputs("v")["audio"] == []


def test_video_frames_a_large_frame_is_made_smaller(project: Any) -> None:
    make_video(project.root / "data" / "clip.mp4", seconds=1, sound=False, size="2000x1000")
    run = project.run(LINE)
    assert run.status == "passed", run.explain()
    [line] = rows(run, run.outputs("v"))
    command = ["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0"]
    done = subprocess.run([*command, line["path"]], check=True, capture_output=True, timeout=60)
    assert done.stdout.decode().strip() == "1568"


@pytest.mark.parametrize("cell", ["0", "many"])
def test_video_frames_a_bad_cap_fails(project: Any, cell: str) -> None:
    make_video(project.root / "data" / "clip.mp4", seconds=1)
    line = (
        "  GIVEN the frames of data/clip.mp4 every 1 seconds\n"
        f"    | max_frames |\n    | {cell} |\n    AS [v]\n"
    )
    run = project.run(line)
    assert run.status == "failed" and "max_frames" in run.explain()


def test_video_frames_a_file_that_is_no_video_fails_with_one_line(project: Any) -> None:
    project.write("data/clip.mp4", b"not a video")
    run = project.run(LINE)
    assert run.status == "failed"
    assert "ffprobe could not read clip.mp4" in run.explain()


def test_video_frames_a_playlist_does_not_pull_in_other_files(project: Any) -> None:
    make_video(project.root / "data" / "other.ts", seconds=1, sound=False)
    project.write(
        "data/clip.mp4",
        "#EXTM3U\n#EXT-X-TARGETDURATION:1\n#EXTINF:1,\nother.ts\n#EXT-X-ENDLIST\n",
    )
    run = project.run(LINE)
    assert run.status == "failed", run.explain()


def test_video_frames_without_ffmpeg_says_how_to_install_it(
    project: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    project.write("data/clip.mp4", b"x")
    monkeypatch.setattr("shutil.which", lambda name: None)
    run = project.run(LINE)
    assert run.status == "failed"
    assert "brew install ffmpeg" in run.explain()
