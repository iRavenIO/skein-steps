"""What the two steps that take frames out of a video share."""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
from pathlib import Path
from typing import Any

from skein import File, Result

from skein_steps_ai import ffmpeg

MAX_FRAMES = 32
MAX_SIDE = 1568  # pixels: larger frames break the size limits of model providers
SCENE_THRESHOLD = 10  # the score of ffmpeg's scdet filter that counts as a new scene

OUTPUTS: dict[str, object] = {
    "frames": File,
    "count": "int|min:0",
    "audio": list[File],  # one file, or none when the video has no sound
    "duration_s": "number|min:0",
}
DRY: dict[str, Any] = {
    "frames": File("frames.jsonl"),
    "count": 0,
    "audio": [],
    "duration_s": 0.0,
}
VIDEO = "The video: a local file that ffmpeg can read (mp4, mov, mkv, webm)."


def _cap(table: list[dict[str, Any]] | None) -> int:
    """`max_frames` from the data table of the line, else the default."""
    if not table:
        return MAX_FRAMES
    if len(table) == 1 and set(table[0]) == {"max_frames"}:
        try:
            cap = int(str(table[0]["max_frames"]))
        except ValueError:
            cap = 0
        if cap > 0:
            return cap
    raise ffmpeg.FfmpegError("the table takes one column, max_frames, with a number over 0")


def _spread(total: int, cap: int) -> list[int]:
    """At most `cap` of the numbers 0 to `total - 1`, spread evenly, with both ends."""
    if total <= cap:
        return list(range(total))
    if cap == 1:
        return [0]
    return [round(i * (total - 1) / (cap - 1)) for i in range(cap)]


def _scene_times(video: Path) -> list[float]:
    arguments = ["-nostdin", "-hide_banner", *ffmpeg.source(video), "-an"]
    arguments += ["-vf", f"scdet=threshold={SCENE_THRESHOLD}", "-f", "null", "-"]
    _, log = ffmpeg.call("ffmpeg", arguments, video, ffmpeg.MEDIA_SECONDS)
    found = {float(t) for t in re.findall(r"lavfi\.scd\.time:\s*([0-9.]+)", log)}
    return sorted(found | {0.0})


def _frame(video: Path, at: float, target: Path) -> bool:
    arguments = ["-nostdin", "-v", "error", "-ss", f"{at:.3f}", *ffmpeg.source(video)]
    size = f"scale='min({MAX_SIDE},iw)':'min({MAX_SIDE},ih)':force_original_aspect_ratio=decrease"
    arguments += ["-frames:v", "1", "-vf", size, "-q:v", "2", "-y", str(target)]
    ffmpeg.call("ffmpeg", arguments, video, ffmpeg.PROBE_SECONDS)
    return target.is_file()


def extract(ctx: Any, video: File, every: float | None, table: Any) -> Result:
    """The frames every `every` seconds, or at scene changes when `every` is None."""
    try:
        cap = _cap(table)
        path = Path(video.path)
        media = ffmpeg.probe(path)
        if not media.width or media.duration_s <= 0:
            return Result.fail(f"{path.name} has no picture with a length: it is not a video")
        if every is None:
            found = _scene_times(path)
            times = [found[i] for i in _spread(len(found), cap)]
        else:
            total = max(1, math.ceil((media.duration_s - 0.001) / every))
            times = [i * every for i in _spread(total, cap)]
        workdir = Path(ctx.workdir).resolve()
        folder = workdir / "frames"
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
        lines = []
        for number, at in enumerate(times, 1):
            target = folder / f"frame_{number:04d}.jpg"
            # The last moment of a video often has no picture to decode.
            if _frame(path, max(0.0, min(at, media.duration_s - 0.1)), target):
                line = {
                    "path": str(target),
                    "time_s": round(at, 3),
                    "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                }
                lines.append(json.dumps(line) + "\n")
        if not lines:
            return Result.fail(f"ffmpeg made no frame from {path.name}")
        listing = workdir / "frames.jsonl"
        listing.write_text("".join(lines), encoding="utf-8")
        audio = []
        if media.has_audio:
            ffmpeg.extract_audio(path, workdir / "audio.m4a")
            audio = [File(workdir / "audio.m4a")]
    except ffmpeg.FfmpegError as error:
        return Result.fail(str(error))
    return Result(
        0,
        outputs={
            "frames": File(listing),
            "count": len(lines),
            "audio": audio,
            "duration_s": float(media.duration_s),
        },
    )
