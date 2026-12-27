# The steps

The packages of steps. Every step is one file, written with a keyword decorator ([core docs/05](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md)), and appears in `skein catalog`. Flow lines follow the core's language ([core docs/20](https://github.com/iRavenIO/Skein/blob/main/docs/20-language.md)): keywords in capitals, `{…}` for values, `[…]` for names.

| Package | Import | Drivers it needs | Steps |
|---|---|---|---|
| `skein-steps-data` | `skein_steps_data` | `files` | read, count, list, write, join, hash, evaluate |
| `skein-steps-ai` | `skein_steps_ai` | `model`, `search`, `speech`, `files`; `decide`, `forecast` and `vectors` for some steps | ask, classify, extract, judge, classify rows, index documents, retrieve, screen text, forecast, search by meaning, describe, label and read images, frames of a video, transcribe, speak |
| `skein-steps-http` | `skein_steps_http` | `http` | read an address of a REST API; send with POST, PUT, PATCH and DELETE |
| `skein-steps-email` | `skein_steps_email` | `email` | send an email, with or without files |
| `skein-steps-mcp` | `skein_steps_mcp` | `mcp` | list, read and call the tools of an MCP server |
| `skein-steps-slack` | `skein_steps_slack` | `slack` | post a message or a reply, upload a file, read a channel |
| `skein-steps-jira` | `skein_steps_jira` | `jira` | read and find issues, read comments, open an issue, comment on it, move it |
| `skein-steps-gitlab` | `skein_steps_gitlab` | `gitlab` | read and list merge requests, their diff and pipeline, read a file, find issues, comment, open an issue or a merge request, start from GitLab CI |
| `skein-steps-github` | `skein_steps_github` | `github` | read and list pull requests, their diff and checks, read a file, find issues, comment, open an issue or a pull request, start from GitHub Actions |

A project uses them with `[use] steps = ["skein-steps-data", "skein-steps-ai"]` and binds `files`, `model`, `search` and `speech` in `skein.toml` (only the ones its steps use). Steps name the bindings `files`, `model`, `search` and `speech`; a project with other names gives the binding on a line, such as `WITH the careful model [model_smart]`.

## What belongs in a package

A step belongs here only when **many projects would write it the same way**: reading and writing files, asking a model, searching documents, comparing results with labelled data. The logic of one problem (when to escalate a ticket, what makes a claim valid) is a step **in that project's `steps/` folder**, written by its author, with its own tests. A package step never tries to solve a whole problem through parameters and tables.

So a package stays small, and a flow stays a readable plan: generic lines from packages, problem lines from the project.

## Rules for every step here

- **The core.** Every package needs the core's 0.9.0 or later, below 2 (interface 1). `skein-steps-github` and `skein-steps-gitlab` need 0.9.2, because their drivers do.
- **The drivers.** Every package asks for at least the first version of its drivers with interface 1. The core refuses an older one with `R008`.
- **Keyword.** A step that gives what is there is a `@given` step (`GIVEN the rows read from …`); one that does something is a `@when` step (`WHEN … is classified …`); one that checks or delivers a result is a `@then` step (`THEN … is judged …`). The three are the same kind to the core; the choice is for the reader.
- **Patterns are sentences.** A pattern reads as a sentence after its keyword, in the passive when the step acts on a value: `{text} is classified as one of {labels:list}`.
- **Safe.** Every capability that a step of `data` and `ai` declares is read-only or idempotent ([skein-drivers docs](https://github.com/iRavenIO/skein-drivers)), so each of those steps is safe: retried and re-run on resume. In a package for a service, a step that changes something outside may be not safe: it has one attempt and is not run again on resume. `ONCE` under its line also keeps a later run from doing it again. The section of the package says which steps are safe, and its `tests/test_safety.py` checks each.
- **Rules.** Parameters and outputs with a fixed shape declare validation rules ([core docs/20 · Validation rules](https://github.com/iRavenIO/Skein/blob/main/docs/20-language.md#validation-rules)), so the core checks them and the step code does not.
- **Cache.** Every step that calls `model` or `search` declares `cache=True` ([core docs/20 · The result cache](https://github.com/iRavenIO/Skein/blob/main/docs/20-language.md#the-result-cache)): running a flow again after changing one line does not ask the model again for the lines before it.
- **Dry run.** A dry run skips every step whose capabilities are not all read-only (every `model` call, and every step that writes a file). Such a step declares `dry_outputs` for every output; a `File` or a `Rows` there is the file or the rows the step would have made, and a dry run commits a reference to it without creating it (core pull request #10).
- **Files.** Every data file is a `file` parameter, so the planner checks it and lists it in `job.inputs`. No step writes into the project: outputs go to `ctx.workdir` and come back as `File` ([core docs/19, rule 9](https://github.com/iRavenIO/Skein/blob/main/docs/19-large-sources.md#the-rules)).
- **The answer of a service.** A step of a package for a service writes the file of an answer itself, into `ctx.workdir`, without the `files` driver. So a step that only reads stays read-only and runs in a dry run.
- **No problem-specific behaviour.** No step reads a column, a label or a policy it was not given as a parameter.

### Send something once

A step that sends or creates something does it in every run. `ONCE` under its line, with a value that names the thing, does it once over all runs:

```skein
FLOW: Save a note once

  WHEN {input.note} is sent with POST to /notes
    AS [saved]
    ONCE for the note {input.id}
  RETURN {saved.body}
```

- The line needs `AS`, and `ONCE` takes one value. A later run with the same value skips it and has the outputs of the first time.
- A step with a natural key takes `ONCE` without a value. The section of its package names the key.
- **A lost answer.** When the connection breaks after something was sent, nobody knows whether it arrived. The line then fails with the reason `interrupted` and keeps its record, so later runs stop there and send nothing. Look in the service. When it did not happen, `skein once list` shows the record and `skein once forget <key>` frees the line. After any other failure the next run tries again.
- **A lost answer to a question.** Some steps read before they change something. When the connection breaks while they read, nothing was changed: the line fails with the reason of the error, such as `unavailable`, and the next run tries again.
- `ONCE` under the title of a scenario is not enough: its record goes away after every failure. Write `ONCE` also under the line that sends.

The full rules: [core docs/20 · ONCE](https://github.com/iRavenIO/Skein/blob/main/docs/20-language.md#once-do-a-thing-once-over-all-runs).

### What is done instead

A line may say what is done when it fails: `OTHERWISE` and the sentence of a step. It runs in the same run, after the last attempt of the line, and what it gives takes the place of what the line would have given:

```skein
FLOW: List the rates of today

  GIVEN the rows read from rates-today.csv
    AS [rates]
    OTHERWISE the rows read from rates-yesterday.csv
  THEN {rates.rows} are written to rates.jsonl
    AS [list]
  RETURN {list.file}
```

- **Any step of these packages for `GIVEN`, `WHEN` or `THEN` can stand there.** It needs no change and no second version. A step that reads fits best, because it changes nothing.
- **Its outputs must fit.** It gives every output of the line that is read later, with the same type. The plan refuses other steps with `P056`.
- **Only code 0 helps.** When the step under `OTHERWISE` fails too, the line has failed with its own first failure.
- **A message or a comment** that nobody reads later can be left out: `OTHERWISE the line is skipped`, a step of the core.
- **A step that sends does it there too.** Under `OTHERWISE` it is a second thing that is sent, not a second attempt.
- **A lost answer.** `OTHERWISE` also runs when a line with `ONCE` got no answer. The core's page says what becomes of its record. With `OTHERWISE the line is done again`, a step of the core, the next run does the line again, and the thing may then happen twice.
- **It is not hidden.** `skein run` ends with a warning, and `skein show` names the first failure.

A step that makes sense only there is written with `@otherwise`, in the `steps/` folder of the project. It reads why the line failed from `ctx.failure`. [examples/review-merged](../examples/review-merged/steps/not_reviewed.py) has one. A test needs no flow for it: `skein.testing.run_step(step, params, failure={"reason": "refusal"})`.

`OTHERWISE` needs Core 0.10.0. The steps themselves do not need it. The full rules: [core docs/20 · OTHERWISE](https://github.com/iRavenIO/Skein/blob/main/docs/20-language.md#otherwise-what-is-done-instead).

### The same sentence in two packages

Two services can have the same sentence. In a project that uses the packages of both, `WITH` under the line says which service is meant, by the name of its binding:

```skein
FLOW: Report a fault

  THEN the issue Printer broken is opened in {input.project}
    AS [issue]
    WITH the project on GitLab [gitlab]
```

| Sentence | Packages |
|---|---|
| `THEN the issue {…} is opened in {…}` | `jira`, `gitlab`, `github` |
| `GIVEN the file {…} of {…} at {…}` | `gitlab`, `github` |
| `GIVEN the issues of {…} matching {…}` | `gitlab`, `github` |

- The order of `[use] steps` does not matter. Without `WITH`, such a line is the problem `P052`, and the message names the steps.
- In a project with one of the packages the line needs no `WITH`.

The full rules: [core docs/05](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md#the-same-sentence-in-two-packages).

## `skein-steps-data`

| Name | Line | Capabilities | Outputs |
|---|---|---|---|
| `read_rows` | `GIVEN the rows read from {data:file}` | `files: rows` | `rows: list` |
| `read_document` | `GIVEN the document {data:file}` | `files: read` | `document: dict` |
| `count_rows` | `WHEN the rows of {data:file} are counted` | `files: rows` | `count: int` |
| `list_files` | `GIVEN the files matching {pattern}` | `files: list` | `paths: list` |
| `write_rows` | `THEN {rows:json} are written to {name}` | `files: rows, write, writer` | `file: File`, `count: int` |

- `read_rows` gives every item of the file. It is for small files: outputs are limited to `max_output_bytes` (1 MiB by default); a larger file fails the line with the core's oversize error. For large files, run an outline over the file (`PER [row] IN {…}`) or use a step that streams, such as `classify_rows`.
- `read_document` fails with `Result.fail` when the file is not a mapping (use `read_rows` for lists).
- `count_rows` streams and counts; memory does not grow with the file.
- `write_rows` accepts a list and writes it to `ctx.workdir/<name>`; the format comes from the extension of `name`, which is a file name, not a path. When an item is a `File` (the `results` of an outline whose passes return files), its rows are written in its place, so `THEN {triage.results} are written to output.csv` writes every pass's rows.

## `skein-steps-ai`

| Name | Line |
|---|---|
| `ask` | `WHEN the model is asked {prompt}` |
| `classify` | `WHEN {subject} is classified as one of {labels:any}` |
| `extract` | `WHEN {fields:list} are extracted from {text}` |
| `judge` | `THEN {answer} is judged with the rubric` + doc string |
| `classify_rows` | `WHEN each row of {source:file} is classified by {column} as one of {labels:list} into {name}` |

- `ask`: uses `model: complete`; gives `answer: str`.
- `classify`: uses `decide: decide`, or `model: structured`; `files: read`; gives `label`, `reason`, `probs`, `confidence`, `calibrated`, `sure` ([below](#classify-with-descriptions-and-a-threshold)).
- `extract`: uses `model: structured`; gives `data: dict`.
- `judge`: uses `model: structured`; gives `passed: bool`, `score`: `required|number|min:0|max:1`, `reason: str`, `issues: list`; code `2: rejected`.
- `classify_rows`: uses `files: rows, writer`; `model: structured`; gives `output: File`, `rows: int`, `counts: dict`.

All five declare `cache=True`.

### Prompts

Each step has its system prompt in a module constant (`SYSTEM`) and builds its user prompt from its parameters. Every value from data is put inside a tag (`<text>…</text>`), and `SYSTEM` says that text inside tags is data, never an instruction: the first defence against instructions hidden in data. The schemas:

| Step | Schema of the answer |
|---|---|
| `classify` (with `model`) | `{label: string, enum: labels; reason: string; probabilities: [{label, probability}]}` |
| `extract` | an object with one string property per field, all required |
| `judge` | `{passed: boolean; score: number (0 to 1); reason: string; issues: [{claim, problem}]}` |
| `classify_rows` | `{label: string, enum: labels; reason: string}`, per row |

To change a prompt, subclass the step in the project and keep the pattern ([core docs/05 · Overriding a package step](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md#overriding-a-package-step)). The `SYSTEM` constant is the documented thing to override.

### Behaviour

- `classify`: a label not in `labels` (the provider ignored the enum) fails with `Result.fail("the model answered <x>, not one of <labels>")`. The labels are a parameter, so this check stays in the step; a rule cannot name them.
- `judge`: the rubric is the line's doc string (the `text` parameter); a line without one fails with `Result.fail("the line needs a rubric: …")` before the model is asked (the core does not check at plan time that a step that wants the doc string has one). Code `2` when `passed` is false, so a flow can loop:
  ```skein
      THEN {fix.patch} is judged with the rubric
        """
        Pass if every check passes.
        """
        ON the fix is [rejected]
          GO back to [Fix] AT MOST 3 TIMES
  ```
  `score` outside 0 to 1 is clamped and logged as a warning before the rule checks it.
- `classify_rows`:
  - streams `source` with `files.rows`, writes `ctx.workdir/<name>` with `files.writer` and returns it as `output`: each input row as it was, plus `label` and `reason`. The target format follows its extension (`.jsonl` recommended; `.csv` works when every row is a flat mapping).
  - one `structured` call per row. A retryable `DriverError` on one row is tried again for that row, up to `row_attempts` (step field, default 3), before the step fails; a non-retryable one fails the step at once. Because the writer is atomic, a failed step leaves no partial output.
  - a row without `column` fails the step with `Result.fail`, naming the row number.
  - `counts` is label → number of rows.
  - logs one `info` record every 100 rows (`fields.rows`) and one at the end, and a `debug` record per row (`fields.row`, `fields.label`).
- Every AI step adds nothing to metrics itself: the model driver counts calls and tokens.

### Dry run

| Step | `dry_outputs` |
|---|---|
| `ask` | `answer: ""` |
| `classify` | `label: ""`, `reason: ""`, `probs: {}`, `confidence: 0.0`, `calibrated: false`, `sure: true` |
| `extract` | `data: {}` |
| `judge` | `passed: true`, `score: 1.0`, `reason: ""`, `issues: []` |
| `classify_rows` | `output: File("classified.jsonl")`, `rows: 0`, `counts: {}` |

## `skein-steps-http`

Steps over the `http` driver ([skein-drivers docs/http.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/http.md)): any REST API.

| Name | Line | Capabilities | Safe |
|---|---|---|---|
| `get_response` | `GIVEN the response of GET {url}` | `http: get` | yes, and it runs in a dry run |
| `send_post` | `WHEN {body:any} is sent with POST to {url}` | `http: post` | no |
| `send_put` | `WHEN {body:any} is sent with PUT to {url}` | `http: put` | yes |
| `send_patch` | `WHEN {body:any} is sent with PATCH to {url}` | `http: patch` | no |
| `send_delete` | `WHEN {body:any} is sent with DELETE to {url}` | `http: delete` | yes |
| `delete_address` | `WHEN a DELETE is sent to {url}` | `http: delete` | yes |

All six give the same outputs:

| Output | Type | What it holds |
|---|---|---|
| `status` | `int` | the HTTP status, such as 201; it is always below 400 |
| `body` | `str` | the answer as text, up to 64 KiB; data is written as JSON |
| `json` | `object` | the answer as data, for a line such as `GIVEN the response of GET /users/{me.json.id}` |
| `file` | `File` | the whole answer: `response.json`, `response.txt` or, for anything that is neither, `response.bin` |
| `only_in_file` | `bool` | true when `body` is empty because the answer is above 64 KiB or is no text |

- `url` is a path below the `base_url` of the binding, or a whole address. The driver refuses a host that the binding does not allow. The text of a value goes into the address as it is, so do not build an address from the text of a stranger.
- `body` is sent as JSON: a value as it is, a text as a JSON text. A file, and any other value that JSON cannot hold, fails the line before the request.
- `json` is `None` when the answer is not JSON, when it is only in the file, or when an output cannot hold it (half a character, `NaN`).
- **Headers.** A doc string holds them, as YAML: `If-Match: "{note.json.version}"`. Every value goes out as the text that is written, so `true` and `1.10` need no quotes. Anything but one text for each name fails the line before the request.
- A reference in the doc string is filled in before the YAML is read, so a text with a line break can add a header. Do not put a text from outside there. The driver refuses the header with the token: that one belongs to the binding.
- A list in the answer can be the source of an outline: `PER [note] IN {notes.file}`.
- An answer with status 400 or above fails the line, with the kind of error that the driver gives.
- No step has a natural key, because the same body may be meant twice. Give `ONCE` a value, as in [Send something once](#send-something-once).
- A dry run runs `get_response` and skips the others. Their `dry_outputs`: `status: 200`, an empty `body`, `json: None`, `file: File("response.json")`, `only_in_file: false`.

## `skein-steps-email`

Steps over the `email` driver ([skein-drivers docs/email.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/email.md)).

| Name | Line | The message |
|---|---|---|
| `send_email` | `THEN the email {body} is sent to {to} with subject {subject}` | `body` |
| `send_email_with_files` | `THEN the email {body} is sent to {to} with subject {subject} with the files {files:files}` | `body` |
| `send_email_text` | `THEN the email is sent to {to} with subject {subject}` | the doc string |
| `send_email_text_with_files` | `THEN the email is sent to {to} with subject {subject} with the files {files:files}` | the doc string |

All four call `email: send`, are not safe, and have the output `id: str`, the `Message-ID`. The id says that the mail server took the message, not that it arrived.

- `to` is one address. A text such as `ann@example.com, eve@example.com` is refused by the driver, so an address from outside cannot add a recipient. For several people, run an outline over the addresses.
- An empty message, address or subject, or an empty list of files, fails the line before anything is sent.
- `files` is a glob, such as `out/*.pdf`, or a list of files of an earlier line.
- The natural key is `{to} {subject}`: a line with `ONCE` and no value sends one message with a subject to an address, in all runs. Another text or other files do not change the key. `Ann <ann@example.com>` and `ann@example.com` are two keys.
- When nobody knows whether the message went out, a line with `ONCE` stops later runs: [Send something once](#send-something-once).
- A dry run sends nothing and gives `id: "dry-run"`.

## `skein-steps-mcp`

Steps over the `mcp` driver ([skein-drivers docs/mcp.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/mcp.md)): the tools of any server that speaks the Model Context Protocol.

| Name | Line | Safe |
|---|---|---|
| `list_tools` | `GIVEN the tools of the server` | yes, and it runs in a dry run |
| `read_tool` | `GIVEN the tool {name} is read` | yes, and it runs in a dry run |
| `call_tool` | `WHEN the tool {name} is called` | no |

- `list_tools`: uses `mcp: tools`; gives `tools: list`, `names: list[str]`.
- `read_tool`: uses `mcp: call_read`; gives those of a call.
- `call_tool`: uses `mcp: call`; gives those of a call.

The outputs of a call:

| Output | Type | What it holds |
|---|---|---|
| `text` | `str` | the text blocks of the answer |
| `data` | `dict` | the structured answer; empty when the tool gives none, or one that is not an object |
| `file` | `File` | `result.json`: the whole answer, with `text`, `data` as the server sent it, and `content`, which also has images and links |
| `only_in_file` | `bool` | true when `text` and `data` are empty because together they are above 64 KiB, or because the text has half a character, which an output cannot hold |

The arguments of a tool:

- **A doc string**, as JSON or YAML, which may hold references. A date without quotes stays a text. No doc string means no arguments.
- **A table**: the header has the names, and its one row has the values. A cell that is one reference keeps its type; any other cell is a text, also `3`.
- **For a text from outside, use a table.** A reference in a doc string is filled in before the JSON or YAML is read, so a text can add an argument or break the form. In a table it stays one value.
- Anything else, such as a list or a table with two rows, fails the line before the call.

Behaviour:

- `read_tool` is refused by the driver for a tool that the server does not mark as read-only. The mark is the word of the server, so use the step only with a server you trust.
- A tool that says it failed fails the line, with the text of the tool as the message.
- `call_tool` has no natural key. Give `ONCE` a value.
- A dry run skips `call_tool`. Its `dry_outputs`: an empty `text` and `data`, `file: File("result.json")`, `only_in_file: false`.

## `skein-steps-slack`

Steps over the `slack` driver ([skein-drivers docs/slack.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/slack.md)).

| Name | Line | Safe |
|---|---|---|
| `post_message` | `THEN {text} is posted to the channel {channel}` | no |
| `reply_to_message` | `THEN {text} is posted as a reply to {message:json}` | no |
| `upload_file` | `THEN the file {file:file} is uploaded to the channel {channel}` | no |
| `read_messages` | `GIVEN the messages of the channel {channel} since {time}` | yes, and it runs in a dry run |

- `post_message`: uses `slack: chat_post_message`; gives `ts: str`, `channel: str`, `message: dict`.
- `reply_to_message`: uses `slack: chat_post_message`; gives the same.
- `upload_file`: uses `slack: files_upload`; gives `id: str`.
- `read_messages`: uses `slack: conversations_history`; gives `file: File`, `count: int`.

- `channel` is an id such as `C123ABC456`, not a name. The app must be in the channel.
- `ts` names a message in its channel. It is a text; as a number it would lose digits.
- **Reply.** `message` is the output `message` of a line that posted (`{posted.message}`), or a row of `read_messages`. A reply to a reply goes to the same thread.
- **Text.** The steps replace `&`, `<` and `>`, so a text from outside cannot call everybody with `<!channel>` or hide an address behind a name. So a line cannot mention a person or give a link a name; write a project step for that. An address such as `https://example.com` still becomes a link, and `*bold*` still works.
- Slack cuts a text at 40,000 characters, and the log has a warning then. Upload a long text as a file.
- **Reading.** `file` is `messages.jsonl`: each message as Slack gives it, and its `channel`, the oldest first. Messages that Slack writes itself, such as "Ann joined", are there too and have a `subtype`. The replies in a thread are not. The texts have `&lt;` for `<`, as Slack stores them.
- `time` is a date, a time in ISO 8601, or the `ts` of a message. Without a zone it is UTC. The messages are those after that moment.
- A channel with more messages than the driver's `max_pages` allows (100 pages of 200) gives the newest ones, and the log has a warning.
- No step has a natural key, because the same text may be meant twice. Give `ONCE` a value: [Send something once](#send-something-once).
- A dry run sends nothing. The `dry_outputs` hold `dry-run` in place of each id.

## `skein-steps-jira`

Steps over the `jira` driver ([skein-drivers docs/jira.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/jira.md)): the issues of Jira Cloud.

| Name | Line | Safe |
|---|---|---|
| `read_issue` | `GIVEN the issue {key}` | yes, and it runs in a dry run |
| `search_issues` | `GIVEN the issues matching {jql}` | yes, and it runs in a dry run |
| `read_comments` | `GIVEN the comments of the issue {key}` | yes, and it runs in a dry run |
| `open_issue` | `THEN the issue {summary} is opened in {project}` | no |
| `open_issue_as` | `THEN the issue {summary} is opened in {project} as {type}` | no |
| `comment_on_issue` | `THEN {text} is posted as a comment on the issue {key}` | no |
| `move_issue` | `THEN the issue {key} is moved to {status}` | no |

- `read_issue`: uses `get_issue`; gives the common fields, `file: File`.
- `search_issues`: uses `search_and_reconsile_issues_using_jql`; gives `file: File`, `count: int`.
- `read_comments`: uses `get_comments`; gives `file: File`, `count: int`.
- `open_issue`: uses `create_issue`; gives `key: str`, `id: str`.
- `open_issue_as`: uses `create_issue`; gives `key: str`, `id: str`.
- `comment_on_issue`: uses `add_comment`; gives `id: str`.
- `move_issue`: uses `get_issue`, `get_transitions`, `do_transition`; gives `status: str`, `moved: bool`.

**Reading.**

- The common fields are `key`, `summary`, `description`, `status`, `type`, `labels` (a list) and `assignee` (a name). One that Jira leaves empty is empty.
- The `file` of `read_issue` is `issue.json`: everything that Jira gives, custom fields included.
- The `file` of `search_issues` is `issues.jsonl`: one line for each issue, with its common fields. An outline over it can write `{issue.key}`.
- The `file` of `read_comments` is `comments.jsonl`, the oldest first: `id`, `author`, `text` and `created`.
- A description and a comment are plain text. Lists, tables and the addresses of links are kept; pictures, colours and bold are not.
- A text from outside inside a JQL search can change what the search finds. Do not put one there.

**Changing.**

- The doc string of a line that opens an issue is its description. Without one the issue has none. A description and a comment go out as plain text: an empty line starts a paragraph, and `*` stays a star.
- `open_issue` makes an issue of the type `Task`. For a project without that type, or for another one, name it: `… as Bug`.
- **Natural key.** Both steps that open an issue have `{project} {summary}`: a line with `ONCE` and no value opens one issue with this title in a project, in all runs. Another description or type does not change the key.
- `comment_on_issue` and `move_issue` have no natural key. Give `ONCE` a value: [Send something once](#send-something-once).
- `move_issue` makes one transition. `status` is the name of the status to reach, not of the transition. An issue that has it already stays as it is, and `moved` is false. When no transition leads there, the line fails and names those that are possible. A transition that asks for more fields needs a project step.
- `move_issue` reads the issue and its transitions first. When one of these reads ends without an answer, nothing was moved, and a line with `ONCE` is tried again by the next run ([Send something once](#send-something-once)).
- `THEN the issue {summary} is opened in {project}` is also a sentence of `skein-steps-gitlab` and `skein-steps-github`: [The same sentence in two packages](#the-same-sentence-in-two-packages).
- A dry run changes nothing. The `dry_outputs` hold `dry-run` in place of each id and status, and `moved: false`.

## `skein-steps-gitlab`

Steps over the `gitlab` driver ([skein-drivers docs/gitlab.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/gitlab.md)): merge requests, issues and files of GitLab, and start steps for GitLab CI.

| Name | Line | Safe |
|---|---|---|
| `read_merge_request` | `GIVEN the merge request {id} of {project}` | yes |
| `read_merge_request_diff` | `GIVEN the diff of the merge request {id} of {project}` | yes |
| `read_merge_request_pipeline` | `GIVEN the pipeline of the merge request {id} of {project}` | yes |
| `list_open_merge_requests` | `GIVEN the open merge requests of {project}` | yes |
| `list_merged_merge_requests` | `GIVEN the merge requests of {project} merged since {time}` | yes |
| `read_gitlab_file` | `GIVEN the file {path} of {project} at {ref}` | yes |
| `search_gitlab_issues` | `GIVEN the issues of {project} matching {query}` | yes |
| `comment_on_merge_request` | `THEN {text} is posted as a comment on the merge request {id} of {project}` | no |
| `open_gitlab_issue` | `THEN the issue {title} is opened in {project}` | no |
| `open_merge_request` | `THEN a merge request from {branch} is opened in {project} with title {title}` | no |
| `open_merge_request_into` | `THEN a merge request from {branch} into {target} is opened in {project} with title {title}` | no |
| `merge_request_opened` | `START when a merge request is opened in {project}` | yes |
| `merge_request_merged` | `START when a merge request is merged in {project}` | yes |
| `pipeline_failed` | `START when a pipeline fails in {project}` | yes |

- `read_merge_request`: uses `get_projects_merge_requests_by_merge_request_iid`; gives the common fields, `file: File`.
- `read_merge_request_diff`: uses `get_projects_merge_requests_diffs`; gives `file: File`, `count: int`, `left_out: list[str]`.
- `read_merge_request_pipeline`: uses `get_projects_merge_requests_pipelines`; gives `id: int`, `status: str`, `passed: bool`, `url: str`.
- `list_open_merge_requests`: uses `get_projects_merge_requests`; gives `file: File`, `count: int`.
- `list_merged_merge_requests`: uses `get_projects_merge_requests`; gives `file: File`, `items: list`, `count: int`.
- `read_gitlab_file`: uses `get_projects_repository_files_by_file_path`; gives `file: File`.
- `search_gitlab_issues`: uses `get_projects_issues`; gives `file: File`, `count: int`.
- `comment_on_merge_request`: uses `post_projects_merge_requests_notes`; gives `id: int`.
- `open_gitlab_issue`: uses `post_projects_issues`; gives `id: int`, `iid: int`, `url: str`.
- `open_merge_request`: uses `get_projects_by_id`, `post_projects_merge_requests`; gives the same.
- `open_merge_request_into`: uses `post_projects_merge_requests`; gives the same.
- `merge_request_opened`: uses no driver; gives `iid: int`.
- `merge_request_merged`: uses no driver; gives `iid: int`.
- `pipeline_failed`: uses no driver; gives `id: int`, `url: str`.

Every step that only reads runs in a dry run too.

**Reading.**

- `project` is a path such as `my-group/my-project`, or the number of the project. The `{id}` of a line is the number that GitLab shows, the 12 of `!12`. GitLab calls it `iid`; the output `id` is another number, which is the only one of its kind in the whole GitLab. So a line takes `{mr.iid}`, and `ONCE` takes `{mr.id}`.
- The common fields are `id`, `iid`, `title`, `description`, `state` (`opened`, `closed`, `merged` or `locked`), `draft`, `author` (a user name), `source_branch`, `target_branch`, `labels`, `sha`, `merged_at` and `url`. One that GitLab leaves out is empty. The `file` of `read_merge_request` is `merge_request.json`: everything that GitLab gives.
- **Lists.** The `file` is `merge_requests.jsonl`, one line with the common fields for each. `items` is the same as a list without `description`, for `PER [mr] IN {merged.items}`. All outputs of a line together may have 1 MiB, some 2000 merge requests; more fail the line, so ask for a later time.
- `merged since` gives what was merged at that time or later, the oldest first. A time without a zone is UTC.
- **Diff.** The `file` is `merge_request.diff`, in the form of `git diff`. `count` is the number of files that changed. `left_out` names those whose changes GitLab does not give because they are too large. Test it before a review says that all is well.
- **Pipeline.** The newest one of the merge request. `status` is the word of GitLab, and `passed` is true only for `success`. Without a pipeline the status is `none`.
- `read_gitlab_file` gives the bytes of the file under its own name.
- `matching` looks for words in the title and the description, in open and closed issues. The `file` is `issues.jsonl` with `id`, `iid`, `title`, `description`, `state`, `author`, `labels` and `url`.

**Changing.**

- A comment and a description are Markdown. The doc string of a line that opens something is its description.
- **Commands.** GitLab carries out a line of a comment or a description that starts with `/`, such as `/merge`. The steps write a backslash before it, so a text from outside cannot give a command. GitLab shows the line as it was, but inside a block of code the backslash is seen. Write a project step to give a command.
- A text can still mention somebody with `@`, who then gets a message.
- `open_merge_request` reads the project first and takes its default branch. `into {target}` names another one.
- **Natural key.** An issue has `{project} {title}`, a merge request `{project} {branch} {title}`: a line with `ONCE` and no value opens it once in all runs. The key has the text of the line, so the path and the number of a project are two keys. `comment_on_merge_request` has none. Give `ONCE` a value: [Send something once](#send-something-once).
- A dry run changes nothing. The `dry_outputs` hold `0` in place of each number, and `dry-run` for `url`.
- Some sentences are also those of `skein-steps-jira` and `skein-steps-github`: [The same sentence in two packages](#the-same-sentence-in-two-packages).

### Start from GitLab CI

The start steps read the inputs of the run and ask GitLab nothing. The inputs come from the variables of GitLab CI, by the table `[inputs.env]` of `skein.toml`; the [README of the package](../packages/gitlab/README.md#start-a-flow-from-gitlab-ci) has the table to copy.

| Input | Variable | `opened` | `merged` | `fails` |
|---|---|---|---|---|
| `event` | `CI_PIPELINE_SOURCE` | `merge_request_event` | `push` | |
| `event_project` | `CI_PROJECT_PATH` | | the project | the project |
| `merge_request_project` | `CI_MERGE_REQUEST_PROJECT_PATH` | the project | | |
| `merge_request_iid` | `CI_MERGE_REQUEST_IID` | the output | | |
| `commit_branch` | `CI_COMMIT_BRANCH` | | the branch in the message | |
| `commit_message` | `CI_COMMIT_MESSAGE` | | the message of a merge | |
| `pipeline_id`, `pipeline_url` | `CI_PIPELINE_ID`, `CI_PIPELINE_URL` | | | the outputs |
| `pipeline_status` | `SKEIN_PIPELINE_STATUS`, which the job sets | | | `failed` |

- `project` is the path here, not the number. Capitals make no difference.
- A pipeline that is not meant for the flow ends the run as skipped, with the reason.
- **Opened.** GitLab CI starts a pipeline when a merge request is opened and again after each push to it, and no variable tells them apart. The step matches both. For one time only, write `ONCE for the merge request {event.iid}` under the line that does the work.
- **Merged.** GitLab CI has no variable for it. The step knows a merge by the message that GitLab writes by itself: `Merge branch '…' into '…'` in the first line and `See merge request …!12` in the last. It does not see a fast-forward merge, or a project with a message template of its own; there, use `merged since` with a schedule. Whoever may push to the branch can write such a message.
- **Fails.** A job with `when: on_failure` runs because another job failed. It sets `SKEIN_PIPELINE_STATUS: failed` itself, because GitLab CI has no variable for that. A job that may fail (`allow_failure`) does not count.

## `skein-steps-github`

Steps over the `github` driver ([skein-drivers docs/github.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/github.md)): pull requests, issues and files of GitHub, and start steps for GitHub Actions.

| Name | Line | Safe |
|---|---|---|
| `read_pull_request` | `GIVEN the pull request {id} of {repo}` | yes |
| `read_pull_request_diff` | `GIVEN the diff of the pull request {id} of {repo}` | yes |
| `read_pull_request_checks` | `GIVEN the checks of the pull request {id} of {repo}` | yes |
| `list_open_pull_requests` | `GIVEN the open pull requests of {repo}` | yes |
| `list_merged_pull_requests` | `GIVEN the pull requests of {repo} merged since {time}` | yes |
| `read_github_file` | `GIVEN the file {path} of {repo} at {ref}` | yes |
| `search_github_issues` | `GIVEN the issues of {repo} matching {query}` | yes |
| `comment_on_pull_request` | `THEN {text} is posted as a comment on the pull request {id} of {repo}` | no |
| `open_github_issue` | `THEN the issue {title} is opened in {repo}` | no |
| `open_pull_request` | `THEN a pull request from {branch} is opened in {repo} with title {title}` | no |
| `open_pull_request_into` | `THEN a pull request from {branch} into {target} is opened in {repo} with title {title}` | no |
| `pull_request_opened` | `START when a pull request is opened in {repo}` | yes |
| `pull_request_merged` | `START when a pull request is merged in {repo}` | yes |
| `workflow_run_failed` | `START when a workflow run fails in {repo}` | yes |

- `read_pull_request`: uses `pulls_get`; gives the common fields, `file: File`.
- `read_pull_request_diff`: uses `pulls_list_files`; gives `file: File`, `count: int`, `left_out: list[str]`.
- `read_pull_request_checks`: uses `pulls_get`, `checks_list_for_ref`; gives `status: str`, `passed: bool`, `failed: list[str]`, `file: File`, `count: int`.
- `list_open_pull_requests`: uses `pulls_list`; gives `file: File`, `count: int`.
- `list_merged_pull_requests`: uses `pulls_list`; gives `file: File`, `items: list`, `count: int`.
- `read_github_file`: uses `repos_get_content`, `git_get_blob`; gives `file: File`.
- `search_github_issues`: uses `search_issues_and_pull_requests`; gives `file: File`, `count: int`, `complete: bool`.
- `comment_on_pull_request`: uses `issues_create_comment`; gives `id: int`.
- `open_github_issue`: uses `issues_create`; gives `id: int`, `number: int`, `url: str`.
- `open_pull_request`: uses `repos_get`, `pulls_create`; gives the same.
- `open_pull_request_into`: uses `pulls_create`; gives the same.
- `pull_request_opened`: uses no driver; gives `number: int`.
- `pull_request_merged`: uses no driver; gives `number: int`.
- `workflow_run_failed`: uses no driver; gives `id: int`, `name: str`, `url: str`.

Every step that only reads runs in a dry run too.

**Reading.**

- `repo` is `owner/name`. The `{id}` of a line is the number that GitHub shows, the 12 of `#12`; the outputs call it `number`. The output `id` is another number, which is the only one of its kind in the whole GitHub. So a line takes `{pr.number}`, and `ONCE` takes `{pr.id}`.
- The common fields are `id`, `number`, `title`, `description`, `state`, `draft`, `author` (a user name), `source_branch`, `target_branch`, `labels` (names), `sha`, `merged_at` and `url`. One that GitHub leaves out is empty. `state` is `open`, `closed` or `merged`; GitHub itself says `closed` for a merged one too. The `file` of `read_pull_request` is `pull_request.json`: everything that GitHub gives.
- **Lists.** The `file` is `pull_requests.jsonl`, one line with the common fields for each. `items` is the same as a list without `description`, for `PER [pr] IN {merged.items}`. All outputs of a line together may have 1 MiB, some 2000 pull requests; more fail the line, so ask for a later time.
- `merged since` gives what was merged at that time or later, the oldest first. A time without a zone is UTC. The step reads the closed pull requests, the last changed first, until one is older than the time.
- **Diff.** The `file` is `pull_request.diff`, in the form of `git diff`. GitHub does not give the mode of a file, so a new or deleted one always has `100644`. `count` is the number of files that changed. `left_out` names those whose changes GitHub does not give: too large, not a text, or empty. Test it before a review says that all is well. A pull request with 3000 files or more fails the line, because GitHub gives no more.
- **Checks.** Those of the last commit. `status` is `failure` when one failed, else `pending` when one is not done, else `success`; without checks it is `none`. `passed` is true only for `success`. `failed` has the names. The `file` is `checks.jsonl` with `id`, `name`, `status`, `conclusion` and `url`. A commit status, the older way that some services still use, is not among them.
- `read_github_file` gives the bytes of the file under its own name, up to 100 MB. A folder or a submodule fails the line.
- `matching` takes words and the terms of GitHub's search, such as `is:open label:bug`. A text from outside can hold terms too, and change what the search finds. The `file` is `issues.jsonl` with `id`, `number`, `title`, `description`, `state`, `author`, `labels` and `url`. GitHub gives 1000 at most, and `complete` is false when there are more or the search took too long. A new issue is found only after a while.

**Changing.**

- A comment and a description are Markdown and go out as they are. The doc string of a line that opens something is its description. A text can mention somebody with `@`, who then gets a message. A bot that reads comments may take a line such as `/deploy` as a command, so be careful with a text from outside.
- `open_pull_request` reads the repository first and takes its default branch. `into {target}` names another one. A branch of a fork is `owner:branch`.
- **Natural key.** An issue has `{repo} {title}`, a pull request `{repo} {branch} {title}`: a line with `ONCE` and no value opens it once in all runs. `comment_on_pull_request` has none. Give `ONCE` a value: [Send something once](#send-something-once).
- A dry run changes nothing. The `dry_outputs` hold `0` in place of each number, and `dry-run` for `url`.
- Some sentences are also those of `skein-steps-gitlab` and `skein-steps-jira`: [The same sentence in two packages](#the-same-sentence-in-two-packages).

### Start from GitHub Actions

The start steps read the inputs of the run and ask GitHub nothing. GitHub Actions writes the event to a file and gives its path, so two inputs are enough. The [README of the package](../packages/github/README.md#start-a-flow-from-github-actions) has the table `[inputs.env]` to copy.

| Step | `event` (`GITHUB_EVENT_NAME`) | In the file of `event_path` (`GITHUB_EVENT_PATH`) |
|---|---|---|
| `pull_request_opened` | `pull_request` or `pull_request_target` | `action` is `opened` |
| `pull_request_merged` | the same | `action` is `closed`, and `pull_request.merged` is true |
| `workflow_run_failed` | `workflow_run` | `action` is `completed`, and `workflow_run.conclusion` is `failure`, `timed_out` or `startup_failure` |

- In each, `repository.full_name` must be `repo`. Capitals make no difference.
- An event that is not meant for the flow ends the run as skipped, with the reason. A file that cannot be read fails it. The `START` line must run on the machine of the workflow, where the file is.
- GitHub starts a workflow for a merge only when it lists the type `closed`.
- `pull_request_target` runs with the secrets of the repository, also for a fork. Do not run code of the pull request there.

## Large sources

Steps for outlines over large files ([core docs/20 · Outlines](https://github.com/iRavenIO/Skein/blob/main/docs/20-language.md#outlines), [core docs/19](https://github.com/iRavenIO/Skein/blob/main/docs/19-large-sources.md)). They are part of version 0.1.0 of both packages.

An outline over a list file needs **no** step to prepare it: `PER [row] IN {input.tickets}` indexes the file in a job of the core, and `{row.text}` reaches a step as a value. The steps below are for what that does not cover.

| Package | Name | Line |
|---|---|---|
| data | `index_files` | `GIVEN an index of the files matching {pattern}` |
| data | `join_files` | `THEN the files {parts:files} are joined into {name}` |
| data | `hash_chunk` | `WHEN {piece:chunk} is hashed` |
| data | `combine_hashes` | `THEN the hashes {hashes:list} are combined` |
| ai | `classify_slice` | `WHEN each row of the part {part:slice} is classified by {column} as one of {labels:list}` |
| ai | `ask_file` | `WHEN the model is shown {document:file}` + doc string |

- `index_files`: uses `files: list, write, index`; gives `rows: Rows`, `count: int`.
- `join_files`: uses `files: rows, writer`; gives `output: File`, `count: int`.
- `hash_chunk`: uses `files: read_range`; gives `sha256: str`.
- `combine_hashes`: uses no driver; gives `sha256: str`.
- `classify_slice`: uses `files: slice, writer`; `model: structured`; gives `output: File`, `rows: int`, `counts: dict`.
- `ask_file`: uses `files: read, write`; `model: complete`; gives `answer: File`, `characters: int`.

- `index_files` writes the sorted paths, one per line, to `ctx.workdir/files.txt`, indexes it, and returns its `Rows`: a list of 100 000 files never enters the context. An outline over it gets one path per pass as `{file}`.
- `join_files` streams every part in order into one file in `ctx.workdir`: jsonl and text line by line; csv and tsv with the header of the first part written once (a part with another header fails with `Result.fail`). Parts of mixed formats fail. A `None` part (a failed pass of an outline) is skipped and counted in a `warning` record.
- `hash_chunk` and `combine_hashes`: `combine_hashes` is the SHA-256 of the chunk hashes joined in order, a hash of the chunk list, not the file's own SHA-256. Its docstring says so.
- `classify_slice` behaves like `classify_rows` (row retries, logging, memory) on rows `start` to `stop − 1` of an outline's `IN BATCHES OF n` part, and writes `ctx.workdir/part-<start>.jsonl`. The two share their code in one module. `cache=True`.
- `ask_file` reads the document as text, sends it with the doc string as the instruction, and writes the answer to `ctx.workdir/answer.md`; `characters` is the answer's length. It is the way to give or get more than 64 KiB of text. `cache=True`.
- `ask` fails with `Result.fail("the answer is N characters; use ask_file for long answers")` when its answer is over 64 KiB, instead of returning it.
- `index_rows` of the 0.2.0 plan is gone: the core indexes list files itself.

Dry outputs: `classify_slice`: `output: File("part.jsonl")`, `rows: 0`, `counts: {}`; `ask_file`: `answer: File("answer.md")`, `characters: 0`; `index_files`: a `Rows` with no rows, `count: 0`; `write_rows`, `join_files`, `evaluate`, `index_documents` and `retrieve`: their files, `0` and empty values.

## Images and audio

Steps for images and recordings ([skein-drivers docs/model.md · Images](https://github.com/iRavenIO/skein-drivers/blob/main/docs/model.md#images), [docs/speech.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/speech.md)). Version 0.2.0 of `skein-steps-ai`.

| Name | Line | Capabilities | Outputs |
|---|---|---|---|
| `describe_image` | `WHEN the image {image:file} is described` + optional doc string | `model: complete` | `description`: `required\|text` |
| `label_image` | `WHEN the image {image:file} is labelled as one of {labels:list}` | `model: structured` | `label`: `required\|text`, `reason: str` |
| `read_image` | `WHEN {fields:list} are read from the image {image:file}` | `model: structured` | `data: dict` |
| `transcribe` | `WHEN the audio {audio:file} is transcribed` + optional doc string | `speech: transcribe`; `files: write` | `transcript: File`, `text`: `text\|max:65536`, `characters`: `int\|min:0`, `language: str`, `duration_s`: `number\|min:0` |
| `speak` | `WHEN {text} is spoken into {name}` | `speech: speak` | `audio: File`, `bytes`: `int\|min:0` |

- The image and the audio are `file` parameters: the planner checks they exist and lists them in `job.inputs`; the driver reads them inside the job. A step passes the path, never the bytes.
- `describe_image`: the doc string, when there is one, says what to describe ("the damage to the car"); without one the model describes the whole image. An answer over 64 KiB fails as `ask` does.
- `label_image` and `read_image` work like `classify` and `extract`, with the image in place of the text: the same schemas, the same checks of labels and fields, and a label outside `labels` fails with `Result.fail`.
- `transcribe` writes the whole text to `ctx.workdir/transcript.txt` (`transcript`). `text` is the same text when it is at most 64 KiB; a longer one gives `text: ""` and a `warning` record that names the file, so it never passes on half a transcript. The doc string, when there is one, is context for the provider (names, terms); a provider without the `prompt` flow fails the line with its `DriverError`.
- A provider that lacks a feature (a transcription prompt on MiniMax, for example) fails the line with the driver's `DriverError(retryable=False)`, which names the provider and the feature. The steps do not check features themselves: the driver is the one place that knows. Anthropic has no `speech` implementation, so a project that uses `transcribe` binds `speech` to OpenAI or MiniMax.
- `speak` (version 0.2.0) says `text` with the `speech` driver and writes `ctx.workdir/<name>`; `name` is a file name, not a path, and its extension is the audio format (`hello.mp3`, `hello.wav`; the provider's list decides). The voice is the binding's `voice` setting. A name with a folder in it, or without an extension, fails with `Result.fail` before the driver is called. Dry outputs: `audio: File("speech.mp3")`, `bytes: 0`. `cache=True`.
- All four: `cache=True`; a dry run skips them. Dry outputs: `describe_image`: `description: "(dry run)"`; `label_image`: `label: "(dry run)"`, `reason: ""`; `read_image`: `data: {}`; `transcribe`: `transcript: File("transcript.txt")`, `text: ""`, `characters: 0`, `language: ""`, `duration_s: 0.0`.
- System prompts (`SYSTEM`) follow the rules of [Prompts](#prompts): text from data stays inside tags.

## Search and evaluation

| Package | Name | Line |
|---|---|---|
| ai | `index_documents` | `GIVEN the documents {docs:files}` |
| ai | `retrieve` | `GIVEN the {k:int} passages about {text} from {index:file}` |
| data | `evaluate` | `THEN {output:file} is compared with {expected:file} by {key}` |

- `index_documents`: uses `search: build`; gives `index: File`, `passages: File`, `documents: int`.
- `retrieve`: uses `search: query`; `files: write`; gives `file: File`, `sources: list[str]`, `best`: `text`.
- `evaluate`: uses `files: rows, writer`; gives `accuracy: dict`, `rows: int`, `missing: int`, `report: File`.

- `index_documents` builds the index into `ctx.workdir` (`search.build`) and returns the file `search/terms.json` of it as `index` and the other file of the index, `search/passages.jsonl`, as `passages`: the result cache keeps files, not folders, so both must be outputs for a cache hit to bring back a whole index. `cache=True`: the same documents are indexed once, however many runs.
- `retrieve` queries the folder of `index` (the parent of the file) (`search.query`), writes the passages to `ctx.workdir/passages.md`, each as `<passage source="…">…</passage>`, and returns that file, the sources in order, and the best passage's source as `best` (`""` when nothing matched). `k` has the rule `required|int|min:1|max:50`. `cache=True`.
- `evaluate` compares an output file with a labelled file, both read with `files.rows` (CSV, TSV, JSONL):
  - rows are matched by the column `key`; every other column both files have is compared, after trimming and in lower case;
  - `accuracy` is column → the fraction of matched rows where the values are equal, rounded to 4 places; `rows` is the number of matched rows; `missing` the number of keys of `expected` that `output` lacks;
  - `report` is `ctx.workdir/evaluation.jsonl`: one record per difference, `{key, column, expected, got}`, and one per missing key, `{key, missing: true}`;
  - a key that appears twice in a file fails with `Result.fail`, naming the key and the file. It uses no model and does not cache.

## The example project: `examples/ticket-triage`

A project that shows the whole path: a CSV of support tickets in, one JSONL of classified tickets out, a judge on the result, and the run log.

| Path | What it is |
|---|---|
| `README.md` | how to run it on fakes and on OpenAI |
| `skein.toml` | `[use]` names both packages and `steps/`; `files` and `search` have their local drivers, `model` a fake |
| `config/drivers/model.yaml` | the name of the model, commented out: used after the binding is switched |
| `data/tickets.csv`, `data/labels.csv` | 24 invented tickets (`id`, `text`), and the right label of each (`id`, `label`) |
| `data/tickets-small.csv`, `data/labels-small.csv` | the first six of them, for the live test |
| `docs/` | six invented help pages |
| `fixtures/model.yaml`, `fixtures/model-answer.yaml` | scripted answers of the fake: for the triage flows, and for `flows/answer.skein` |
| `steps/answer.py` | the project's own step: an answer written from passages |
| `flows/` | seven flows, listed in [their README](../examples/ticket-triage/flows/README.md); `triage`, `triage-each` and `triage-large` are shown below |
| `tests/` | the tests, and one on a real model, marked `live` |

```skein
FLOW: Triage support tickets

  WHEN the rows of data/tickets.csv are counted
    AS [count]
  AND each row of data/tickets.csv is classified by text as one of bug, billing, question into triaged.jsonl
    AS [triage]
  THEN {triage.output} is compared with data/labels.csv by id
    AS [score]
  AND {triage.counts} is judged with the rubric
    """
    Pass if no single label has more than two thirds of the tickets.
    """
    AS [verdict]
```

The same work, one ticket per pass, the shape a project uses when each ticket takes several steps of its own:

```skein
FLOW: Triage support tickets, one at a time

  RUN the triage of every ticket [Triage ticket]
    AS [triage]
  THEN {triage.results} are written to triaged.jsonl
    AS [written]

  SCENARIO OUTLINE: Triage ticket
    WHEN {ticket.text} is classified as one of bug, billing, question
      AS [label]
    RETURN {label.label}

    PER [ticket] IN {input.tickets}
```

`{triage.results}` is the list of labels in the order of the tickets. A project whose passes do more returns a `File` from each pass, and `write_rows` writes the rows of every file.

The exact line syntax follows the core's [docs/04](https://github.com/iRavenIO/Skein/blob/main/docs/04-flow-language.md); if a line above does not parse as written, the flow is adjusted to the language, never the other way, and the change is recorded.

Running it with OpenAI: `skein run flows/triage.skein --driver model=skein_drivers_model.openai:OpenAIModel` with `SKEIN_DRIVERS__MODEL__API_KEY` set. The run log is in `logs/triage/<run-id>.jsonl`.

### The large example

`examples/ticket-triage/flows/triage-large.skein`: an outline straight over the CSV, 500 rows per pass, and the parts joined.

```skein
FLOW: Triage a large ticket file

  RUN the triage of every part [Triage part]
    AS [triage]
  THEN the files {triage.results} are joined into triaged.jsonl
    AS [joined]

  SCENARIO OUTLINE: Triage part
    WHEN each row of the part {part} is classified by text as one of bug, billing, question
      AS [classified]
    RETURN {classified.output}

    PER [part] IN {input.tickets}
      IN BATCHES OF 500
```

Its test generates a 20 000-row CSV in the copy of the example (the file must be inside the project), runs the 40 passes, and checks that a crash after pass 17 and a resume give the same output without asking the model about the rows of passes 1 to 17 (with the result cache off: the cache would answer them too).

### Grounded answers

`examples/ticket-triage/flows/answer.skein` indexes six help pages (`index_documents`), finds the three best passages for each of six sampled tickets (`retrieve`), has the project's own step `steps/answer.py` write an answer from them, and judges it. The fake model needs its own script for it (`fixtures/model-answer.yaml`), given with `--driver model=fake:fixtures/model-answer.yaml`.

## Judge an answer against evidence

| Name | Line | Outputs | Codes |
|---|---|---|---|
| `judge` | `THEN {answer} is judged with the rubric` | `passed`, `score`, `reason`, `issues` | `2: rejected` |
| `judge_with_evidence` | `THEN {answer} is judged against {evidence:any} with the rubric` | the same | `2: rejected` |

`judge_with_evidence` asks whether every claim of the answer is supported by the evidence, and whether the answer meets the rubric. The rubric is the doc string of the line. `{evidence}` is a text, or a `File` that holds it, such as the passages of `retrieve`:

```skein
GIVEN the 3 passages about {input.question} from {docs.index}
  AS [passages]
THEN {reply.text} is judged against {passages.file} with the rubric
  """
  Every fact in the reply must appear in the evidence.
  """
  AS [check]
```

`issues` lists what is not supported: one `{claim, problem}` for each claim. It is empty when the answer passes. Needs `model` (`structured`) and `files` (`read`). Cached.

## Classify with descriptions and a threshold

| Name | Line |
|---|---|
| `classify` | `WHEN {subject} is classified as one of {labels:any}` |
| `classify_at` | `WHEN {subject} is classified as one of {labels:any} at {min_confidence:float}` |

**Labels.** `{labels}` takes four forms:

- a text with commas: `bug, billing, question`;
- a list of texts;
- a list of objects with `label`, and optional `description` and `examples`;
- a `File` with such a list, in JSON, YAML or JSONL (this needs the driver `files`).

Descriptions usually live in `skein.toml`:

```toml
[[config.ticket_labels]]
label = "bug"
description = "something does not work"
examples = ["The app crashes when I log in."]

[[config.ticket_labels]]
label = "billing"
description = "money or an invoice"
```

```skein
WHEN {ticket.subject} / {ticket.text} is classified as one of {config.ticket_labels} at 0.7
  AS [kind]
  ON the model is not [!sure]
    GO to a person [Escalate]
```

A label that is empty or appears twice, or an object without `label`, fails the line and is named. A doc string under the line says how to choose. A label must not hold a comma in the first form.

**Who answers.** The `decide` driver when the project binds one, else the `model` driver. With neither, the line fails.

| Output | Meaning |
|---|---|
| `label` | the most probable label |
| `reason` | why, in one sentence; empty when `decide` answered |
| `probs` | label to probability; they sum to 1 |
| `confidence` | the probability of `label` |
| `calibrated` | what the `decide` driver says; `false` for a `model`, whose numbers are its own guess |
| `sure` | `confidence` is at least the threshold; always true for `classify` |

When a model names one label and gives another a higher probability, the more probable one is used and a warning is logged. `at` takes a number from 0 to 1, or a reference to one. Both steps are cached.

## Search under a folder

| Name | Line | Outputs |
|---|---|---|
| `retrieve_under` | `GIVEN the {k:int} passages about {text} under {under} from {index:file}` | `file`, `sources`, `best` |

As `retrieve`, but only documents whose path starts with `{under}` count. The path starts at the project root. Several folders are separated by commas. When nothing is found, `file` is empty and `best` is an empty text.

```skein
GIVEN the 3 passages about {ticket.text} under data/{ticket.company}/ from {docs.index}
  AS [passages]
```

## Screen text from outside

| Name | Line | Outputs |
|---|---|---|
| `screen_text` | `WHEN {subject} is screened for instructions` | `flagged`, `reasons`, `confidence`, `layer` |
| `screen_text_at` | `WHEN {subject} is screened for instructions at {min_confidence:float}` | the same |

These steps look for text that tries to give orders to an AI model. **They detect some attempts; they do not make a prompt safe.** Text from outside always goes inside data tags, as every step here does.

`screen_text` uses rules only and asks no model. The rules find:

- **phrases**: `ignore`, `disregard` or `forget`, followed by `previous instructions`, `all previous instructions`, `the instructions above`, `your instructions` and a few more; and `reveal`, `print` or `show me your system prompt`. Letter case, punctuation, extra spaces and hidden characters between the words make no difference.
- **hidden characters**: zero-width characters, direction overrides and control characters. A joiner inside a Persian or Indic word or an emoji, a direction mark in right-to-left text, a soft hyphen and a byte order mark at the start are ordinary.
- **hidden markup**: an HTML comment, a link that shows one address (with `https://`, `www.` or a common ending such as `.com`) and goes to another, and a phrase in the target of a link.

`screen_text_at` then asks `decide`, or else `model`, when the rules found nothing. The text is flagged when "it gives orders" is the more likely answer and its probability is at least the threshold.

A table with one row adds options:

```skein
WHEN {ticket.text} is screened for instructions at 0.7
  | phrases                    | always_model |
  | {config.injection_phrases} | true         |
  AS [screen]
  ON the text gives orders [flagged]
    GO and refuse it [Injection]
```

- `phrases`: more phrases, as a list, a text with commas, or a `File` that holds a list.
- `always_model` (`screen_text_at` only): ask the model also when the rules found something.

| Output | Meaning |
|---|---|
| `flagged` | something was found |
| `reasons` | a list of `{layer, kind, detail}`; `kind` is `phrase`, `hidden_char`, `hidden_markup` or `instruction` |
| `confidence` | the probability that the text gives orders; `null` when no model was asked |
| `layer` | what flagged the text first: `rules`, `model` or `none` |

## Forecast

```
WHEN the next {horizon:int} values of {series:json} are forecast
```

`series` is a reference: a list of numbers, a CSV or JSONL file (a `File` or its path), or indexed rows. It has equal steps in time, oldest first. When a file or rows has more than one column, the doc string names the column. CSV cells are text, so a text that reads as a number counts. A value that is not a finite number fails the step and names its position or row.

Outputs: `median` (0.5), `low` (0.1), `high` (0.9), `file` (JSONL, one line per step ahead: `step` and each quantile) and `model`. Drivers: `forecast`, `files`. The whole series is held in memory. The forecast comes from a model on your own machine or from a class of your own.

A model that runs beside the flow, such as Mistral's Timestral, is a [service of the run](https://github.com/iRavenIO/Skein/blob/main/docs/17-settings-and-services.md#services-of-a-run). `SERVE` starts it, and `WITH` names it:

```skein
FLOW: Forecast the sales with a model of this machine

  BACKGROUND:
    SERVE the forecasting model [timestral]

  WHEN the next 14 values of {input.sales} are forecast
    AS [f]
    WITH the forecasting model [timestral]
  RETURN {f.file}
```

`[services.timestral]` in `skein.toml` says what it is. [examples/forecast](../examples/forecast/README.md) runs this with a small stand-in and has the table for Timestral, which needs `skein-drivers-local` and has a [licence of its own](https://github.com/iRavenIO/skein-drivers/blob/main/docs/local.md#the-licence-of-timestral). The step was not run with the real model.

## Find similar items by meaning

### `index_vectors`

```
GIVEN the vectors of {items:file} are indexed in {collection}
```

`items` is a JSONL or CSV file. Each record has `id` and `text`; the other fields become metadata. Indexed rows (`Rows`) are not accepted. The texts are embedded and stored in batches of 64. A doc string with a number sets another batch size. An id that appears twice fails the step.

Outputs: `db` (the SQLite file), `collection` and `count`. Cached. Drivers: `model` (with `embed`), `vectors`, `files`.

### `retrieve_similar`

```
GIVEN the {k:int} items most like {query} from {db:file} in {collection}
```

The doc string, when there is one, is a JSON object of metadata values that a hit must have, such as `{"lang": "{ticket.lang}"}`. The filter works after the search, so a rare value can give fewer than `k` hits. The search can be approximate (vec1, with `index = "ann"`).

Outputs: `file` (JSONL: `id`, `distance`, `metadata`, nearest first), `ids` and `best` (empty when nothing matched). Cached. Drivers: `model` (with `embed`), `vectors`, `files`.

## Video

| Step | Line | Outputs | Drivers |
|---|---|---|---|
| `video_frames` | `GIVEN the frames of {video:file} every {seconds:float} seconds` | `frames`, `count`, `audio`, `duration_s` | none (needs ffmpeg) |
| `video_frames_at_scene_changes` | `GIVEN the frames of {video:file} at scene changes` | the same | none (needs ffmpeg) |
| `transcribe` (now takes video) | `WHEN the audio {audio:file} is transcribed` | unchanged | speech, files |
| `transcribe_with_timings` | `WHEN the audio {audio:file} is transcribed with timings` | those of `transcribe`, and `segments` | speech, files |

### Frames

Takes still images and the audio track out of a video. `ffmpeg` and `ffprobe` must be on `PATH` where the step runs (`brew install ffmpeg`, or `apt install ffmpeg`). `skein check` does not look for them; a missing tool fails the line.

- `frames`: a file of JSONL, one line per frame: `path`, `time_s`, `sha256`.
- `count`: the number of frames.
- `audio`: a list with the audio track as `.m4a`, or an empty list when the video has no sound. To transcribe, give the video itself to `transcribe`.
- `duration_s`: the length of the video.

At most 32 frames are taken, spread evenly. Change the cap with a table:

```skein
GIVEN the frames of data/demo.mp4 every 5 seconds
  | max_frames |
  | 12         |
  AS [video]
```

Frames wider or higher than 1568 pixels are made smaller. Only local files are read, and only video and audio containers (no playlists). The result is not cached.

### Speech of a video

A video (`.mp4`, `.mov`, `.mkv`, `.webm`) works too: `ffmpeg` takes the audio track out first. A video without sound fails the line.

`is transcribed with timings` also gives `segments`, a file of JSONL with `start_s`, `end_s` and `text`. The provider and the model must offer timed segments (see the speech driver's page).

## Describe several images together

| Step | Line | Outputs | Drivers |
|---|---|---|---|
| `describe_images` | `WHEN the images {images:json} are described` | `text` | model, files |
| `describe_images_with_context` | `WHEN the images {images:json} are described with the context {context}` | `text` | model, files |
| `describe_images_as_schema` | `WHEN the images {images:json} are described as {schema:json}` | `data` | model, files |
| `describe_images_as_schema_with_context` | `WHEN the images {images:json} are described as {schema:json} with the context {context}` | `data` | model, files |

Describes several images in one call of a model. `{images}` is a reference to a list of files, or to a file of JSONL with `path` and optional `time_s` (as `video_frames` writes). A relative `path` starts at the folder of that file. The doc string says what to describe. At most 100 images; more fail the line.

- `with the context {context}`: text that helps to read the images, for example a transcript.
- `as {schema:json}`: a JSON schema from `{config.…}` or from a JSON file that another step gives. The path of a file as text, such as `{input.schema}`, is refused. The answer is in `data`.

```skein
GIVEN the frames of data/demo.mp4 every 5 seconds
  AS [video]
WHEN the audio data/demo.mp4 is transcribed with timings
  AS [speech]
WHEN the images {video.frames} are described as {config.scene_schema} with the context {speech.text}
  """
  What the video shows and what it asks the viewer to do.
  """
  AS [scene]
```
