# Questions about the step packages

Answers about the steps in this repository. The outputs are from real runs with fakes; `...` marks lines that were left out. Questions about Skein itself: [Questions](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md) of the core.

**Steps and install**

- [Which steps are there?](#which-steps-are-there)
- [How do I install the steps and use them in my project?](#how-do-i-install-the-steps-and-use-them-in-my-project)
- [Two packages have the same sentence. Which step runs?](#two-packages-have-the-same-sentence-which-step-runs)

**Writing a line that matches**

- [Which words do I write to use a step?](#which-words-do-i-write-to-use-a-step)

**Steps of a model**

- [How do I sort a text into my own labels?](#how-do-i-sort-a-text-into-my-own-labels)
- [What happens when the model is not sure?](#what-happens-when-the-model-is-not-sure)
- [What happens when the model answers something that is not in my list?](#what-happens-when-the-model-answers-something-that-is-not-in-my-list)
- [How do I get names, dates or amounts out of a text?](#how-do-i-get-names-dates-or-amounts-out-of-a-text)
- [How do I check what a model wrote before it goes out?](#how-do-i-check-what-a-model-wrote-before-it-goes-out)
- [How do I answer a question from my own documents?](#how-do-i-answer-a-question-from-my-own-documents)
- [How do I label every row of a file, and see how good the labels are?](#how-do-i-label-every-row-of-a-file-and-see-how-good-the-labels-are)
- [Does a second run pay for the same model call again?](#does-a-second-run-pay-for-the-same-model-call-again)
- [My flow stops at once and asks for `drivers.model.api_key`. Where does the key go?](#my-flow-stops-at-once-and-asks-for-driversmodelapi_key-where-does-the-key-go)

**Reading and writing data**

- [How do I turn a CSV file into JSON lines or another format?](#how-do-i-turn-a-csv-file-into-json-lines-or-another-format)
- [Why does a step say that my name "is not a file name"?](#why-does-a-step-say-that-my-name-is-not-a-file-name)

**Steps that must not run twice**

- [Will a second run send the same email again?](#will-a-second-run-send-the-same-email-again)
- [The connection broke while a step was sending. Was it sent?](#the-connection-broke-while-a-step-was-sending-was-it-sent)

**Trying a flow without the service**

- [Can I try a flow without sending anything?](#can-i-try-a-flow-without-sending-anything)

**Faults that people meet**

- [Why does my email not go out?](#why-does-my-email-not-go-out)
- [Why does a video step say that `ffprobe is not on PATH`?](#why-does-a-video-step-say-that-ffprobe-is-not-on-path)

**Writing my own step**

- [No step does what I need. Where does my own step go?](#no-step-does-what-i-need-where-does-my-own-step-go)

## Which steps are there?

`skein catalog` lists every step that your project can use: the line to write, the parameters and the outputs.

```text
$ skein catalog --format md
...
### classify

    WHEN {ticket.text} is classified as one of bug, billing, question
    WHEN {ticket.text} is classified as one of {config.ticket_labels}

Classify a text as one of a list of labels, with a probability for each label.
...
```

All steps of all packages, without installing them: [STEPS.md](../STEPS.md), and one page for each step in the [wiki](../wiki/Home.md).

## How do I install the steps and use them in my project?

Install the package, then name it in `[use]` of `skein.toml` and bind the drivers that its steps use.

```console
uv add skein-steps-data    # or: pip install skein-steps-data
```

```toml
[use]
steps = ["skein-steps-data"]

[drivers.files]
use = "skein_drivers_files:LocalFiles"
```

A package that is named but not installed stops `skein check`:

```text
$ skein check
failed   skein.toml:1:1  R003
         step distribution 'skein-steps-nothing' has no skein.steps entry points
         Install the distribution or correct [use] steps.
         It cannot go on from here.
...
```

The packages and the drivers that each one needs: [README](../README.md#the-packages).

## Two packages have the same sentence. Which step runs?

None until you say which: add a `WITH` line under it that names the driver in brackets.

Jira, GitHub and GitLab share sentences such as this one:

```toml
[use]
steps = ["skein-steps-jira", "skein-steps-github"]

[drivers.jira]
use = "skein_drivers_jira:ScriptedJira"

[drivers.github]
use = "skein_drivers_github:ScriptedGitHub"
```

```text
$ skein check
failed   flows/open.skein:3:3  P052
         THEN 'the issue Printer broken is opened in acme/support' matches steps
         of several packages: skein_steps_jira.open_issue:open_issue
         (skein-steps-jira), skein_steps_jira.read_issue:read_issue
         (skein-steps-jira),
         skein_steps_github.open_github_issue:open_github_issue
         (skein-steps-github)
...
```

```skein
FLOW: Open an issue

  THEN the issue Printer broken is opened in acme/support
    AS [issue]
    WITH the issues of GitHub [github]
  RETURN {issue.url}
```

```text
$ skein run flows/open.skein
flows/open.skein  1 line

ok       line 3  the issue Printer broken is opened in acme/support        1.0 s

passed   1 line in 1.1 s
         returned value: "https://github.com/octocat/Hello-World/issues/1347"
         metrics: driver_calls 1
         see it with: skein show 20261227-033723-29b0
```

`ScriptedGitHub` answers from recorded answers; no issue is opened. More: [skein-steps-github](../packages/github/README.md).

## Which words do I write to use a step?

Write the sentence of the step, as its example in `skein catalog` shows it, with your values in the places in braces.

A sentence that no step has stops the check, which names the closest sentences:

```skein
FLOW: A line that no step has

  WHEN {input.text} is translated into French
    AS [french]
  RETURN {french.text}
```

```text
$ skein check bad/nomatch.skein
failed   bad/nomatch.skein:3:3  P002
         no WHEN step matches '{input.text} is translated into French'
         Closest patterns:
           {text} is spoken into {name}
           {subject} is screened for instructions
           {piece} is hashed
         Each step line is the sentence of one step.
...
```

More: [Why does my step not match the line?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#why-does-my-step-not-match-the-line) and [every step with its line](../STEPS.md).

## How do I sort a text into my own labels?

Write `is classified as one of` with your labels.

The examples of this part use this project. `fake:` puts scripted answers in the place of the model, so no key is needed:

```toml
[use]
steps = ["skein-steps-data", "skein-steps-ai", "skein-steps-email"]

[drivers.files]
use = "skein_drivers_files:LocalFiles"

[drivers.search]
use = "skein_drivers_search.local:LocalSearch"

[drivers.model]
use = "fake:fakes/model.yaml"
contract = "skein_drivers_model:Model"

[drivers.email]
use = "fake:fakes/email.yaml"
contract = "skein_drivers_email:Email"
```

`fakes/model.yaml`:

```yaml
answers:
  structured:
    text: ""
    data:
      label: billing
      reason: It is about a payment.
      probabilities:
        - {label: billing, probability: 0.9}
        - {label: question, probability: 0.1}
    model: fake
    input_tokens: 40
    output_tokens: 12
    stop_reason: stop
```

```skein
FLOW: Label a ticket

  WHEN {input.text} is classified as one of bug, billing, question
    AS [kind]
  RETURN {kind.label}
```

```text
$ skein run flows/label.skein --input text="I was charged twice"
flows/label.skein  1 line

ok       line 3  {input.text} is classified as one of bug,                 0.4 s
                 billing, question

passed   1 line in 0.5 s
         returned value: "billing"
         metrics: driver_calls 1
         see it with: skein show 20261227-032932-3638
```

More: [classify](../wiki/step-classify.md).

## What happens when the model is not sure?

End the line with a threshold such as `at 0.7`, and send a label below it another way with `ON the model is not [!sure]`.

```skein
FLOW: Label a ticket, with a threshold

  WHEN {input.text} is classified as one of bug, billing at 0.7
    AS [kind]
    ON the model is not [!sure]
      GO and stop there [Ask a person]
  RETURN {kind.label}

  SCENARIO: Ask a person
    RETURN {kind.reason}
```

`fakes/unsure.yaml` gives `bug` with 0.55:

```yaml
answers:
  structured:
    text: ""
    data:
      label: bug
      reason: Not clear.
      probabilities:
        - {label: bug, probability: 0.55}
        - {label: billing, probability: 0.45}
    model: fake
    input_tokens: 40
    output_tokens: 12
    stop_reason: stop
```

```text
$ skein run flows/sure.skein --input text="Something is odd" --driver model=fake:fakes/unsure.yaml --no-cache
flows/sure.skein  1 scenario, 1 line

ok       line 3  {input.text} is classified as one of bug, billing         1.5 s
                 at 0.7

passed   1 line in 1.6 s
         returned value: "Not clear."
         metrics: driver_calls 1
         see it with: skein show 20261227-033211-ad89
```

The flow returned the reason, from the scenario for a person, and not the label. More: [classify_at](../wiki/step-classify_at.md).

## What happens when the model answers something that is not in my list?

The line fails, and no later line gets the answer.

`fakes/wrong.yaml` answers `spam`:

```yaml
answers:
  structured:
    text: ""
    data:
      label: spam
      reason: x
      probabilities:
        - {label: spam, probability: 1.0}
    model: fake
    input_tokens: 40
    output_tokens: 12
    stop_reason: stop
```

```text
$ skein run flows/label.skein --input text="Hello there" --driver model=fake:fakes/wrong.yaml
flows/label.skein  1 line

failed   line 3  {input.text} is classified as one of bug,                 0.5 s
                 billing, question
...
         flows/label.skein:3:3
         invalid_request: the fake answer for structured does not match its
         schema: answer.label: 'spam' is not one of ['bug',
         'billing', 'question']
         The other side does not take the call in this form.
         correct it, then run from this line:
         skein rerun 20261227-032941-9484 --from 3
```

Here the driver refuses the answer. A step also checks the label itself, for a driver that does not. To go on after a failed line, see [What happens when a line fails, and can the run go on?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#what-happens-when-a-line-fails-and-can-the-run-go-on)

## How do I get names, dates or amounts out of a text?

Name the fields before `are extracted from`; the step gives one text for each.

```skein
FLOW: Read a mail

  WHEN name, date are extracted from {input.text}
    AS [found]
  RETURN {found.data}
```

`fakes/extract.yaml`:

```yaml
answers:
  structured:
    text: ""
    data:
      name: Kim
      date: 3 May
    model: fake
    input_tokens: 40
    output_tokens: 12
    stop_reason: stop
```

```text
$ skein run flows/extract.skein --input text="Mail from Kim on 3 May." --driver model=fake:fakes/extract.yaml
flows/extract.skein  1 line

ok       line 3  name, date are extracted from {input.text}                0.3 s

passed   1 line in 0.4 s
         returned value: {"name": "Kim", "date": "3 May"}
         metrics: driver_calls 1
         see it with: skein show 20261227-032943-0ff4
```

A field that the model does not give is an empty text, so check the ones that you need. More: [extract](../wiki/step-extract.md).

## How do I check what a model wrote before it goes out?

Judge it with a rubric: the step says whether it passed and lists each claim that the rubric does not support.

```skein
FLOW: Check a reply

  THEN {input.reply} is judged with the rubric
    """
    Every fact agrees with: a refund takes 14 days.
    """
    AS [verdict]
  RETURN {verdict.issues}
```

`fakes/judge.yaml`:

```yaml
answers:
  structured:
    text: ""
    data:
      passed: false
      score: 0.2
      reason: The rubric says 14 days.
      issues:
        - {claim: A refund takes a day., problem: The rubric says 14 days.}
    model: fake
    input_tokens: 40
    output_tokens: 12
    stop_reason: stop
```

```text
$ skein run flows/judge.skein --input reply="A refund takes a day." --driver model=fake:fakes/judge.yaml
flows/judge.skein  1 line

ok       line 3  {input.reply} is judged with the rubric                   0.3 s

passed   1 line in 0.3 s
         returned value: [{"claim": "A refund takes a day.", "problem": "The
         rubric …
         metrics: driver_calls 1
         see it with: skein show 20261227-032945-31ed
```

A rejection does not fail the run by itself: route on it before the line that sends. A judge is a model too and can be wrong. More: [judge](../wiki/step-judge.md), [judge_with_evidence](../wiki/step-judge_with_evidence.md).

## How do I answer a question from my own documents?

Index the documents, take the passages that fit the question, and show only those to the model.

The folder `docs/` of this project has `refunds.md` and `passwords.md`.

```skein
FLOW: Answer from the help pages

  GIVEN the files matching docs/*.md
    AS [found]
  GIVEN the documents {found.paths}
    AS [index]
  GIVEN the 1 passages about {input.question} from {index.index}
    AS [passages]
  WHEN the model is shown {passages.file}
    """
    Answer this question from the passages only: {input.question}
    """
    AS [reply]
  RETURN {passages.best}
```

`fakes/ask.yaml`:

```yaml
answers:
  complete:
    text: A refund is paid within 14 days.
    data: null
    model: fake
    input_tokens: 40
    output_tokens: 12
    stop_reason: stop
```

```text
$ skein run flows/answer.skein --input question="When is my refund paid?" --driver model=fake:fakes/ask.yaml
flows/answer.skein  4 lines

ok       line 3  the files matching docs/*.md                              0.3 s
         [files] files
ok       line 5  the documents {found.paths}                               0.4 s
         [search] search
ok       line 7  the 1 passages about {input.question}                     0.5 s
                 from {index.index}
         [search] search
         [files] files
ok       line 9  the model is shown {passages.file}                        0.4 s
         [files] files

passed   4 lines in 1.6 s
         returned value: "/home/ada/project/docs/refunds.md"
         metrics: driver_calls 7, search_passages_indexed 2, search_queries 1
         see it with: skein show 20261227-032947-3546
```

The search compares words, not meaning, and needs no model. More: [retrieve](../wiki/step-retrieve.md), [ask_file](../wiki/step-ask_file.md).

## How do I label every row of a file, and see how good the labels are?

Give the file to one line that classifies each row, then compare the result with labels that you know.

`data/tickets.csv` has the columns `id` and `text` and three rows; `data/labels.csv` has the right `label` for each `id`.

```skein
FLOW: Label every ticket and count the right ones

  WHEN each row of data/tickets.csv is classified by text as one of bug, billing, question into labelled.csv
    AS [labelled]
  THEN {labelled.output} is compared with data/labels.csv by id
    AS [score]
  RETURN {score.accuracy}
```

```text
$ skein run flows/rows.skein --driver model=fake:fakes/model.yaml
flows/rows.skein  2 lines

ok       line 3  each row of data/tickets.csv is classified by text as     0.6 s
                 one of bug, billing, question into labelled.csv
         [files] files
         row classified
         [files] files
         rows classified
ok       line 5  {labelled.output} is compared with data/labels.csv        0.3 s
                 by id
         [files] files
         compared

passed   2 lines in 0.9 s
         returned value: {"label": 0.6667}
         metrics: driver_calls 8, files_rows_read 9, files_rows_written 4
         see it with: skein show 20261227-033029-9dd1
```

The fake answers `billing` for every row, so two of three are right. Each row is one call of the model. More: [classify_rows](../wiki/step-classify_rows.md), [evaluate](../wiki/step-evaluate.md).

## Does a second run pay for the same model call again?

No: a model step keeps its result, and the same input gives it again without a call.

```text
$ skein run flows/label.skein --input text="I was charged twice"
flows/label.skein  1 line

cached   line 3  {input.text} is classified as one of bug,                 0.6 s
                 billing, question

passed   1 line in 0.6 s
         returned value: "billing"
         see it with: skein show 20261227-032935-ded8
```

There is no `driver_calls` under it. `--no-cache` asks again. More: [How do I not pay twice for the same call?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#how-do-i-not-pay-twice-for-the-same-call) and [How do I see what a run cost?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#how-do-i-see-what-a-run-cost)

## My flow stops at once and asks for `drivers.model.api_key`. Where does the key go?

Set it in the environment as `SKEIN_DRIVERS__MODEL__API_KEY`; the name of the model goes in `config/drivers/model.yaml`.

```toml
[use]
steps = ["skein-steps-ai"]

[drivers.model]
use = "skein_drivers_model.openai:OpenAIModel"
```

```yaml
model: a-model-you-may-use
```

```text
$ skein run flows/label.skein --input text="I was charged twice"
failed   skein.toml:1:1  C003
         drivers.model.api_key is required and has no value
         Set SKEIN_DRIVERS__MODEL__API_KEY in the environment.
         What it belongs to cannot start without it.
```

More: [Where do I put an API key?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#where-do-i-put-an-api-key) and [the settings of the drivers](../packages/ai/README.md#settings).

## How do I turn a CSV file into JSON lines or another format?

Read the rows and write them under a name with the other extension: `csv`, `tsv`, `json`, `jsonl` or `yaml`.

```skein
FLOW: Copy the tickets to JSON lines

  GIVEN the rows read from data/tickets.csv
    AS [tickets]
  THEN {tickets.rows} are written to {input.name}
    AS [written]
  RETURN {written.count}
```

```text
$ skein run flows/copy.skein --input name=tickets.jsonl
flows/copy.skein  2 lines

ok       line 3  the rows read from data/tickets.csv                       0.3 s
         [files] files
         rows read
ok       line 5  {tickets.rows} are written to {input.name}                0.6 s
         [files] files

passed   2 lines in 0.9 s
         returned value: 3
         metrics: driver_calls 2, files_rows_read 3, files_rows_written 3
         see it with: skein show 20261227-032950-c185
```

The file is in the folder of the run: [How do I get the result files out of a run?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#how-do-i-get-the-result-files-out-of-a-run) More: [skein-steps-data](../packages/data/README.md).

## Why does a step say that my name "is not a file name"?

A step writes only into the folder of its run, so give a name without folders.

```text
$ skein run flows/copy.skein --input name=../tickets.jsonl
...
failed   line 5  {tickets.rows} are written to {input.name}                0.3 s

failed   2 lines in 0.8 s
         metrics: driver_calls 1, files_rows_read 3
         see it with: skein show 20261227-032953-2f3b

         flows/copy.skein:5:3
         '../tickets.jsonl' is not a file name; give a name, not a path
         The step says that it could not do it.
         correct it, then run from this line:
         skein rerun 20261227-032953-2f3b --from 5
```

More: [write_rows](../wiki/step-write_rows.md).

## Will a second run send the same email again?

Not when the line has `ONCE`: it says what makes two sends the same one.

```skein
FLOW: Send one mail

  THEN the email {input.text} is sent to {input.to} with subject Your ticket
    AS [mail]
    ONCE for this address
  RETURN {mail.id}
```

`fakes/email.yaml`:

```yaml
answers:
  send:
    id: "<1@example.com>"
```

```text
$ skein run flows/mail.skein --input text="It works again." --input to=ann@example.com
...
ok       line 3  the email {input.text} is sent to {input.to} with         0.5 s
                 subject Your ticket
...
$ skein run flows/mail.skein --input text="It works again." --input to=ann@example.com
flows/mail.skein  1 line

once     line 3  the email {input.text} is sent to {input.to} with         0.3 s
                 subject Your ticket

passed   1 line in 0.4 s
         returned value: "<1@example.com>"
         see it with: skein show 20261227-032957-29fb
```

Without `ONCE` every run sends. Which steps need it: the column "Safe to repeat" on the page of each package. More: [How do I not send the same letter twice?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#how-do-i-not-send-the-same-letter-twice)

## The connection broke while a step was sending. Was it sent?

Skein cannot know, so a line with `ONCE` does not send again until you have looked and removed its record.

`fakes/lost.yaml` breaks the connection:

```yaml
answers:
  send:
    $raise: the connection broke
```

```text
$ skein run flows/mail.skein --input text="Hi" --input to=ben@example.com --driver email=fake:fakes/lost.yaml
...
         flows/mail.skein:3:3
         interrupted: the connection broke (unavailable); q / Send one mail /
         mail / ben@example.com Your ticket was started, and it is not known
         whether it happened; when it did not, or when it may happen again:
         skein once forget 151e74922d4d
...
```

When the mail did not arrive, remove the record; without `--yes` the command only shows it:

```text
$ skein once forget 151e74922d4d --yes
state    hash      key                                 run          written
removed  151e7492  q / Send one mail / mail /          033000-2e74  27 Dec 03:30
                   ben@example.com Your ticket

ok       1 record removed
$ skein run flows/mail.skein --input text="Hi" --input to=ben@example.com
flows/mail.skein  1 line

ok       line 3  the email {input.text} is sent to {input.to} with         1.4 s
                 subject Your ticket

passed   1 line in 1.4 s
         returned value: "<1@example.com>"
         metrics: driver_calls 1
         see it with: skein show 20261227-033156-1ed3
```

More: [skein-steps-email](../packages/email/README.md).

## Can I try a flow without sending anything?

Yes: a dry run skips every line that would change something or ask a model.

```text
$ skein run flows/mail.skein --input text="Hi" --input to=cat@example.com --dry-run
flows/mail.skein  1 line

skipped  line 3  the email {input.text} is sent to {input.to} with         0.0 s
                 subject Your ticket
         not executed (email.send, once)

passed   1 line in 0.1 s, dry run
         returned value: "dry-run"
         see it with: skein show 20261227-033006-4020
```

To run the lines with scripted answers instead, bind a fake, as the examples above do: [How do I run a flow without reaching the real service?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#how-do-i-run-a-flow-without-reaching-the-real-service) The drivers of Jira, GitHub, GitLab and Slack each have a `Scripted...` class with recorded answers. Whole projects on fakes: [examples](../examples/README.md).

## Why does my email not go out?

Look at the last lines of the run: a step refuses an address that holds more than one address, and a message without text.

```text
$ skein run flows/mail.skein --input text="Hi" --input to="ann@example.com, eve@example.com"
...
         flows/mail.skein:3:3
         invalid_request: to holds 'ann@example.com, eve@example.com', which is
         not one address such as ann@example.com or Ann Lee <ann@example.com>;
         several addresses are a list, and an address has plain letters only
...
```

```skein
FLOW: Text of a mail

  THEN the email is sent to ann@example.com with subject Your ticket
```

```text
$ skein run bad/notext.skein
...
         bad/notext.skein:3:3
         the message has no text: write it in the line or as its doc string
         The step says that it could not do it.
...
```

More: [send_email](../wiki/step-send_email.md).

## Why does a video step say that `ffprobe is not on PATH`?

The steps that read a video need the program `ffmpeg` on the computer; install it.

```skein
FLOW: Frames of a video

  GIVEN the frames of data/clip.mp4 every 5 seconds
    AS [video]
  RETURN {video.count}
```

```text
$ skein run flows/frames.skein
...
         flows/frames.skein:3:3
         ffprobe is not on PATH; install it with `brew install ffmpeg` (macOS)
         or `apt install ffmpeg` (Debian, Ubuntu)
         The step says that it could not do it.
...
```

More: [video_frames](../wiki/step-video_frames.md).

## No step does what I need. Where does my own step go?

Into a file in the `steps/` folder of your project, named in `[use]`.

```toml
[use]
steps = ["steps/"]
```

`steps/escalate.py`:

```python
from typing import Any

from skein import Result, when


@when(
    "it is decided who takes a ticket about {label}",
    params={"label": "bug, billing or question."},
    examples=["WHEN it is decided who takes a ticket about billing"],
    outputs={"team": str},
)
def who_takes(ctx: Any, label: str) -> Result:
    """Name the team for a ticket."""
    teams = {"bug": "engineering", "billing": "finance"}
    return Result(0, outputs={"team": teams.get(label, "support")})
```

```skein
FLOW: Who takes it

  WHEN it is decided who takes a ticket about billing
    AS [who]
  RETURN {who.team}
```

```text
$ skein run flows/who.skein
flows/who.skein  1 line

ok       line 3  it is decided who takes a ticket about billing            0.3 s

passed   1 line in 0.5 s
         returned value: "finance"
         see it with: skein show 20261227-033039-aecb
```

A step that many projects would write the same way can go into a package: [CONTRIBUTING](../CONTRIBUTING.md). More: [How do I write a step?](https://github.com/iRavenIO/Skein/blob/main/wiki/Questions.md#how-do-i-write-a-step)
