"""Synthetic software tests for the downloaded-grid weather cache."""

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from src.data.cache import read_observation_cache

rasterio = pytest.importorskip("rasterio")
weather = pytest.importorskip("scripts.build_jurala_weather_cache")


@pytest.fixture
def products(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Create two out-of-order synthetic dates with one exterior cell."""
    monkeypatch.chdir(tmp_path_factory.mktemp("wx"))
    folder = weather.season.CACHE_ROOT / "era5land"
    folder.mkdir(parents=True)
    Path("config").mkdir()
    geometry = {
        "type": "Polygon",
        "coordinates": [[[75, 0], [75.2, 0], [75.2, 0.1], [75, 0.1], [75, 0]]],
    }
    weather.season.AOI_PATH.write_text(json.dumps(geometry), encoding="utf-8")
    grid = {
        "crs": "EPSG:4326",
        "transform": [0.1, 0, 75, 0, -0.1, 0.1],
        "shape": [1, 3],
        "aoi_center_pixels": 2,
        "resampling": "synthetic download method",
    }
    manifest = {
        "source": weather.season.COLLECTIONS["era5land"],
        "aoi": "config/study_area.geojson",
        "period_start_inclusive": "2021-08-27",
        "period_end_exclusive": "2021-10-23",
        "source_projection": {
            "crs": "EPSG:4326",
            "transform": [0.1, 0, -180.05, 0, -0.1, 90.05],
        },
        "source_nominal_pixel_size_m": 11132,
        "download_grid": grid,
        "download_crs": grid["crs"],
        "bands": [{"name": "test_a", "units": "K"}, {"name": "test_b", "units": "Pa"}],
        "timestamps": "UTC image times",
        "aggregation": "Synthetic daily aggregates",
        "citation": "Synthetic test fixture",
        "limitations": ["Synthetic data for software checks only."],
        "dates": [],
    }
    for day in ("2021-08-29", "2021-08-27"):
        path = folder / f"{day}.tif"
        stamp = datetime.fromisoformat(day).replace(tzinfo=timezone.utc)
        manifest["dates"].append(
            {
                "path": str(path),
                "date": day,
                "timestamp_ms": int(stamp.timestamp()) * 1000 + 123,
            }
        )
        values = np.array([[[0, -9999, -9999]], [[np.nan, -1.35, -9999]]])
        if day == "2021-08-29":
            values[:] = -9999
        with rasterio.open(
            path,
            "w",
            driver="GTiff",
            width=3,
            height=1,
            count=2,
            dtype="float64",
            nodata=-9999,
            crs=grid["crs"],
            transform=rasterio.Affine(*grid["transform"]),
        ) as raster:
            raster.descriptions = ("test_a", "test_b")
            raster.write(values)
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return folder


def test_cache_preserves_grid_time_and_masks(
    products: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Keep real zeroes, per-band gaps, missing days and all-invalid dates distinct."""
    assert weather.main([]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert not list(Path(".").rglob("*.npz"))
    assert summary["timestamps"] == [
        "2021-08-27T00:00:00.123+00:00",
        "2021-08-29T00:00:00.123+00:00",
    ]
    assert summary["valid_pixels_by_date"] == {"test_a": [1, 0], "test_b": [1, 0]}
    assert len(summary["missing_daily_dates"]) == 55
    assert summary["missing_daily_dates"][0] == "2021-08-28"
    assert any("2021-08-28" in note for note in summary["limitations"])
    args = ["--cache-dir", "out"]
    assert weather.main(args) == 0
    written = json.loads(capsys.readouterr().out)
    archive = Path(written.pop("archive"))
    assert written == summary
    restored = read_observation_cache(summary["stack_id"], cache_dir="out")
    manifest = json.loads((products / "manifest.json").read_bytes())
    source = restored.manifest.sources[0]
    assert json.loads(source.native_grid) == manifest["source_projection"]
    assert source.native_resolution_m == 11132
    assert source.timestamps == summary["timestamps"]
    assert restored.manifest.grid_shape == (1, 3)
    assert (
        list(restored.manifest.grid_transform) == manifest["download_grid"]["transform"]
    )
    assert restored.manifest.analysis_crs == "EPSG:4326"
    assert [v.units for v in restored.manifest.variables] == ["K", "Pa"]
    assert (
        restored.manifest.variables[0].resampling_method == "synthetic download method"
    )
    for name, col, value in (("test_a", 0, 0), ("test_b", 1, -1.35)):
        expected = np.full((2, 1, 3), np.nan, dtype=np.float32)
        expected[0, 0, col] = value
        np.testing.assert_array_equal(restored.variables[name], expected)
        np.testing.assert_array_equal(
            restored.validity_masks[name], np.isfinite(expected)
        )
        assert restored.valid_data_fraction[name] == pytest.approx(1 / 6)
    original = archive.read_bytes()
    with pytest.raises(FileExistsError):
        weather.main(args)
    assert archive.read_bytes() == original


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("timestamp", "timestamp disagrees"),
        ("projection", "native weather grid"),
        ("footprint", "AOI pixel count"),
        ("shift", "transform disagrees"),
        ("nodata", "inconsistent weather raster metadata"),
        ("outside", "outside AOI"),
        ("overflow", "float32 conversion"),
    ],
)
def test_invalid_products_do_not_publish(
    products: Path, case: str, message: str
) -> None:
    """Reject inconsistent headers, lost support or incorrect provenance."""
    path = products / "manifest.json"
    manifest = json.loads(path.read_bytes())
    if case == "timestamp":
        manifest["dates"][0]["timestamp_ms"] = 0
    elif case == "projection":
        manifest["source_projection"] = {}
    elif case == "footprint":
        manifest["download_grid"]["aoi_center_pixels"] = 1
    else:
        with rasterio.open(products / "2021-08-29.tif", "r+") as raster:
            if case == "shift":
                raster.transform = rasterio.Affine(0.1, 0, 75.1, 0, -0.1, 0.1)
            elif case == "nodata":
                raster.nodata = -1234
            else:
                values = raster.read()
                if case == "outside":
                    values[1, 0, 2] = 0
                else:
                    values[0, 0, 0] = 1e100
                raster.write(values)
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        weather.main(["--cache-dir", "out"])
    assert not Path("out").exists()


@pytest.mark.usefixtures("products")
def test_interrupted_cache_write(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove a partially written archive before publishing the directory."""

    def fail_write(stack: object, *, cache_dir: Path) -> None:
        cache_dir.mkdir()
        (cache_dir / "partial.npz").write_bytes(b"incomplete")
        raise OSError("interrupted")

    monkeypatch.setattr(weather, "write_observation_cache", fail_write)
    with pytest.raises(OSError, match="interrupted"):
        weather.main(["--cache-dir", "out"])
    assert not Path("out").exists()
    assert not list(Path(".").rglob("*.npz"))
