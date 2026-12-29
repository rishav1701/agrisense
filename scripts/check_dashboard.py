"""Smoke-test the local production dashboard and API using app dependencies only.

The study-area request is an explicitly synthetic software fixture. This check
uses loopback HTTP only and never contacts providers or requests acquisition.
"""

from __future__ import annotations

import json
import socket
from html.parser import HTMLParser
from http.client import HTTPConnection
from threading import Thread
from time import monotonic
from typing import Any

import uvicorn

from src.api.main import app, frontend_dist


class _Page(HTMLParser):
    """Find the React mount and the production assets referenced by the page."""

    def __init__(self) -> None:
        super().__init__()
        self.root = False
        self.scripts: list[str] = []
        self.styles: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Collect external scripts and styles without executing them."""
        fields = dict(attrs)
        if fields.get("id") == "root":
            self.root = True
        if tag == "script" and (src := fields.get("src")):
            self.scripts.append(src)
        if (
            tag == "link"
            and fields.get("rel") == "stylesheet"
            and (href := fields.get("href"))
        ):
            self.styles.append(href)


def _request(
    client: HTTPConnection,
    path: str,
    *,
    types: tuple[str, ...] = ("application/json",),
    payload: dict[str, Any] | None = None,
    expected: int = 200,
) -> bytes:
    """Require the expected HTTP status, content type and a nonempty response."""
    if payload is None:
        client.request("GET", path)
    else:
        client.request(
            "POST", path, json.dumps(payload), {"Content-Type": "application/json"}
        )
    response = client.getresponse()
    body = response.read()
    mime = response.headers.get_content_type()
    if response.status != expected or mime not in types or not body.strip():
        raise RuntimeError(
            f"{path} returned HTTP {response.status}, {mime}, {len(body)} bytes"
        )
    return body


def _check_routes(client: HTTPConnection) -> dict[str, Any]:
    """Exercise the dashboard and the same API routes used by the browser."""
    page = _Page()
    page.feed(_request(client, "/", types=("text/html",)).decode("utf-8"))
    page.close()
    if not page.root or not page.scripts or not page.styles:
        raise RuntimeError(
            "Missing dashboard root, script or stylesheet. Rebuild the frontend."
        )
    for path in page.scripts + page.styles:
        if not path.startswith("/assets/"):
            raise RuntimeError(f"Expected a local production asset, got {path}")
        types = (
            ("text/css",)
            if path in page.styles
            else ("text/javascript", "application/javascript")
        )
        _request(client, path, types=types)

    health = json.loads(_request(client, "/api/health"))
    if (
        not isinstance(health, dict)
        or health.get("status") != "ok"
        or health.get("service") != "agrisense-api"
    ):
        raise RuntimeError("AgriSense health check failed")
    readiness = json.loads(_request(client, "/api/readiness"))
    if (
        not isinstance(readiness, dict)
        or not isinstance(readiness.get("status"), str)
        or not readiness["status"].strip()
        or not isinstance(readiness.get("capabilities"), dict)
        or readiness["capabilities"].get("study_area_validation") is not True
    ):
        raise RuntimeError("Study-area validation is unavailable")

    # Synthetic geometry for structural validation only.
    payload = {
        "aoi_geometry": {
            "type": "Polygon",
            "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 0]]],
        },
        "start_date": "2000-01-01",
        "end_date": "2000-01-02",
    }
    route = "/api/study-area/validate"
    valid = json.loads(_request(client, route, payload=payload))
    if (
        not isinstance(valid, dict)
        or valid.get("valid") is not True
        or valid.get("accepted_for_acquisition") is not False
    ):
        raise RuntimeError("Expected structural validation without acquisition")
    payload["end_date"] = payload["start_date"]
    rejected = json.loads(_request(client, route, payload=payload, expected=422))
    if not isinstance(rejected, dict) or not rejected.get("detail"):
        raise RuntimeError("Invalid interval rejection is missing a reason")
    return {
        "status": "passed",
        "scripts": page.scripts,
        "stylesheets": page.styles,
        "readiness": readiness["status"],
        "study_area": "valid request accepted for validation only, empty interval rejected",
    }


def check_dashboard() -> dict[str, Any]:
    """Serve the built app on a temporary loopback port and verify its routes.

    Returns:
        The checked asset paths and API status.

    Raises:
        RuntimeError: If the build, server or HTTP responses fail a check.
    """
    if not (frontend_dist / "index.html").is_file():
        raise RuntimeError(
            "Missing dashboard build. Run npm --prefix frontend run build first."
        )
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        host, port = listener.getsockname()
        server = uvicorn.Server(
            uvicorn.Config(app, host=host, port=port, log_level="error")
        )
        worker = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        client = HTTPConnection(host, port, timeout=10)
        worker.start()
        try:
            deadline = monotonic() + 10
            while not server.started:
                if not worker.is_alive() or monotonic() >= deadline:
                    raise RuntimeError("Dashboard server did not start")
                worker.join(0.02)
            return _check_routes(client)
        finally:
            client.close()
            server.should_exit = True
            worker.join(10)
            if worker.is_alive():
                raise RuntimeError("Dashboard server did not stop")


if __name__ == "__main__":
    try:
        print(json.dumps(check_dashboard(), indent=2))
    except (OSError, RuntimeError, ValueError) as error:
        raise SystemExit(f"Dashboard check failed: {error}") from error
