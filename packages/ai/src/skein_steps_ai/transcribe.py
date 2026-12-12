"""`WHEN the audio {audio:file} is transcribed`: the text of a recording."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.prompts import MAX_ANSWER_BYTES


class Transcribe(When):
    """Transcribe a recording with the `speech` driver. The whole text goes to a file; `text`
    holds it too when it fits in 64 KiB. The doc string, when there is one, is context for the
    provider (names, terms)."""

    pattern = "the audio {audio:file} is transcribed"
    params = {
        "audio": "The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac)."
    }
    examples = ["WHEN the audio data/call.mp3 is transcribed"]
    drivers = {"speech": ["transcribe"], "files": ["write"]}
    outputs = {
        "transcript": File,
        "text": "text|max:65536",
        "characters": "int|min:0",
        "language": str,
        "duration_s": "number|min:0",
    }
    dry_outputs = {
        "transcript": File("transcript.txt"),
        "text": "",
        "characters": 0,
        "language": "",
        "duration_s": 0.0,
    }
    cache = True

    def run(self, ctx: Any, audio: File, text: str = "") -> Result:
        heard = ctx.drivers.speech.transcribe(str(audio.path), prompt=text.strip())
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
        return Result(
            0,
            outputs={
                "transcript": File(target),
                "text": short,
                "characters": len(heard.text),
                "language": heard.language,
                "duration_s": float(heard.duration_s),
            },
        )
