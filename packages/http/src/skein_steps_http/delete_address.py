"""`WHEN a DELETE is sent to {url}`: delete what is at an address."""

from __future__ import annotations

from typing import Any

from skein import Result, when

from skein_steps_http.answers import DRY_OUTPUTS, OUTPUTS
from skein_steps_http.sending import URL, request


@when(
    "a DELETE is sent to {url}",
    params={"url": URL},
    examples=["WHEN a DELETE is sent to /notes/7"],
    drivers={"http": ["delete"]},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def delete_address(ctx: Any, url: str, text: str = "") -> Result:
    """Delete what is at an address of a REST API, without a body. A doc string holds headers, as
    YAML."""
    return request(ctx, "delete", url, text)
