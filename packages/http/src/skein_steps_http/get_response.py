"""`GIVEN the response of GET {url}`: read an address."""

from __future__ import annotations

from typing import Any

from skein import Result, given

from skein_steps_http.answers import OUTPUTS
from skein_steps_http.sending import URL, request


@given(
    "the response of GET {url}",
    params={"url": URL},
    examples=["GIVEN the response of GET /notes/7"],
    drivers={"http": ["get"]},
    outputs=OUTPUTS,
)
def get_response(ctx: Any, url: str, text: str = "") -> Result:
    """Read an address of a REST API. An answer above 64 KiB, or one that is neither JSON nor text,
    is only in the file. A doc string holds headers, as YAML."""
    return request(ctx, "get", url, text)
