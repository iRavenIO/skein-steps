# Step `video_frames_at_scene_changes`

`GIVEN the frames of {video:file} at scene changes`

Take a frame of a video at its start and at each scene change, and its audio track, with `ffmpeg`.

## Parameters

| Name | Type | Description |
|---|---|---|
| `video` | file | The video: a local file that ffmpeg can read (mp4, mov, mkv, webm). |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `frames` | File |   |
| `count` | int | int\|min:0 |
| `audio` | list[File] |   |
| `duration_s` | float | number\|min:0 |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

None.

Safe: yes

Takes a data table: yes

Retry: the default for the step's safety

Timeout: 1200 s

## Dry outputs

```json
{"audio": [], "count": 0, "duration_s": 0.0, "frames": {"$file": "frames.jsonl"}}
```

## Examples

```skein
GIVEN the frames of data/demo.mp4 at scene changes
```

Package `skein-steps-ai` · interface 1
