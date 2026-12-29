"""Synthetic tests for the local ERA5-Land dashboard and CSV workflow."""

import csv
import io
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from src.data.cache import write_observation_cache

pytest.importorskip("rasterio")
export = pytest.importorskip("scripts.export_weather_temporal_view")
weather_cache = pytest.importorskip("tests.fixtures.weather_cache").weather_cache


def test_weather_export(
    weather_cache: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """List interior cells and export converted source values without overwriting."""
    args = ["--weather-dir", str(weather_cache)]
    assert export.main([*args, "--list-cells"]) == 0
    cells = json.loads(capsys.readouterr().out)["cells"]
    assert [(cell["row"], cell["column"]) for cell in cells] == [(0, 0), (0, 1)]
    assert cells[0]["center_xy"] == pytest.approx([75.05, 0.05])
    path = weather_cache / "out" / "view.json"
    args += ["--row", "0", "--column", "0", "--output", str(path)]
    assert export.main(args) == 0
    view = json.loads(path.read_bytes())
    with pytest.raises(FileExistsError):
        export.main(args)
    assert view["stageTransitions"] == []
    assert "Synthetic software fixture only." in view["limitations"]
    series = {s["id"]: s for s in view["series"]}
    assert len(series) == 10
    assert all(s["status"] == "estimate" for s in series.values())
    for name, (unit, value) in {
        "temperature_2m": ("°C", 6.85),
        "surface_pressure": ("kPa", 100),
        "surface_net_solar_radiation_sum": ("MJ/m²", 1.5),
        "surface_net_thermal_radiation_sum": ("MJ/m²", -1),
        "u_component_of_wind_10m": ("m/s", -2),
        "total_precipitation_sum": ("mm", 0),
    }.items():
        assert series[name]["unit"] == unit
        assert series[name]["samples"][0]["value"] == pytest.approx(value)
    precip = series["total_precipitation_sum"]["samples"]
    assert precip[0]["timestamp"] == "2021-08-27T00:00:00.123Z"
    assert precip[1]["value"] is None and "absent" in precip[1]["missingReason"]
    assert precip[2]["value"] == pytest.approx(2)


@pytest.mark.parametrize("row,column", [(0, -1), (0, 2), (1, 0), (True, 0), (0, 0.5)])
def test_reject_invalid_cell(weather_cache: Path, row: int, column: int) -> None:
    """Reject negative indices, out-of-area cells and non-integer coordinates."""
    with pytest.raises(ValueError, match="weather cell"):
        export.build_temporal_view(
            export.read_weather_grid(weather_cache), row=row, column=column
        )


@pytest.mark.parametrize(
    "change", ["source", "scale", "units", "mask", "duplicate", "interval"]
)
def test_bad_cache(weather_cache: Path, change: str) -> None:
    """Reject incompatible source, metadata and timeline before producing charts."""
    stack = export.read_weather_grid(weather_cache).stack
    source = stack.manifest.sources[0]
    band = stack.manifest.variables[0]
    if change == "source":
        source.collection_id = "different"
    elif change == "scale":
        band.scale = 0.1
    elif change == "units":
        band.units = "°C"
    elif change == "mask":
        band.mask_reference = "other mask"
    elif change == "duplicate":
        source.timestamps[1] = "2021-08-27T12:00:00Z"
    else:
        source.timestamps[1] = "2021-08-30T00:00:00Z"
    write_observation_cache(stack, cache_dir=weather_cache)
    with pytest.raises(ValueError):
        export.read_weather_grid(weather_cache)


@pytest.mark.skipif(shutil.which("node") is None, reason="Dashboard requires Node")
def test_import_weather_and_filter_csv(weather_cache: Path) -> None:
    """Exercise the actual dashboard parser, gap model and variable/date filters."""
    grid = export.read_weather_grid(weather_cache)
    grid.stack.variables["surface_pressure"][0, 0, 1] = np.inf
    grid.stack.variables["total_precipitation_sum"][1, 0, 1] = -0.001
    view = export.build_temporal_view(grid, row=0, column=1)
    items = {s["id"]: s for s in view["series"]}
    assert "Non-finite" in items["surface_pressure"]["samples"][0]["missingReason"]
    precip = items["total_precipitation_sum"]
    assert precip["samples"][2]["value"] == pytest.approx(-1)
    assert "Review" in precip["qualityState"]
    assert any(
        "2021-08-29" in note and "negative" in note for note in precip["limitations"]
    )
    result = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
        import {readFileSync} from 'node:fs';
        import {parseTemporalViewJson, buildChartModel, filterTemporalView,
                serializeTemporalCsv} from './frontend/src/dashboard/temporalAnalyticsData.mjs';
        const view = parseTemporalViewJson(readFileSync(0, 'utf8'));
        const chart = buildChartModel(view.series[0], view.interval);
        const range = filterTemporalView(view, {start:'2021-08-28', end:'2021-08-30'}, 'temperature_2m_max');
        console.log(JSON.stringify([chart.segments.length, serializeTemporalCsv(range)]));
        """,
        ],
        input=json.dumps(view, allow_nan=False),
        capture_output=True,
        check=True,
        encoding="utf-8",
        cwd=Path(__file__).resolve().parents[2],
    )
    segments, content = json.loads(result.stdout)
    assert segments == 2
    rows = list(csv.DictReader(io.StringIO(content)))
    assert len(rows) == 2
    assert [r["missing_reason"] for r in rows] == [
        "UTC day absent from cache",
        "Masked weather cell",
    ]
    assert all(r["unit"] == "°C" and r["value"] == "" for r in rows)
    assert "column 1" in rows[0]["limitations"]
    assert "temperature_2m_max" in rows[0]["source_reference"]
