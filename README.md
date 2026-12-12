# skein-steps

Step packages for [Skein](https://github.com/iRavenIO/Skein). A step is one line of a feature file, written in one Python file.

| Package | Steps | Needs |
|---|---|---|
| `skein-steps-data` | read rows, read a document, count rows, list files, write rows, compare with labelled data; index files, join files, hash chunks | the `files` driver |
| `skein-steps-ai` | ask, classify, extract, judge, classify each row of a file or of a part of one, ask about a file, index documents, retrieve passages | the `model` and `search` drivers (and `files`) |

The drivers are in [skein-drivers](https://github.com/iRavenIO/skein-drivers). The full list, with patterns and outputs: [docs/steps.md](docs/steps.md).

```gherkin
FEATURE: Triage support tickets

  WHEN each row of data/tickets.csv is classified by text as one of bug, billing, question into triaged.jsonl
    AS [triage]
  THEN {triage.output} is compared with data/labels.csv by id
  AND {triage.counts} is judged with the rubric
    """
    Pass if no single label has more than two thirds of the tickets.
    """
```

These packages hold only steps that many projects would write the same way. The logic of one problem (when to escalate, what makes an answer valid) is a step in that project's own `steps/` folder: [docs/steps.md · What belongs in a package](docs/steps.md#what-belongs-in-a-package).

A whole project to try, on fakes in a minute or on OpenAI with one variable: [examples/ticket-triage](examples/ticket-triage/README.md).

```console
uv sync --all-extras
make check                                  # style, types, tests without network, skein lint, wiki, STEPS.md
uv run python scripts/steps_md.py           # rewrite STEPS.md after a step changes
```

Status: version 0.1.0 of both packages, built for the core's version 0.2.1 and its language ([core docs/20](https://github.com/iRavenIO/Skein/blob/main/docs/20-language-0.2.1.md)); see [CHANGELOG.md](CHANGELOG.md). Every step: [STEPS.md](STEPS.md).

- One page per step: [wiki/](wiki/Home.md).
- Adding a step: [CONTRIBUTING.md](CONTRIBUTING.md). Every package is checked against the core's interface 0 by `skein lint` in CI.

## License

Apache 2.0
