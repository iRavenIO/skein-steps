"""Tests of `transcribe` (T8.4)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein.sdk.driver import DriverError

MP3 = b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\x00" * 32
LINE = "  WHEN the audio data/call.mp3 is transcribed\n    AS [t]\n"
CONTEXT = '''  WHEN the audio data/call.mp3 is transcribed
    """
    A support call about the Pro plan and account AC-42.
    """
    AS [t]
'''


def heard(text: str, language: str = "en", seconds: float = 3.5) -> dict[str, Any]:
    return {"text": text, "language": language, "duration_s": seconds, "model": "fake"}


def test_transcribe_gives_the_text_and_the_file(project: Any) -> None:
    project.write("data/call.mp3", MP3)
    speech = project.speech(transcribe=heard("Hello, I cannot log in."))
    run = project.run(LINE, drivers={"speech": speech})
    assert run.status == "passed", run.explain()
    outputs = run.outputs("t")
    assert outputs["text"] == "Hello, I cannot log in." and outputs["characters"] == 23
    assert (outputs["language"], outputs["duration_s"]) == ("en", 3.5)
    assert run.dir is not None
    assert (run.dir / outputs["transcript"]["$file"]).read_text() == "Hello, I cannot log in."
    [(name, sent)] = speech.calls
    assert name == "transcribe" and Path(sent["audio"]).name == "call.mp3"
    assert Path(sent["audio"]).is_absolute() and sent["prompt"] == ""


def test_transcribe_the_doc_string_is_the_context(project: Any) -> None:
    project.write("data/call.mp3", MP3)
    speech = project.speech(transcribe=heard("Hi."))
    run = project.run(CONTEXT, drivers={"speech": speech})
    assert run.status == "passed", run.explain()
    assert speech.calls[0][1]["prompt"] == "A support call about the Pro plan and account AC-42."


def test_transcribe_a_long_text_stays_in_the_file(project: Any) -> None:
    project.write("data/call.mp3", MP3)
    long = "word " * 14_000  # 70,000 characters
    run = project.run(LINE, drivers={"speech": project.speech(transcribe=heard(long))})
    assert run.status == "passed", run.explain()
    outputs = run.outputs("t")
    assert outputs["text"] == "" and outputs["characters"] == len(long)
    assert run.dir is not None and (run.dir / outputs["transcript"]["$file"]).read_text() == long
    warnings = [r for r in run.log if r["level"] == "warning" and "64 KiB" in r["message"]]
    assert warnings and warnings[0]["fields"]["characters"] == len(long)


def test_transcribe_exactly_64_kib_is_given_as_text(project: Any) -> None:
    project.write("data/call.mp3", MP3)
    text = "x" * (64 * 1024)
    run = project.run(LINE, drivers={"speech": project.speech(transcribe=heard(text))})
    assert run.status == "passed", run.explain()
    assert run.outputs("t")["text"] == text


def test_transcribe_a_driver_error_fails_the_line(project: Any) -> None:
    project.write("data/call.mp3", MP3)

    def refuse(audio: str, language: str = "", prompt: str = "") -> Any:
        raise DriverError("minimax does not take a transcription prompt", retryable=False)

    speech: Any = project.speech()
    speech.transcribe = refuse
    run = project.run(CONTEXT, drivers={"speech": speech})
    assert run.status == "failed"
    assert "minimax does not take a transcription prompt" in run.explain()


def test_transcribe_a_dry_run_skips_it(project: Any) -> None:
    project.write("data/call.mp3", MP3)
    speech = project.speech()
    run = project.run(LINE, drivers={"speech": speech}, dry_run=True)
    outputs = run.outputs("t")
    assert (outputs["text"], outputs["characters"], outputs["language"]) == ("", 0, "")
    assert speech.calls == []


def test_transcribe_a_second_run_does_not_ask_again(project: Any) -> None:
    project.write("data/call.mp3", MP3)
    speech = project.speech(transcribe=heard("Hi."))
    project.cached(LINE, drivers={"speech": speech})
    again = project.cached(LINE, drivers={"speech": speech})
    assert again.outputs("t")["text"] == "Hi." and len(speech.calls) == 1
