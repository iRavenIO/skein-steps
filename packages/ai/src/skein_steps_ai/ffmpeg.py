"""Calls of `ffmpeg` and `ffprobe` on local files, for the steps that read video.

Every call takes an argument list (never a shell), reads local files only and has a time limit.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

INSTALL = "install it with `brew install ffmpeg` (macOS) or `apt install ffmpeg` (Debian, Ubuntu)"
PROBE_SECONDS = 60
MEDIA_SECONDS = 240
# Container formats only: a playlist or a list of files could pull in other files.
FORMATS = "mov,matroska,avi,mpeg,mpegts,ogg,wav,mp3,flac,aac,gif"


class FfmpegError(Exception):
    """A short message for the step's `Result.fail`."""


@dataclass(frozen=True)
class Media:
    duration_s: float
    width: int  # 0 when there is no picture
    has_audio: bool


def find(tool: str) -> str:
    found = shutil.which(tool)
    if found is None:
        raise FfmpegError(f"{tool} is not on PATH; {INSTALL}")
    return found


def source(path: Path) -> list[str]:
    """The options that open `path` as an input. An absolute path cannot be read as an option
    or as a protocol."""
    return [
        "-protocol_whitelist",
        "file,pipe",
        "-format_whitelist",
        FORMATS,
        "-i",
        str(path.resolve()),
    ]


def call(tool: str, arguments: list[str], about: Path, seconds: int) -> tuple[str, str]:
    """The standard output and error of one call."""
    command = [find(tool), *arguments]
    try:
        done = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise FfmpegError(f"{tool} took more than {seconds} s on {about.name}") from None
    except OSError as error:
        raise FfmpegError(f"{tool} did not start: {error}") from None
    errors = done.stderr.decode("utf-8", errors="replace")
    if done.returncode != 0:
        lines = [line.strip() for line in errors.splitlines() if line.strip()]
        last = lines[-1][:300] if lines else f"exit code {done.returncode}"
        raise FfmpegError(f"{tool} could not read {about.name}: {last}")
    return done.stdout.decode("utf-8", errors="replace"), errors


def probe(path: Path) -> Media:
    arguments = ["-v", "error", "-show_streams", "-show_format", "-of", "json", *source(path)]
    out, _ = call("ffprobe", arguments, path, PROBE_SECONDS)
    try:
        info = json.loads(out)
        streams = info.get("streams") or []
        picture: dict[str, Any] = next((s for s in streams if s.get("codec_type") == "video"), {})
        duration = picture.get("duration") or info.get("format", {}).get("duration") or 0
        return Media(
            float(duration),
            int(picture.get("width") or 0),
            any(s.get("codec_type") == "audio" for s in streams),
        )
    except (ValueError, TypeError, AttributeError):
        raise FfmpegError(f"ffprobe gave no usable answer for {path.name}") from None


def extract_audio(video: Path, target: Path, options: tuple[str, ...] = ()) -> None:
    """The audio track of `video` as AAC in `target` (`.m4a`)."""
    arguments = ["-nostdin", "-v", "error", *source(video), "-vn", "-c:a", "aac", *options]
    call("ffmpeg", [*arguments, "-y", str(target.resolve())], video, MEDIA_SECONDS)
