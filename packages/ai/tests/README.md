# `packages/ai/tests`

The tests of [`skein-steps-ai`](../README.md). Each builds a small project in a temporary folder and runs a flow on fake drivers.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | A temporary project with a fake model; `UncheckedModel` for answers that break a schema |
| [vector_fakes.py](vector_fakes.py) | Lines and records shared by the two vector tests |
| [test_ask.py](test_ask.py) | `ask` |
| [test_ask_file.py](test_ask_file.py) | `ask_file` |
| [test_classify.py](test_classify.py) | `classify` |
| [test_classify_at.py](test_classify_at.py) | `classify_at`: threshold, probabilities and both backends |
| [test_classify_rows.py](test_classify_rows.py) | `classify_rows` |
| [test_classify_slice.py](test_classify_slice.py) | `classify_slice` |
| [test_extract.py](test_extract.py) | `extract` |
| [test_judge.py](test_judge.py) | `judge` |
| [test_judge_with_evidence.py](test_judge_with_evidence.py) | `judge_with_evidence` |
| [test_screen_text.py](test_screen_text.py) | `screen_text`: the rules |
| [test_screen_text_at.py](test_screen_text_at.py) | `screen_text_at`: the model layer |
| [test_index_documents.py](test_index_documents.py) | `index_documents` |
| [test_retrieve.py](test_retrieve.py) | `retrieve` |
| [test_retrieve_under.py](test_retrieve_under.py) | `retrieve_under` |
| [test_index_vectors.py](test_index_vectors.py) | `index_vectors` |
| [test_retrieve_similar.py](test_retrieve_similar.py) | `retrieve_similar` |
| [test_forecast.py](test_forecast.py) | `forecast` |
| [test_describe_image.py](test_describe_image.py) | `describe_image` |
| [test_describe_images.py](test_describe_images.py) | `describe_images` |
| [test_describe_images_with_context.py](test_describe_images_with_context.py) | `describe_images_with_context` |
| [test_describe_images_as_schema.py](test_describe_images_as_schema.py) | `describe_images_as_schema` |
| [test_describe_images_as_schema_with_context.py](test_describe_images_as_schema_with_context.py) | `describe_images_as_schema_with_context` |
| [test_label_image.py](test_label_image.py) | `label_image` |
| [test_read_image.py](test_read_image.py) | `read_image` |
| [test_video_frames.py](test_video_frames.py) | `video_frames` |
| [test_video_frames_at_scene_changes.py](test_video_frames_at_scene_changes.py) | `video_frames_at_scene_changes` |
| [test_transcribe.py](test_transcribe.py) | `transcribe` |
| [test_transcribe_with_timings.py](test_transcribe_with_timings.py) | `transcribe_with_timings` |
| [test_speak.py](test_speak.py) | `speak` |
| [test_classify_labels.py](test_classify_labels.py) | The forms the labels of `classify` can take |
| [test_transcribe_video.py](test_transcribe_video.py) | `transcribe` on a video |
| [test_media_feature.py](test_media_feature.py) | One flow with four image and audio steps |
| [test_schemas_declared.py](test_schemas_declared.py) | Every step that asks for data declares a schema that a provider takes |
| [test_live_media.py](test_live_media.py) | Image and audio steps on real providers. Marked `live` |

`media/` holds a small image and a silent recording (test data).

## Rules here

- No network and no key. The answers come from the fakes of the drivers.
- The video tests need `ffmpeg` and are skipped without it.
- A test marked `live` is off by default and costs money. The top of [test_live_media.py](test_live_media.py) lists the variables it needs. Load the keys into the environment; never write them to a file. The live tests have not been run: there were no keys.

## Test

```console
uv run pytest packages/ai -q
uv run pytest packages/ai -m live -q -rs    # the live tests
```
