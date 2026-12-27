# `skein_steps_ai`

The importable code of the package [`skein-steps-ai`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [ask.py](ask.py) | Step `WHEN the model is asked {prompt}` |
| [ask_file.py](ask_file.py) | Step `WHEN the model is shown {document:file}` |
| [classify.py](classify.py) | Step `WHEN {subject} is classified as one of {labels:any}` |
| [classify_at.py](classify_at.py) | Step `WHEN {subject} is classified as one of {labels:any} at {min_confidence:float}` |
| [classify_rows.py](classify_rows.py) | Step `WHEN each row of {source:file} is classified by {column} as one of {labels:list} into {name}` |
| [classify_slice.py](classify_slice.py) | Step `WHEN each row of the part {part:slice} is classified by {column} as one of {labels:list}` |
| [extract.py](extract.py) | Step `WHEN {fields:list} are extracted from {text}` |
| [judge.py](judge.py) | Step `THEN {answer} is judged with the rubric` |
| [judge_with_evidence.py](judge_with_evidence.py) | Step `THEN {answer} is judged against {evidence:any} with the rubric` |
| [screen_text.py](screen_text.py) | Step `WHEN {subject} is screened for instructions`, by rules |
| [screen_text_at.py](screen_text_at.py) | Step `WHEN {subject} is screened for instructions at {min_confidence:float}`, by rules and then a model |
| [index_documents.py](index_documents.py) | Step `GIVEN the documents {docs:files}` |
| [retrieve.py](retrieve.py) | Step `GIVEN the {k:int} passages about {text} from {index:file}` |
| [retrieve_under.py](retrieve_under.py) | Step `GIVEN the {k:int} passages about {text} under {under} from {index:file}` |
| [index_vectors.py](index_vectors.py) | Step `GIVEN the vectors of {items:file} are indexed in {collection}` |
| [retrieve_similar.py](retrieve_similar.py) | Step `GIVEN the {k:int} items most like {query} from {db:file} in {collection}` |
| [forecast.py](forecast.py) | Step `WHEN the next {horizon:int} values of {series:json} are forecast` |
| [describe_image.py](describe_image.py) | Step `WHEN the image {image:file} is described` |
| [describe_images.py](describe_images.py) | Step `WHEN the images {images:json} are described` |
| [describe_images_with_context.py](describe_images_with_context.py) | Step `WHEN the images {images:json} are described with the context {context}` |
| [describe_images_as_schema.py](describe_images_as_schema.py) | Step `WHEN the images {images:json} are described as {schema:json}` |
| [describe_images_as_schema_with_context.py](describe_images_as_schema_with_context.py) | Step `WHEN the images {images:json} are described as {schema:json} with the context {context}` |
| [label_image.py](label_image.py) | Step `WHEN the image {image:file} is labelled as one of {labels:list}` |
| [read_image.py](read_image.py) | Step `WHEN {fields:list} are read from the image {image:file}` |
| [video_frames.py](video_frames.py) | Step `GIVEN the frames of {video:file} every {seconds:float} seconds`. Needs `ffmpeg` |
| [video_frames_at_scene_changes.py](video_frames_at_scene_changes.py) | Step `GIVEN the frames of {video:file} at scene changes`. Needs `ffmpeg` |
| [transcribe.py](transcribe.py) | Step `WHEN the audio {audio:file} is transcribed` |
| [transcribe_with_timings.py](transcribe_with_timings.py) | Step `WHEN the audio {audio:file} is transcribed with timings` |
| [speak.py](speak.py) | Step `WHEN {text} is spoken into {name}` |
| [prompts.py](prompts.py) | Shared code: how a value from data goes into a prompt, inside a tag; checks of labels and fields |
| [choosing.py](choosing.py) | Shared code: one label with probabilities, from `decide` if bound, else from `model` |
| [judging.py](judging.py) | Shared code: prompt, schema and verdict of the two judge steps |
| [row_labels.py](row_labels.py) | Shared code: the row by row loop of `classify_rows` and `classify_slice` |
| [searching.py](searching.py) | Shared code: search and the file of passages, for the two retrieve steps |
| [screening.py](screening.py) | Shared code: the rules that find orders to a model and hidden text |
| [image_set.py](image_set.py) | Shared code: images, prompt and call of the steps for several images |
| [frames.py](frames.py) | Shared code: frames out of a video, for the two video steps |
| [hearing.py](hearing.py) | Shared code: file, call and outputs of the two transcription steps |
| [ffmpeg.py](ffmpeg.py) | Shared code: calls of `ffmpeg` and `ffprobe` with argument lists, local files and a time limit |
| [failing.py](failing.py) | Shared code: `Failed`, which aborts a file writer so no half-written file is left |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contracts of `files`, `model` (with `speech`) and `search`. The extras `decide`, `forecast` and `vectors` bring one more contract each. The steps for video need `ffmpeg` and `ffprobe` on the machine.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- A value from data goes into a prompt through `tag`, and the system prompt says that tagged text is data.
- A step that calls a model or a search declares `cache=True` ([docs/steps.md](../../../../docs/steps.md#rules-for-every-step-here) has the rules and the reasons). `forecast` is not cached: a series given as a path is not part of the cache key.
- A step reaches the outside only through `ctx.drivers`; the video steps call `ffmpeg` on local files.

## Test

```console
uv run pytest packages/ai -q
uv run skein lint packages/ai
```
