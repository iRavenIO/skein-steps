"""`GIVEN the frames of {video:file} at scene changes`."""

from __future__ import annotations

from typing import Any

from skein import File, Given, Result

from skein_steps_ai.frames import DRY, OUTPUTS, VIDEO, extract


class VideoFramesAtSceneChanges(Given):
    """Take a frame of a video at its start and at each scene change, and its audio track,
    with `ffmpeg`.

    The outputs and the `max_frames` table are those of the step that takes a frame every few
    seconds."""

    pattern = "the frames of {video:file} at scene changes"
    params = {"video": VIDEO}
    examples = ["GIVEN the frames of data/demo.mp4 at scene changes"]
    outputs = OUTPUTS
    dry_outputs = DRY
    timeout = "20min"

    def run(self, ctx: Any, video: File, table: list[dict[str, Any]] | None = None) -> Result:
        return extract(ctx, video, None, table)
