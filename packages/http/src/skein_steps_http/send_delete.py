"""`WHEN {body:any} is sent with DELETE to {url}`: delete with a body."""

from __future__ import annotations

from typing import Any

from skein import Result, when

from skein_steps_http.answers import DRY_OUTPUTS, OUTPUTS
from skein_steps_http.sending import PARAMS, send


@when(
    "{body:any} is sent with DELETE to {url}",
    params=PARAMS,
    examples=["WHEN {input.filter} is sent with DELETE to /notes"],
    drivers={"http": ["delete"]},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def send_delete(ctx: Any, body: Any, url: str, text: str = "") -> Result:
    """Delete at an address of a REST API that takes a body with DELETE. Without a body, the line
    is `WHEN a DELETE is sent to {url}`. A doc string holds headers, as YAML."""
    return send(ctx, "delete", body, url, text)
