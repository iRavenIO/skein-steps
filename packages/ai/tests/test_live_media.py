"""The four image and audio steps on real providers. Deselected by default; run with `-m live`.
The image steps need `SKEIN_DRIVERS__MODEL__API_KEY` and `SKEIN_DRIVERS__MODEL__MODEL` and use
`SKEIN_LIVE_MODEL_USE` (default `skein_drivers_model.openai:OpenAIModel`); `transcribe`
needs `SKEIN_DRIVERS__SPEECH__API_KEY` and uses `SKEIN_LIVE_SPEECH_USE` (default
`skein_drivers_model.openai:OpenAISpeech`, which also needs `SKEIN_DRIVERS__SPEECH__MODEL`);
`speak` also needs `SKEIN_DRIVERS__SPEECH__SPEAK_MODEL` and `SKEIN_DRIVERS__SPEECH__VOICE`."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from skein import Skein

MEDIA = Path(__file__).parent / "media"
pytestmark = pytest.mark.live


def project(tmp_path: Path, model: str, speech: str) -> Path:
    root = tmp_path / "project"
    (root / "features").mkdir(parents=True)
    (root / "data").mkdir()
    (root / "data" / "square.png").write_bytes((MEDIA / "red-square.png").read_bytes())
    (root / "data" / "silence.wav").write_bytes((MEDIA / "silence.wav").read_bytes())
    (root / "skein.toml").write_text(
        '[skein]\nfeatures = "features/"\n\n[use]\nsteps = ["skein-steps-ai"]\n\n'
        f'[drivers.model]\nuse = "{model}"\n\n[drivers.speech]\nuse = "{speech}"\n\n'
        '[drivers.files]\nuse = "skein_drivers_files:LocalFiles"\n\n'
        '[drivers.search]\nuse = "skein_drivers_search.local:LocalSearch"\n'
    )
    return root


def needs(*names: str) -> None:
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        pytest.skip(f"{', '.join(missing)} not set")


def test_live_the_image_steps(tmp_path: Path) -> None:
    needs("SKEIN_DRIVERS__MODEL__API_KEY", "SKEIN_DRIVERS__MODEL__MODEL")
    model = os.environ.get("SKEIN_LIVE_MODEL_USE", "skein_drivers_model.openai:OpenAIModel")
    root = project(tmp_path, model, "skein_drivers_model.openai:OpenAISpeech")
    feature = root / "features" / "look.feature"
    feature.write_text(
        "FEATURE: Look\n\n  SCENARIO: Main\n"
        "    WHEN the image data/square.png is described\n      AS [described]\n"
        "    WHEN the image data/square.png is labelled as one of red, green, blue\n"
        "      AS [colour]\n"
        "    WHEN shape, colour are read from the image data/square.png\n      AS [read]\n"
    )
    result = Skein(root).run(feature, executor="inline")
    assert result.status == "passed", result.explain()
    assert result.outputs("colour")["label"] == "red"
    assert "red" in result.outputs("read")["data"]["colour"].lower()


def test_live_transcribe(tmp_path: Path) -> None:
    speech = os.environ.get("SKEIN_LIVE_SPEECH_USE", "skein_drivers_model.openai:OpenAISpeech")
    needs("SKEIN_DRIVERS__SPEECH__API_KEY")
    if speech.endswith("OpenAISpeech"):
        needs("SKEIN_DRIVERS__SPEECH__MODEL")
    root = project(tmp_path, "skein_drivers_model.openai:OpenAIModel", speech)
    feature = root / "features" / "listen.feature"
    feature.write_text(
        "FEATURE: Listen\n\n  SCENARIO: Main\n"
        "    WHEN the audio data/silence.wav is transcribed\n      AS [heard]\n"
    )
    result = Skein(root).run(feature, executor="inline")
    assert result.status == "passed", result.explain()
    assert result.outputs("heard")["characters"] >= 0


def test_live_speak(tmp_path: Path) -> None:
    speech = os.environ.get("SKEIN_LIVE_SPEECH_USE", "skein_drivers_model.openai:OpenAISpeech")
    needs("SKEIN_DRIVERS__SPEECH__API_KEY", "SKEIN_DRIVERS__SPEECH__SPEAK_MODEL")
    needs("SKEIN_DRIVERS__SPEECH__VOICE")
    if speech.endswith("OpenAISpeech"):
        needs("SKEIN_DRIVERS__SPEECH__MODEL")
    root = project(tmp_path, "skein_drivers_model.openai:OpenAIModel", speech)
    feature = root / "features" / "say.feature"
    feature.write_text(
        "FEATURE: Say\n\n  SCENARIO: Main\n"
        "    WHEN Hello from Skein. is spoken into hello.mp3\n      AS [said]\n"
    )
    result = Skein(root).run(feature, executor="inline")
    assert result.status == "passed", result.explain()
    assert result.outputs("said")["bytes"] > 0
