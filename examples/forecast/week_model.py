"""A stand-in for a forecasting model: it says that the last seven days come again.

It has the API of a real local model, so the flow is the same for both (README.md · A model on your
own machine)."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.request import urlopen

from skein_drivers_local import ModelServer, Runner

WEEK = 7
SPREAD = 20.0  # between the quantiles 0 and 1


class WeekRunner(Runner):
    """Serves the stand-in at `POST /v1/forecast`."""

    contract = "forecast"

    @classmethod
    def check(cls, config: Any) -> None:
        if config.model != "last-week":
            raise ValueError(f"the runner week has only the model last-week, not {config.model}")

    def serve(self) -> None:
        # A real runner would load its model here, which takes a while.
        address = (self.config.bind, self.config.port)
        with ThreadingHTTPServer(address, _Handler) as server:
            server.serve_forever()

    def ready(self) -> bool:
        with urlopen(f"http://{self.config.reach}:{self.config.port}/", timeout=5) as answer:
            return answer.status == 200

    def binding(self, address: str) -> dict[str, Any]:
        return {
            "use": "skein_drivers_forecast.local:LocalForecast",
            "settings": {"base_url": f"http://{address}"},
        }


class WeekServer(ModelServer):
    """The model server of `skein-drivers-local` with this one runner."""

    class Config(ModelServer.Config):
        RUNNERS = {"week": ("nowhere", "week_model:WeekRunner")}


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._answer({"ready": True})

    def do_POST(self) -> None:
        asked = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        week = asked["series"][-WEEK:]
        middle = [week[step % len(week)] for step in range(asked["horizon"])]
        values = [[day + (q - 0.5) * SPREAD for day in middle] for q in asked["quantiles"]]
        self._answer({"quantiles": asked["quantiles"], "values": values, "model": "last-week"})

    def _answer(self, value: Any) -> None:
        data = json.dumps(value).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:
        """No line per request."""
