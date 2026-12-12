"""Tests of `speak` (T9.1)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein_drivers_model import Spoken

AUDIO = b"ID3\x04" + bytes(range(32))
LINE = "  WHEN {input.text} is spoken into hello.mp3\n    AS [s]\n"


def speaking(project: Any) -> tuple[Any, list[dict[str, Any]]]:
    """A fake speech driver whose `speak` writes the file, as a provider does."""
    calls: list[dict[str, Any]] = []
    speech: Any = project.speech()

    def speak(text: str, target: str, voice: str = "", format: str = "mp3") -> Spoken:
        calls.append({"text": text, "target": target, "voice": voice, "format": format})
        Path(target).write_bytes(AUDIO)
        return Spoken(target, len(AUDIO), format, "fake")

    speech.speak = speak
    return speech, calls


def test_speak_writes_the_audio_file(project: Any) -> None:
    speech, calls = speaking(project)
    run = project.run(LINE, drivers={"speech": speech}, inputs={"text": "Hello there."})
    assert run.status == "passed", run.explain()
    outputs = run.outputs("s")
    assert outputs["bytes"] == len(AUDIO)
    assert run.dir is not None and (run.dir / outputs["audio"]["$file"]).read_bytes() == AUDIO
    [call] = calls
    assert call["text"] == "Hello there." and call["format"] == "mp3" and call["voice"] == ""
    assert Path(call["target"]).name == "hello.mp3" and Path(call["target"]).is_absolute()


def test_speak_the_extension_is_the_format(project: Any) -> None:
    speech, calls = speaking(project)
    line = "  WHEN {input.text} is spoken into hello.wav\n    AS [s]\n"
    run = project.run(line, drivers={"speech": speech}, inputs={"text": "Hi"})
    assert run.status == "passed", run.explain()
    assert calls[0]["format"] == "wav"


def test_speak_a_name_with_a_folder_or_without_an_extension_fails(project: Any) -> None:
    for name, message in [("out/hello.mp3", "not a file name"), ("hello", "no extension")]:
        speech, calls = speaking(project)
        line = f"  WHEN {{input.text}} is spoken into {name}\n    AS [s]\n"
        run = project.run(line, drivers={"speech": speech}, inputs={"text": "Hi"})
        assert run.status == "failed" and message in run.explain(), name
        assert calls == []


def test_speak_a_driver_that_wrote_no_file_fails(project: Any) -> None:
    speech: Any = project.speech(speak={"path": "x", "bytes": 1, "format": "mp3", "model": "fake"})
    run = project.run(LINE, drivers={"speech": speech}, inputs={"text": "Hi"})
    assert run.status == "failed" and "the speech driver wrote no file" in run.explain()


def test_speak_a_dry_run_skips_it(project: Any) -> None:
    speech, calls = speaking(project)
    run = project.run(LINE, drivers={"speech": speech}, inputs={"text": "Hi"}, dry_run=True)
    assert run.outputs("s")["bytes"] == 0 and calls == []


def test_speak_a_second_run_does_not_speak_again(project: Any) -> None:
    speech, calls = speaking(project)
    inputs = {"text": "Hello there."}
    project.cached(LINE, drivers={"speech": speech}, inputs=inputs)
    again = project.cached(LINE, drivers={"speech": speech}, inputs=inputs)
    assert again.outputs("s")["bytes"] == len(AUDIO) and len(calls) == 1
