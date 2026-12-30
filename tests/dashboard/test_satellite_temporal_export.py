"""Synthetic checks for the offline satellite-to-dashboard export."""

import csv
import io
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from src.data.cache import read_observation_cache, write_observation_cache

pytest.importorskip("rasterio")
builder = pytest.importorskip("scripts.build_jurala_satellite_stack")
export = pytest.importorskip("scripts.export_satellite_temporal_view")
synthetic_products = pytest.importorskip(
    "tests.data.test_jurala_satellite_stack"
).products
ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def windows(synthetic_products: Path) -> Path:
    """Build one small synthetic archive for single-window checks."""
    folder = Path("sat")
    builder._assemble(8, folder)
    return folder


def test_selects_only_matching_window(
    synthetic_products: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Read a clipped edge window once and retain both sensor timelines."""
    windows = Path("sat")
    builder._assemble(2, windows)
    calls = []

    def tracked(stack_id: str, *, cache_dir: Path):
        calls.append(stack_id)
        return read_observation_cache(stack_id, cache_dir=cache_dir)

    monkeypatch.setattr(export, "read_observation_cache", tracked)
    view = export.build_temporal_view(windows, row=2, column=4)
    assert len(calls) == 1 and calls[0].endswith("-r2-c4-h1-w1")
    assert view["interval"] == {"start": "2021-08-27", "end": "2021-10-23"}
    assert view["stageTransitions"] == []
    assert "row 2, column 4" in view["limitations"][0]
    items = {s["id"]: s for s in view["series"]}
    assert len(items) == 5
    optical = items["NDVI"]
    assert optical["samples"][0] == {"timestamp": "2021-08-27T00:00:00Z", "value": 14}
    assert optical["samples"][1]["value"] is None
    assert optical["samples"][1]["missingReason"]
    assert optical["unit"] == "unitless"
    assert "Midnight UTC" in optical["timeSupport"]
    radar = items["VV_dB"]
    assert radar["samples"] == [{"timestamp": "2021-09-02T00:00:00Z", "value": 14}]
    assert radar["unit"] == "dB"
    assert builder.season.COLLECTIONS["sentinel1"] in radar["sourceReference"]
    assert calls[0] in radar["sourceReference"]


def test_cli_preserves_zero_and_rejects_overwrite(windows: Path) -> None:
    """Keep valid zeroes and explicit missing reasons in strict JSON."""
    args = [
        "--satellite-dir",
        str(windows),
        "--row",
        "0",
        "--column",
        "0",
        "--output",
        "out/view.json",
    ]
    assert export.main(args) == 0
    path = Path("out/view.json")
    original = path.read_bytes()
    items = {s["id"]: s for s in json.loads(original)["series"]}
    assert items["NDVI"]["samples"][0]["value"] == 0
    assert items["VV_dB"]["samples"][0]["value"] is None
    assert items["VV_dB"]["samples"][0]["missingReason"]
    with pytest.raises(FileExistsError):
        export.main(args)
    assert path.read_bytes() == original


@pytest.mark.skipif(
    shutil.which("node") is None, reason="Node is required for the dashboard"
)
def test_dashboard_import_chart_filter_and_csv(windows: Path) -> None:
    """Run the actual frontend parser, filters, chart model and CSV serializer."""
    view = export.build_temporal_view(windows, row=1, column=1)
    result = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
        import { readFileSync } from 'node:fs';
        import { parseTemporalViewJson, buildChartModel, filterTemporalView,
                 serializeTemporalCsv } from './frontend/src/dashboard/temporalAnalyticsData.mjs';
        const view = parseTemporalViewJson(readFileSync(0, 'utf8'));
        const optical = view.series.find(s => s.id === 'NDVI');
        const chart = buildChartModel(optical, view.interval);
        const range = filterTemporalView(view, {start: '2021-08-27', end: '2021-09-05'});
        console.log(JSON.stringify([chart.missingCount, serializeTemporalCsv(range)]));
        """,
        ],
        input=json.dumps(view, allow_nan=False),
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
    )
    missing, content = json.loads(result.stdout)
    assert missing == 2
    rows = list(csv.DictReader(io.StringIO(content)))
    assert len(rows) == 5
    assert all(row["timestamp"] < "2021-09-05" for row in rows)
    ndvi = next(row for row in rows if row["name"] == "Sentinel-2 NDVI")
    assert ndvi["value"] == "" and ndvi["missing_reason"]
    assert ndvi["quality_state"].startswith("Provisional")
    assert "row 1, column 1" in ndvi["limitations"]


@pytest.mark.parametrize(
    ("row", "column"), [(-1, 0), (3, 0), (0, 5), (0, -1), (False, 0)]
)
def test_reject_invalid_pixel(windows: Path, row: int, column: int) -> None:
    """Never wrap a negative index or silently truncate a coordinate."""
    with pytest.raises(ValueError, match="pixel"):
        export.build_temporal_view(windows, row=row, column=column)


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("overlap", "exactly one"),
        ("gap", "exactly one"),
        ("shift", "grid transform"),
        ("dates", "dates disagree"),
        ("outside", "outside the study area"),
        ("nonfinite", "non-finite"),
        ("sensor", "collection IDs"),
        ("scale", "unit scale"),
        ("mask", "mask reference"),
        ("order", "daily timeline"),
    ],
)
def test_reject_inconsistent_cache(windows: Path, case: str, message: str) -> None:
    """Do not chart the wrong window, wrong time axis or an invalid value."""
    path = windows / "index.json"
    index = json.loads(path.read_bytes())
    products = index["products"]
    if case == "overlap":
        products.append(products[0])
    elif case == "gap":
        products.pop(0)
    elif case == "shift":
        index["grid_transform"][2] += 20
    elif case == "dates":
        index["timestamps"]["sentinel2"].reverse()
    else:
        stack = read_observation_cache(products[0]["stack_id"], cache_dir=windows)
        if case == "outside":
            stack.manifest.aoi_geometry = {
                "type": "Polygon",
                "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]],
            }
        elif case == "sensor":
            stack.manifest.sources[0].collection_id = "wrong-collection"
        elif case == "scale":
            stack.manifest.variables[0].scale = 0.001
        elif case == "mask":
            variable = stack.manifest.variables[0]
            variable.mask_reference = None
            variable.missing_reasons["mask_reference"] = "missing in synthetic test"
        elif case == "order":
            for source in stack.manifest.sources:
                if source.source_id == "sentinel2":
                    source.timestamps.reverse()
            index["timestamps"]["sentinel2"].reverse()
        else:
            stack.variables["NDVI"][0, 0, 0] = np.inf
        write_observation_cache(stack, cache_dir=windows)
    path.write_text(json.dumps(index), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        export.build_temporal_view(windows, row=0, column=0)
