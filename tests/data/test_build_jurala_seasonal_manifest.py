"""Offline cache integrity tests with synthetic rasters and software-only metadata."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
season = pytest.importorskip("scripts.build_jurala_seasonal_manifest")


def _save(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data), encoding="utf-8")


@pytest.fixture
def cache(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Create independent timelines and two grids around a synthetic test rectangle."""
    # Keep the test root short enough for Windows and the full product filenames.
    monkeypatch.chdir(tmp_path_factory.mktemp("con03"))
    root = Path("data/cache/satellite-handoff")
    Path("config").mkdir()
    ring = [(500000, 0), (500040, 0), (500040, 40), (500000, 40), (500000, 0)]
    geometry = rasterio.warp.transform_geom(
        "EPSG:32643", "EPSG:4326", {"type": "Polygon", "coordinates": [ring]}
    )
    _save(season.AOI_PATH, geometry)
    for sensor, dates in (
        ("sentinel1", ["2021-09-01"]),
        ("sentinel2", ["2021-09-03", "2021-08-27"]),
        ("era5land", ["2021-08-27", "2021-08-29"]),
    ):
        weather = sensor == "era5land"
        folder = root / sensor
        products = folder if weather else folder / "products"
        products.mkdir(parents=True)
        grid = (
            {
                "crs": "EPSG:4326",
                "shape": [1, 2],
                "transform": [0.00018, 0, 75, 0, -0.00036, 0.00036],
            }
            if weather
            else {
                "crs": "EPSG:32643",
                "shape": [2, 2],
                "transform": [20, 0, 500000, 0, -20, 40],
            }
        )
        manifest = {
            "source": season.COLLECTIONS[sensor],
            "aoi": "config\\study_area.geojson",
            "period_start_inclusive": "2021-08-27",
            "period_end_exclusive": "2021-10-23",
            "target_crs": grid["crs"],
            "dates": [],
        }
        if weather:
            bands = ("synthetic_a", "synthetic_b")
            manifest.update(
                download_grid=grid,
                download_crs=grid["crs"],
                bands=[{"name": b} for b in bands],
            )
        elif sensor == "sentinel1":
            bands = season.S1_BANDS
            manifest.update(
                period=["2021-08-27", "2021-10-23"],
                scale_m=20,
                filter_choices={
                    "orbit_pass": "test",
                    "relative_orbit": 1,
                    "additional_speckle_filter": "none",
                },
            )
        else:
            bands = season.S2_BANDS
            manifest.update(
                bounds_projected=[500000, 0, 500040, 40], target_pixel_size_m=20
            )
        for day in dates:
            path = products / f"{day}.tif"
            data = np.ones((len(bands), *grid["shape"]), dtype=np.float32)
            if weather:
                data[0, 0, 0] = -9999
                if day == "2021-08-29":
                    data[1, 0, 1] = np.nan
            elif sensor == "sentinel2":
                data[-1, 0, 0] = 0
                if day == "2021-09-03":
                    data[-1] = 0
            with rasterio.open(
                path,
                "w",
                driver="GTiff",
                height=data.shape[1],
                width=data.shape[2],
                count=len(bands),
                dtype="float32",
                nodata=-9999,
                crs=grid["crs"],
                transform=rasterio.Affine(*grid["transform"]),
            ) as ds:
                ds.descriptions = bands
                ds.write(data)
            entry = {"date": day}
            if weather:
                stamp = datetime.fromisoformat(day).replace(tzinfo=timezone.utc)
                entry.update(timestamp_ms=int(stamp.timestamp() * 1000), path=str(path))
            elif sensor == "sentinel1":
                entry.update(product=str(path), grid=grid)
            manifest["dates"].append(entry)
        _save(folder / "manifest.json", manifest)
    return root


def test_full_inventory_and_read_only_run(
    cache: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Distinguish missing days, unusable observations and the full AOI footprint."""
    assert season.main(["--check-only"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["output"] is None and not season.OUTPUT_PATH.exists()
    assert report["S2_zero_valid_dates"] == ["2021-09-03"]
    assert report["ERA5_zero_valid_dates"] == ["2021-08-29"]
    assert len(report["ERA5_missing_daily_dates"]) == 55
    assert report["ERA5_missing_daily_dates"][0] == "2021-08-28"
    assert report["ERA5_missing_daily_dates"][-1] == "2021-10-22"
    assert season.main([]) == 0
    result = json.loads(season.OUTPUT_PATH.read_bytes())
    optical, radar, weather = result["sources"]
    assert optical["timestamps"] == ["2021-08-27", "2021-09-03"]
    assert (
        optical["quality_mask"]["coverage"]["summary"]["valid_fraction_mean"] == 0.375
    )
    assert radar["relative_orbit"] == 1
    assert radar["coverage"]["dates"][0]["valid_pixels"] == 4
    assert weather["aoi_center_pixel_count"] == 2
    first, second = weather["coverage"]["dates"]
    assert first["valid_fraction"] == 0.5
    assert first["valid_pixels_by_variable"] == {"synthetic_a": 1, "synthetic_b": 2}
    assert second["valid_pixels"] == 0
    assert second["valid_pixels_by_variable"] == {"synthetic_a": 1, "synthetic_b": 1}
    assert result["grid_decisions"]["weather_reprojection_to_satellite_grid"] is False


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("shift", "bounds"),
        ("crs", "CRS"),
        ("order", "band order"),
        ("date_tag", "date tag"),
        ("nonbinary", "non-binary"),
        ("missing_value", "valid flag"),
        ("missing_file", "missing products"),
        ("extra_file", "undeclared products"),
    ],
)
def test_bad_second_product_leaves_previous_inventory_intact(
    cache: Path, case: str, message: str
) -> None:
    """A valid first date cannot mask a later corrupted product or stale file."""
    path = cache / "sentinel2/products/2021-09-03.tif"
    season.OUTPUT_PATH.write_bytes(b"previous inventory")
    if case == "missing_file":
        path.rename(path.with_suffix(".missing"))
    elif case == "extra_file":
        (path.parent / "2021-08-30.tif").touch()
    else:
        with rasterio.open(path, "r+") as ds:
            if case == "shift":
                ds.transform = rasterio.Affine(20, 0, 500020, 0, -20, 40)
            elif case == "crs":
                ds.crs = "EPSG:32644"
            elif case == "order":
                ds.descriptions = ds.descriptions[::-1]
            elif case == "date_tag":
                ds.update_tags(acquisition_date="2021-08-27")
            else:
                data = ds.read()
                data[-1, 0, 0] = 2 if case == "nonbinary" else 1
                data[0, 0, 0] = -9999
                ds.write(data)
    with pytest.raises(ValueError, match=message):
        season.main([])
    assert season.OUTPUT_PATH.read_bytes() == b"previous inventory"


@pytest.mark.parametrize(
    "case", ["duplicate", "outside", "timestamp", "collection", "aoi", "period", "path"]
)
def test_inconsistent_source_metadata(cache: Path, case: str) -> None:
    """Reject source declarations that would mislabel the cached inputs."""
    path = cache / "era5land/manifest.json"
    doc = json.loads(path.read_bytes())
    if case == "duplicate":
        doc["dates"].append(doc["dates"][0])
    elif case == "outside":
        doc["dates"][0]["date"] = "2021-10-23"
    elif case == "timestamp":
        doc["dates"][0]["timestamp_ms"] += 86400000
    elif case == "collection":
        doc["source"] = "wrong"
    elif case == "aoi":
        doc["aoi"] = "wrong.geojson"
    elif case == "period":
        doc["period_end_exclusive"] = "2021-10-24"
    else:
        doc["dates"][0]["path"] = "other.tif"
    _save(path, doc)
    with pytest.raises(ValueError, match="era5land"):
        season.main(["--check-only"])


def test_satellite_registration_mismatch(cache: Path) -> None:
    """Two individually consistent synthetic grids cannot imply co-registration."""
    path = cache / "sentinel1/manifest.json"
    doc = json.loads(path.read_bytes())
    grid = doc["dates"][0]["grid"]
    grid["transform"][2] += 1
    with rasterio.open(doc["dates"][0]["product"], "r+") as ds:
        ds.transform = rasterio.Affine(*grid["transform"])
    _save(path, doc)
    with pytest.raises(ValueError, match="grids do not match"):
        season.main(["--check-only"])
