"""`WHEN the audio {audio:file} is transcribed with timings`: the text and its times."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.hearing import AUDIO, DRY, OUTPUTS, hear


class TranscribeWithTimings(When):
    """Transcribe a recording or a video and give the time of each part.

    As the plain transcription, and `segments` is a file of JSONL, one line per part with
    `start_s`, `end_s` and `text`. The provider and the model must offer timed segments."""

    pattern = "the audio {audio:file} is transcribed with timings"
    params = {"audio": AUDIO}
    examples = ["WHEN the audio data/demo.mp4 is transcribed with timings"]
    drivers = {"speech": ["transcribe"], "files": ["write"]}
    outputs = {**OUTPUTS, "segments": File}
    dry_outputs = {**DRY, "segments": File("segments.jsonl")}
    cache = True
    timeout = "10min"

    def run(self, ctx: Any, audio: File, text: str = "") -> Result:
        return hear(ctx, audio, text, segments=True)
