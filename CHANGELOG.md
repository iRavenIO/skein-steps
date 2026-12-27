# Changelog

Each package has its own version. The first public tag of this repository is `0.5.0`. The tags of older versions are not in this repository. The packages since 0.4.0 are built for interface 1 of the core, those before for interface 0.

## 0.5.1

27 December 2026. The first version on PyPI. No step changed. Every package has a new patch version for its page.

- The page of each package lists the settings of its driver with their defaults, what each step does, the limits, and the faults that people meet.
- `docs/questions.md` answers the questions that people ask.
- `scripts/new.py` refuses a bad name before it writes a file.
- GitHub runs the tests on a push and on a pull request. A tag publishes the packages.

### skein-steps-data 0.4.3

- Its page is complete.

### skein-steps-ai 0.4.3

- Its page is complete.

### skein-steps-email 0.1.2

- Its page is complete.

### skein-steps-github 0.1.2

- Its page is complete.

### skein-steps-gitlab 0.1.2

- Its page is complete.

### skein-steps-http 0.1.2

- Its page is complete.

### skein-steps-jira 0.1.2

- Its page is complete.

### skein-steps-mcp 0.1.2

- Its page is complete.

### skein-steps-slack 0.1.2

- Its page is complete.

## 0.5.0

24 December 2026. What is done instead when a line fails, and the new design of the pages. No step changed. Every package has a new patch version for its dependency.

- The core is called `skein-core` now: the name `skein` on PyPI belongs to another project. The command and the import stay `skein`. A project that has `skein` in its dependencies replaces it with `skein-core`.
- Each package has its licence, its keywords and its addresses in its metadata.

- `docs/steps.md` has the part "What is done instead": how a step serves under `OTHERWISE`, with a sample that a test runs. Any step for `GIVEN`, `WHEN` or `THEN` can stand there as it is.
- `examples/support-desk`: when Slack does not take the summary, the line is skipped and the run passes. Before, the run failed after all tickets were done.
- `examples/review-merged`: when the model refuses a change, the comment says so and asks a person to look. Before, such a change failed every round.
- The two examples and the sample need Core 0.10.0. The packages still work with every core from 0.9.0.
- `uv.lock` has Core 0.10.0, and all tests ran on it. `STEPS.md` has its new step, `OTHERWISE the line is done again`.
- The pages of `wiki/` are written again with Core 0.10.0, which marks a flow as `skein`.
- The README of the repository, of each package and of the template begins with the logo, one sentence, the smallest flow that runs, and its output. A test runs each of these flows and compares the output with the page.
- Each README shows how to install the package from GitHub.
- `scripts/readme.py` is new: it runs the flow of a README and writes the output into the page. A package made by `scripts/new.py` begins in the same way.
- The README of every package has the same headings in the same order, and says of each step whether it is safe to repeat. A package made by `scripts/new.py` has them too, and its commands name its own folder.
- The outputs are those of the core with the new command line, which says when a line ended and how long it took. The packages did not change for it.
- Tests check that no page holds a colour, a badge, a picture but the logo or a broken link, and that no code writes an escape code.

### skein-steps-ai 0.4.2

- It depends on `skein-core`.

### skein-steps-data 0.4.2

- It depends on `skein-core`.

### skein-steps-email 0.1.1

- It depends on `skein-core`.

### skein-steps-github 0.1.1

- It depends on `skein-core`.

### skein-steps-gitlab 0.1.1

- It depends on `skein-core`.

### skein-steps-http 0.1.1

- It depends on `skein-core`.

### skein-steps-jira 0.1.1

- It depends on `skein-core`.

### skein-steps-mcp 0.1.1

- It depends on `skein-core`.

### skein-steps-slack 0.1.1

- It depends on `skein-core`.

## 0.4.1

`skein-steps-ai` and `skein-steps-data` ask for the drivers of interface 1. Their limits before also allowed older drivers, which the core refuses with `R008`. No step changed.

The seven packages for a service stay at 0.1.0. They were tested with Core 0.9.2 and the drivers of 0.4.0. The ones for GitHub and GitLab need Core 0.9.2, because their drivers do.

### skein-steps-ai 0.4.1

- Needs `skein-drivers-files>=0.3.1`, `skein-drivers-model>=0.4.0` and `skein-drivers-search>=0.3.2`; with the extras, `skein-drivers-decide>=0.1.1`, `skein-drivers-forecast>=0.2.0` and `skein-drivers-vectors>=0.1.1`.

### skein-steps-data 0.4.1

- Needs `skein-drivers-files>=0.3.1`.

## 0.4.0

Step packages for seven services, and interface 1 of the core.

**Every package needs the core's 0.9.0**: it has `SKEIN_INTERFACE = 1` and depends on `skein>=0.9,<2`. Core 0.9.0 refuses a package of interface 0. No step changed for it.

The examples, the tests and the documents use the language of Skein 0.7: `FLOW:` and `flows/`, `WITH the fast model [model_fast]`, and free text on each `RUN`, `GO`, `ON` and `WITH`. The steps did not change for it.

`examples/forecast` has a second flow, `local-model.skein`: `forecast` with a model that `SERVE` starts beside the run. It uses a stand-in for the model; the table for Timestral is in its README.

`examples/review-merged` is new: a flow on a schedule that reviews what was merged in GitLab, each merge request once, with `START every 5 minutes`, `{last.started}` and `ONCE`.

`examples/support-desk` is new: tickets answered by email, with an issue in GitLab for a person and a summary in Slack. It uses five packages, and `WITH`, `NEEDS`, `REQUIRES` and `ONCE` of Skein 0.7.

None of the seven new packages was run against its real service: they were tested with the fakes of the drivers.

### skein-steps-ai 0.4.0

- For the core's interface 1. The steps are those of 0.3.2.
- `forecast` can use a model that runs beside the flow, through `SERVE` and `skein-drivers-local`. It was not run with the real Timestral.

### skein-steps-data 0.4.0

- For the core's interface 1. The steps are those of 0.3.0.

### skein-steps-github 0.1.0

- New package over the `github` driver: `read_pull_request`, `read_pull_request_diff`, `read_pull_request_checks`, `list_open_pull_requests`, `list_merged_pull_requests`, `read_github_file`, `search_github_issues`, `comment_on_pull_request`, `open_github_issue`, `open_pull_request` and `open_pull_request_into`, and the start steps `pull_request_opened`, `pull_request_merged` and `workflow_run_failed` for GitHub Actions.

### skein-steps-gitlab 0.1.0

- New package over the `gitlab` driver: `read_merge_request`, `read_merge_request_diff`, `read_merge_request_pipeline`, `list_open_merge_requests`, `list_merged_merge_requests`, `read_gitlab_file`, `search_gitlab_issues`, `comment_on_merge_request`, `open_gitlab_issue`, `open_merge_request` and `open_merge_request_into`, and the start steps `merge_request_opened`, `merge_request_merged` and `pipeline_failed` for GitLab CI.

### skein-steps-jira 0.1.0

- New package over the `jira` driver: `read_issue`, `search_issues`, `read_comments`, `open_issue`, `open_issue_as`, `comment_on_issue` and `move_issue`.

### skein-steps-slack 0.1.0

- New package over the `slack` driver: `post_message`, `reply_to_message`, `upload_file` and `read_messages`.

### skein-steps-mcp 0.1.0

- New package over the `mcp` driver: `list_tools`, `read_tool` and `call_tool`.

### skein-steps-email 0.1.0

- New package over the `email` driver: `send_email` and `send_email_text`, each also with files.

### skein-steps-http 0.1.0

- New package over the `http` driver: `get_response`, `send_post`, `send_put`, `send_patch`, `send_delete` and `delete_address`. Each gives the status, the text and the data of the answer, and takes headers in a doc string.

## After 0.3.0

### skein-steps-ai 0.3.2

- `describe_images_as_schema` and its form with a context say what they were given when the schema is not a JSON object. The path of a file as text, such as `{input.schema}`, is refused as before, but the message now says that a path is not read here.
- Run on the real MiniMax service: `speak`, `video_frames`, `video_frames_at_scene_changes`, `transcribe_with_timings` on a video, and the four `describe_images` steps. `retrieve_under` was run on 774 real documents. `forecast`, `index_vectors`, `retrieve_similar` and the use of a `decide` driver were not run on a real service.

### skein-steps-ai 0.3.1

- `screen_text` and `screen_text_at` no longer flag a link that shows a name with a dot, such as `Node.js` or `readme.md`. Only text that a reader takes for an address counts.
- `classify_at`, `screen_text_at` and `judge_with_evidence` were run once on a real model with the `AnthropicModel` driver. The other new steps were not.

## 0.3.0

`skein-steps-ai` needs the core's 0.5.8 and `skein-steps-data` its 0.5.0. Both need the 0.3 drivers. Feature files end in `.skein`.

The steps were tested with fakes. No real provider was asked for this version.

### skein-steps-data 0.3.0

- Works with the core's 0.5 and the 0.3 drivers. No step changed.

### skein-steps-ai 0.3.0

- `classify_rows` and `classify_slice` name the row when the model driver gives up on it.
- The extras `decide`, `forecast` and `vectors` install the drivers that some steps need.
- `judge` gives `issues`: one `{claim, problem}` for each claim that is not supported.
- `judge_with_evidence`: `THEN {answer} is judged against {evidence:any} with the rubric`; the evidence is a text or a file.
- `classify` takes labels with descriptions and examples, as a list or from a file, and a doc string that says how to choose. It also gives `probs`, `confidence`, `calibrated` and `sure`, and asks the `decide` driver when the project binds one.
- `classify_at`: `… as one of {labels:any} at {min_confidence:float}`; `sure` says whether the confidence is high enough.
- `retrieve_under`: `GIVEN the {k:int} passages about {text} under {under} from {index:file}`, for the documents of one or more folders. Needs `skein-drivers-search` 0.3.1.
- `screen_text` and `screen_text_at`: look for orders to an AI model in text from outside, with rules and, `at` a threshold, with a model. They detect some attempts; they do not make a prompt safe.
- `forecast`: the next values of a series, with a low and a high quantile, through the `forecast` driver. New example `examples/forecast`.
- `index_vectors` and `retrieve_similar`: search by meaning, with the `model` (`embed`) and `vectors` drivers. `examples/ticket-triage` has `features/triage-similar.skein`.
- `video_frames` and `video_frames_at_scene_changes`: the frames and the audio track of a video, with `ffmpeg`.
- `transcribe` takes a video file. `transcribe_with_timings` also gives timed segments.
- `describe_images`, and three more steps with a context, a JSON schema, or both: several images in one call of a model.
- Every step that asks a model for data declares its `schemas`, so `skein check` finds a schema the provider refuses.
- `examples/ticket-triage` has `features/triage-v040.skein`: ten tickets from text to an answer, with every new feature of the language and the steps.

## 0.2.0

### skein-steps-ai 0.2.0

- `describe_image`: `WHEN the image {image:file} is described`, with an optional doc string that says what to describe.
- `label_image`: `WHEN the image {image:file} is labelled as one of {labels:list}`.
- `read_image`: `WHEN {fields:list} are read from the image {image:file}`.
- `transcribe`: `WHEN the audio {audio:file} is transcribed`, on the new `speech` driver.
- `speak`: `WHEN {text} is spoken into {name}`, text to speech on the `speech` driver.
- Needs `skein-drivers-model` 0.2.0 (images, `speech`).

## 0.1.0

### skein-steps-data 0.1.0

- Read and count: `read_rows`, `read_document`, `count_rows`, `list_files`. Write: `write_rows`, `join_files`. Compare with labelled data: `evaluate`.
- For large sources: `index_files`, `hash_chunk`, `combine_hashes`.
- Every step is safe. A line that fails inside a writer leaves no half-written file.

### skein-steps-ai 0.1.0

- `ask`, `classify`, `extract`, `judge` (code 2 when the rubric is not met), `classify_rows`, `classify_slice`, `ask_file`, `index_documents`, `retrieve`.
- Every value from data goes into a prompt inside a tag; each step's `SYSTEM` can be overridden by a subclass in the project. Steps that call a model or a search are cached and skipped by a dry run.

### Repository

- A uv workspace, `make check` (style, types, tests without network, `skein lint`, `skein docs --check`, `STEPS.md`), the template and `scripts/new.py`.
- The `ticket-triage` example: a triage of 24 tickets, one at a time, a large file (20 000 rows, resumable), grounded answers from help pages, and a live test.
- Needs two changes in the core: iRavenIO/Skein#9 (a fake builds `list[Passage]`) and #10 (`File` and `Rows` in `dry_outputs`).
