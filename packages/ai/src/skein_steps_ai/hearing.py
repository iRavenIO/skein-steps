"""What the two transcription steps share: the file, the call and the outputs."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from skein import File, Result

from skein_steps_ai import ffmpeg
from skein_steps_ai.prompts import MAX_ANSWER_BYTES

VIDEO = (".mp4", ".mov", ".mkv", ".webm")
# Speech needs one channel only; this keeps an hour of sound under 30 MB.
SPEECH_AUDIO = ("-ac", "1", "-b:a", "64k")

AUDIO = (
    "The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac). "
    "Or a video (mp4, mov, mkv, webm)."
)
OUTPUTS: dict[str, object] = {
    "transcript": File,
    "text": "text|max:65536",
    "characters": "int|min:0",
    "language": str,
    "duration_s": "number|min:0",
}
DRY: dict[str, Any] = {
    "transcript": File("transcript.txt"),
    "text": "",
    "characters": 0,
    "language": "",
    "duration_s": 0.0,
}


def hear(ctx: Any, audio: File, text: str, segments: bool = False) -> Result:
    path = Path(audio.path)
    if path.suffix.lower() in VIDEO:
        try:
            if not ffmpeg.probe(path).has_audio:
                return Result.fail(f"{path.name} has no audio track to transcribe")
            sound = ctx.workdir / "audio.m4a"
            ffmpeg.extract_audio(path, sound, SPEECH_AUDIO)
        except ffmpeg.FfmpegError as error:
            return Result.fail(str(error))
        path = sound
    # Asked for only when needed: not every provider or model gives timed segments.
    options: dict[str, Any] = {"segments": True} if segments else {}
    heard = ctx.drivers.speech.transcribe(str(path), prompt=text.strip(), **options)
    target = ctx.workdir / "transcript.txt"
    ctx.drivers.files.write(str(target), heard.text, "text")
    short = heard.text
    if len(heard.text.encode("utf-8")) > MAX_ANSWER_BYTES:
        short = ""
        ctx.log.warning(
            "the transcript is over 64 KiB: it is only in the file",
            characters=len(heard.text),
            file=target.name,
        )
    timed: dict[str, Any] = {}
    if segments:
        listing = ctx.workdir / "segments.jsonl"
        rows = "".join(json.dumps(asdict(s), ensure_ascii=False) + "\n" for s in heard.segments)
        ctx.drivers.files.write(str(listing), rows, "text")
        timed["segments"] = File(listing)
    return Result(
        0,
        outputs={
            **timed,
            "transcript": File(target),
            "text": short,
            "characters": len(heard.text),
            "language": heard.language,
            "duration_s": float(heard.duration_s),
        },
    )
