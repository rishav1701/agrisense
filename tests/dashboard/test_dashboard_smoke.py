"""Local dashboard smoke-test checks with synthetic frontend fixtures."""

import json
from http.client import HTTPConnection
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api import main

smoke = import_module("scripts.check_dashboard")


@pytest.fixture
def preview(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Serve test assets and real API handlers without a pre-existing Vite build."""
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "app.js").write_text("/* synthetic script */", encoding="utf-8")
    (assets / "app.css").write_text("/* synthetic styles */", encoding="utf-8")
    (tmp_path / "index.html").write_text(
        '<link rel="stylesheet" href="/assets/app.css">'
        '<script type="module" src="/assets/app.js"></script><div id="root"></div>',
        encoding="utf-8",
    )
    app = FastAPI()
    app.get("/api/health")(main.health)
    app.get("/api/readiness")(main.readiness)
    app.post("/api/study-area/validate")(main.validate_study_area)
    app.mount("/", StaticFiles(directory=tmp_path, html=True))
    monkeypatch.setattr(smoke, "frontend_dist", tmp_path)
    monkeypatch.setattr(smoke, "app", app)
    return tmp_path


def test_local_preview(preview: Path) -> None:
    """Verify the entry page, assets, readiness and both validation paths."""
    report = smoke.check_dashboard()
    assert report["status"] == "passed"
    assert report["scripts"] == ["/assets/app.js"]
    assert report["stylesheets"] == ["/assets/app.css"]
    assert report["readiness"] == main.readiness()["status"]


def test_missing_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Give an actionable message before attempting to start Uvicorn."""
    monkeypatch.setattr(smoke, "frontend_dist", tmp_path)
    with pytest.raises(RuntimeError, match="npm --prefix frontend run build"):
        smoke.check_dashboard()


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("missing-root", "Missing dashboard root"),
        ("remote-script", "local production asset"),
        ("empty-css", "app.css"),
        ("missing-script", "HTTP 404"),
        ("html-fallback", "text/html"),
    ],
)
def test_incomplete_frontend(preview: Path, case: str, message: str) -> None:
    """Fail on broken bundles even if the home page returns HTTP 200."""
    page = preview / "index.html"
    html = page.read_text(encoding="utf-8")
    if case == "missing-root":
        html = html.replace('id="root"', 'id="other"')
    elif case == "remote-script":
        html = html.replace("/assets/app.js", "https://example.invalid/app.js")
    elif case == "empty-css":
        (preview / "assets/app.css").write_bytes(b" ")
    elif case == "missing-script":
        html = html.replace("app.js", "missing.js")
    else:
        html = html.replace("app.js", "fallback.html")
        (preview / "assets/fallback.html").write_text(html, encoding="utf-8")
    page.write_text(html, encoding="utf-8")
    with pytest.raises(RuntimeError, match=message):
        smoke.check_dashboard()


@pytest.mark.usefixtures("preview")
@pytest.mark.parametrize(
    ("path", "response", "message"),
    [
        ("/api/health", {"status": "ok"}, "health check"),
        ("/api/readiness", {"status": "foundation", "capabilities": {}}, "unavailable"),
        (
            "/api/readiness",
            {"capabilities": {"study_area_validation": True}},
            "unavailable",
        ),
        (
            "/api/study-area/validate",
            {"valid": True, "accepted_for_acquisition": True},
            "without acquisition",
        ),
    ],
)
def test_incorrect_api_response(
    monkeypatch: pytest.MonkeyPatch, path: str, response: dict, message: str
) -> None:
    """Reject false readiness and unrequested acquisition despite HTTP success."""
    original = smoke._request

    def request(client: HTTPConnection, url: str, **kwargs: Any) -> bytes:
        if url == path:
            return json.dumps(response).encode()
        return original(client, url, **kwargs)

    monkeypatch.setattr(smoke, "_request", request)
    with pytest.raises(RuntimeError, match=message):
        smoke.check_dashboard()
