"""`WHEN {body:any} is sent with PUT to {url}`: put data at an address."""

from __future__ import annotations

from typing import Any

from skein import Result, when

from skein_steps_http.answers import DRY_OUTPUTS, OUTPUTS
from skein_steps_http.sending import PARAMS, send


@when(
    "{body:any} is sent with PUT to {url}",
    params=PARAMS,
    examples=["WHEN {input.note} is sent with PUT to /notes/7"],
    drivers={"http": ["put"]},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def send_put(ctx: Any, body: Any, url: str, text: str = "") -> Result:
    """Put a value at an address of a REST API, in place of what is there. A doc string holds
    headers, as YAML."""
    return send(ctx, "put", body, url, text)
