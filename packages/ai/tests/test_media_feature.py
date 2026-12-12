"""T8.5: one feature with the four image and audio steps, on fakes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

MEDIA = Path(__file__).parent / "media"
FEATURE = """  SCENARIO: Look and listen
    WHEN the image data/square.png is described
      AS [described]
    WHEN the image data/square.png is labelled as one of red, green, blue
      AS [colour]
    WHEN shape, colour are read from the image data/square.png
      AS [read]
    WHEN the audio data/silence.wav is transcribed
      AS [heard]
"""


def test_the_four_steps_in_one_feature(project: Any, completion: Any) -> None:
    project.write("data/square.png", (MEDIA / "red-square.png").read_bytes())
    project.write("data/silence.wav", (MEDIA / "silence.wav").read_bytes())
    model = project.model(
        completion({"label": "red", "reason": "The square is red."}),
        completion({"shape": "square", "colour": "red"}),
        complete=completion(text="A red square on its own."),
    )
    heard = {"text": "", "language": "en", "duration_s": 1.0, "model": "fake"}
    speech = project.speech(transcribe=heard)
    run = project.run(FEATURE, drivers={"model": model, "speech": speech})
    assert run.status == "passed", run.explain()
    assert run.outputs("described") == {"description": "A red square on its own."}
    assert run.outputs("colour") == {"label": "red", "reason": "The square is red."}
    assert run.outputs("read") == {"data": {"shape": "square", "colour": "red"}}
    assert run.outputs("heard")["duration_s"] == 1.0
    sent = [Path(call[1]["images"][0]).name for call in model.calls]
    assert sent == ["square.png", "square.png", "square.png"]
    assert Path(speech.calls[0][1]["audio"]).name == "silence.wav"
