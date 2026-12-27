"""The forms of the labels of `classify` (T10.2)."""

from __future__ import annotations

import json
from typing import Any

import pytest

NAMES = ["bug", "billing"]
OBJECTS = [
    {"label": "bug", "description": "something does not work", "examples": ["The app crashes."]},
    {"label": "billing", "description": "money or an invoice"},
]
LINE = "  WHEN {input.text} is classified as one of %s\n    AS [c]\n"


def reply(completion: Any, label: str = "bug") -> Any:
    listed = [{"label": label, "probability": 1.0}]
    return completion({"label": label, "reason": "x", "probabilities": listed})


def local_steps(project: Any) -> None:
    toml = project.root / "skein.toml"
    toml.write_text(toml.read_text().replace("steps = [", 'steps = ["steps/", '))


def sent(model: Any) -> dict[str, Any]:
    [(_, arguments)] = model.calls
    return dict(arguments)


@pytest.mark.parametrize("given", ["bug, billing", NAMES, OBJECTS])
def test_each_form_gives_the_same_labels(project: Any, completion: Any, given: Any) -> None:
    model = project.model(reply(completion))
    inputs = {"text": "It crashes.", "labels": given}
    run = project.run(LINE % "{input.labels}", drivers={"model": model}, inputs=inputs)
    assert run.status == "passed", run.explain()
    assert sent(model)["schema"]["properties"]["label"]["enum"] == NAMES


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("labels.json", json.dumps(OBJECTS)),
        ("labels.yaml", "- label: bug\n- label: billing\n"),
        ("labels.jsonl", "".join(json.dumps(item) + "\n" for item in OBJECTS)),
    ],
)
def test_a_file_of_labels(project: Any, completion: Any, name: str, content: str) -> None:
    local_steps(project)
    project.write(f"words/{name}", content)
    project.write(
        "steps/label_file.py",
        "from skein import File, Result, given\n\n\n"
        '@given("the file of labels {source:file}", outputs={"file": File})\n'
        "def label_file(ctx, source) -> Result:\n"
        '    """Give a file on."""\n'
        "    target = ctx.workdir / source.path.name\n"
        "    target.write_bytes(source.path.read_bytes())\n"
        '    return Result(0, outputs={"file": File(target)})\n',
    )
    model = project.model(reply(completion))
    body = f"  GIVEN the file of labels words/{name}\n    AS [l]\n" + LINE % "{l.file}"
    run = project.run(body, drivers={"model": model}, inputs={"text": "It crashes."})
    assert run.status == "passed", run.explain()
    assert sent(model)["schema"]["properties"]["label"]["enum"] == NAMES


def test_descriptions_and_examples_reach_the_prompt(project: Any, completion: Any) -> None:
    model = project.model(reply(completion))
    inputs = {"text": "x", "labels": OBJECTS}
    project.run(LINE % "{input.labels}", drivers={"model": model}, inputs=inputs)
    prompt = sent(model)["prompt"]
    assert "- bug: something does not work (for example: The app crashes.)" in prompt
    assert "- billing: money or an invoice" in prompt


@pytest.mark.parametrize(
    ("labels", "message"),
    [
        (["bug", "bug"], "'bug' is there twice"),
        ([*OBJECTS, {"label": "bug"}], "'bug' is there twice"),
        ([{"description": "x"}], "label 1 has no `label`"),
        (["bug", " "], "label 2 has no `label`"),
        ([{"label": "bug", "colour": "red"}], "label 1 has the unknown field 'colour'"),
        ([{"label": "bug", "examples": "one"}], "examples is a list of texts"),
        ([3], "label 1 is 3"),
        ([], "no labels were given"),
    ],
)
def test_bad_labels_fail_and_name_the_item(project: Any, labels: Any, message: str) -> None:
    model = project.model()
    inputs = {"text": "x", "labels": labels}
    run = project.run(LINE % "{input.labels}", drivers={"model": model}, inputs=inputs)
    assert run.status == "failed" and message in run.explain()
    assert model.calls == []


def test_the_labels_of_the_config_and_a_row_template(project: Any, completion: Any) -> None:
    toml = project.root / "skein.toml"
    toml.write_text(
        toml.read_text()
        + '\n[[config.ticket_labels]]\nlabel = "bug"\ndescription = "something does not work"\n'
        + '\n[[config.ticket_labels]]\nlabel = "billing"\n'
    )
    model = project.model(reply(completion), reply(completion, "billing"))
    body = (
        "  RUN [Sort]\n    AS [sorted]\n\n"
        "  SCENARIO OUTLINE: Sort\n"
        "    WHEN {ticket.Subject} / {ticket.Issue} is classified as one of "
        "{config.ticket_labels}\n      AS [kind]\n"
        "    RETURN {kind.label}\n\n"
        "    PER [ticket] IN {input.tickets}\n"
    )
    tickets = [{"Subject": "Crash", "Issue": "It stops."}, {"Subject": "Bill", "Issue": "Twice."}]
    run = project.run(body, drivers={"model": model}, inputs={"tickets": tickets})
    assert run.status == "passed", run.explain()
    prompts = [arguments["prompt"] for _, arguments in model.calls]
    assert "<text>Crash / It stops.</text>" in prompts[0]
    assert "<text>Bill / Twice.</text>" in prompts[1]
    assert "- bug: something does not work" in prompts[0]
