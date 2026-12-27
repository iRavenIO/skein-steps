"""`WHEN the audio {audio:file} is transcribed`: the text of a recording or of a video."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.hearing import AUDIO, DRY, OUTPUTS, hear


class Transcribe(When):
    """Transcribe a recording with the `speech` driver. The whole text goes to a file; `text`
    holds it too when it fits in 64 KiB. The doc string, when there is one, is context for the
    provider (names, terms). Of a video (mp4, mov, mkv, webm) the audio track is taken out with
    `ffmpeg` first."""

    pattern = "the audio {audio:file} is transcribed"
    params = {"audio": AUDIO}
    examples = ["WHEN the audio data/call.mp3 is transcribed"]
    drivers = {"speech": ["transcribe"], "files": ["write"]}
    outputs = OUTPUTS
    dry_outputs = DRY
    cache = True
    timeout = "10min"

    def run(self, ctx: Any, audio: File, text: str = "") -> Result:
        return hear(ctx, audio, text)
