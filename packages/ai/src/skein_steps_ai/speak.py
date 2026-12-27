"""`WHEN {text} is spoken into {name}`: a text said aloud, as an audio file."""

from __future__ import annotations

from pathlib import Path, PurePath
from typing import Any

from skein import File, Result, When


class Speak(When):
    """Say a text with the `speech` driver and write the audio to a file of the work
    directory. The extension of the name is the audio format; the voice is the binding's
    `voice` setting."""

    pattern = "{text} is spoken into {name}"
    params = {
        "text": "The text to say.",
        "name": "The audio file name with its extension (mp3, wav, ...). A name, not a path.",
    }
    examples = ["WHEN {answer.text} is spoken into answer.mp3"]
    drivers = {"speech": ["speak"]}
    outputs = {"audio": File, "bytes": "int|min:0"}
    dry_outputs = {"audio": File("speech.mp3"), "bytes": 0}
    cache = True

    def run(self, ctx: Any, text: str, name: str) -> Result:
        if not name or name != PurePath(name).name or name in (".", ".."):
            return Result.fail(f"{name!r} is not a file name; give a name, not a path")
        extension = PurePath(name).suffix.lower().removeprefix(".")
        if not extension:
            return Result.fail(f"{name!r} has no extension; it says the audio format, as in .mp3")
        target = ctx.workdir / name
        ctx.drivers.speech.speak(text, str(target), format=extension)
        if not Path(target).is_file():
            return Result.fail("the speech driver wrote no file")
        return Result(0, outputs={"audio": File(target), "bytes": Path(target).stat().st_size})
