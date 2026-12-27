"""`GIVEN the frames of {video:file} every {seconds} seconds`."""

from __future__ import annotations

from typing import Any

from skein import File, Given, Result

from skein_steps_ai.frames import DRY, OUTPUTS, VIDEO, extract


class VideoFrames(Given):
    """Take a frame of a video every few seconds, and its audio track, with `ffmpeg`.

    `frames` is a file of JSONL, one line per frame with `path` and `time_s`. `audio` holds one
    `.m4a` file, or nothing when the video has no sound. At most 32 frames are taken, spread
    evenly; a data table with the column `max_frames` changes the cap. `ffmpeg` and `ffprobe`
    must be on `PATH` where the step runs: `skein check` does not look for them."""

    pattern = "the frames of {video:file} every {seconds:float} seconds"
    params = {"video": VIDEO, "seconds": "The time between two frames."}
    examples = ["GIVEN the frames of data/demo.mp4 every 5 seconds"]
    outputs = OUTPUTS
    dry_outputs = DRY
    timeout = "20min"

    def run(
        self, ctx: Any, video: File, seconds: float, table: list[dict[str, Any]] | None = None
    ) -> Result:
        if not seconds > 0:
            return Result.fail("the time between two frames must be more than 0 seconds")
        return extract(ctx, video, seconds, table)
