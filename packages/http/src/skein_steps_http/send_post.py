"""`WHEN {body:any} is sent with POST to {url}`: send data to an address."""

from __future__ import annotations

from typing import Any

from skein import Result, when

from skein_steps_http.answers import DRY_OUTPUTS, OUTPUTS
from skein_steps_http.sending import PARAMS, send


@when(
    "{body:any} is sent with POST to {url}",
    params=PARAMS,
    examples=["WHEN {input.note} is sent with POST to /notes"],
    drivers={"http": ["post"]},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def send_post(ctx: Any, body: Any, url: str, text: str = "") -> Result:
    """Send a value to an address of a REST API with POST. It is never repeated, because sending it
    twice can do the thing twice. A doc string holds headers, as YAML."""
    return send(ctx, "post", body, url, text)
