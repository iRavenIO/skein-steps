# Stage 4 · The ticket-triage example

Result: a project someone can clone and run in one minute on fakes, and with one variable on OpenAI.

Read first: [docs/steps.md · The example project](../docs/steps.md#the-example-project-examplesticket-triage).

---

### T4.1 · The project

Build: everything in the example's tree, with the features of docs/steps.md in the language of core 0.2.1: 24 invented tickets (eight per label, plain short texts, no real names or companies), `data/labels.csv` with their right labels, `fixtures/model.yaml` with matching answers (two of them wrong on purpose, so `evaluate` has something to find), `skein.toml` (`files` on `LocalFiles`; `model` on the fake, with `contract = "skein_drivers_model:Model"`), `config/drivers/model.yaml` with `model:` set to a placeholder and a comment that it must be replaced, `features/triage.feature` and `features/triage-each.feature`.

Tests (`tests/test_triage.py`): the run passes on fakes; the `output` file of `classify_rows` has 24 rows with labels; `counts` matches the fake's answers; `evaluate` gives `label` an accuracy of 22/24 and its report has the two differences; the judge passes; `triage-each.feature` with `--input tickets=data/tickets.csv` runs 24 passes and writes the same labels in order; `logs/triage/<run_id>.jsonl` exists, starts with `run.started`, ends with `run.finished`, and contains driver records of both `files` and `model`; `skein check` on the project has no problems; `skein config model` with the real binding and no key exits 2 and names `SKEIN_DRIVERS__MODEL__API_KEY`.

Done when:
```console
uv run pytest examples/ticket-triage -q
make check
```

---

### T4.2 · The README and a live run

Build:
- `examples/ticket-triage/README.md`: what it does, the run on fakes (`skein run features/triage.feature`), the run on OpenAI (the YAML model name, the variable, `--driver model=skein_drivers_model.openai:OpenAIModel`), where the outputs and the log are, and `skein runs`/`skein resume` in two lines. Under 70 lines.
- `tests/test_live.py`, marked `live`: the same feature on OpenAI with the first 6 tickets only (a `--input`-free way: a second feature `triage-small.feature` that reads `data/tickets-small.csv`).

Done when:
```console
make check
```
The live test is run once by hand if a key is available; the report says whether it was and pastes the run's metrics.
