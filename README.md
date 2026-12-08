# skein-steps

Step packages for [Skein](https://github.com/iRavenIO/Skein). A step is one line of a feature file, written in one Python file.

| Package | Steps | Needs |
|---|---|---|
| `skein-steps-data` | read rows, read a document, count rows, list files, write rows | the `files` driver |
| `skein-steps-ai` | ask, classify, extract, judge, classify each row of a file | the `model` driver (and `files`) |

The drivers are in [skein-drivers](https://github.com/iRavenIO/skein-drivers). The full list, with patterns and outputs: [docs/steps.md](docs/steps.md).

```gherkin
Feature: Triage support tickets

  Scenario: Main
    Then classify each row of data/tickets.csv by text as one of bug, billing, question into out/triaged.jsonl
    Then judge {classify_rows.counts} with the rubric
      """
      Pass if no single label has more than two thirds of the tickets.
      """
```

A whole project to try: [examples/ticket-triage](docs/steps.md#the-example-project-examplesticket-triage).

Status: planned. See [tasks/](tasks/README.md).

- One page per step: [wiki/](wiki/Home.md).
- Adding a step: [CONTRIBUTING.md](CONTRIBUTING.md). Every package is checked against the core's interface 0 by `skein lint` in CI.

## License

Apache 2.0
