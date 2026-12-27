"""`WHEN {body:any} is sent with PATCH to {url}`: change a part of what is at an address."""

from __future__ import annotations

from typing import Any

from skein import Result, when

from skein_steps_http.answers import DRY_OUTPUTS, OUTPUTS
from skein_steps_http.sending import PARAMS, send


@when(
    "{body:any} is sent with PATCH to {url}",
    params=PARAMS,
    examples=["WHEN {input.change} is sent with PATCH to /notes/7"],
    drivers={"http": ["patch"]},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def send_patch(ctx: Any, body: Any, url: str, text: str = "") -> Result:
    """Change a part of what is at an address of a REST API. It is never repeated, because sending
    it twice can do the thing twice. A doc string holds headers, as YAML."""
    return send(ctx, "patch", body, url, text)
