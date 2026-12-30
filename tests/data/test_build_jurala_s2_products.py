"""Synthetic software tests for offline Sentinel-2 reconstruction."""

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
builder = pytest.importorskip("scripts.build_jurala_s2_products")


def _write_boundary(root: Path, left: int = 500020) -> Path:
    """Select the two eastern columns of a synthetic three-column grid."""
    ring = [(left, 940), (left + 40, 940), (left + 40, 1000), (left, 1000), (left, 940)]
    geometry = rasterio.warp.transform_geom(
        "EPSG:32643", "EPSG:4326", {"type": "Polygon", "coordinates": [ring]}
    )
    path = root / "aoi.geojson"
    path.write_text(json.dumps(geometry), encoding="utf-8")
    return path


def _write_manifest(root: Path, manifest: dict[str, Any]) -> None:
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


@pytest.fixture
def acquisition(tmp_path: Path) -> dict[str, Any]:
    """Create synthetic odd-sized quadrants in reverse date order without GEE."""
    manifest = {
        "source": "COPERNICUS/S2_SR_HARMONIZED",
        "aoi": "config\\aoi.geojson",
        "target_crs": "EPSG:32643",
        "target_pixel_size_m": 20,
        "bounds_projected": [500000, 940, 500060, 1000],
        "period_start_inclusive": "2021-08-27",
        "period_end_exclusive": "2021-10-23",
        "dates": [],
    }
    for day in ("2021-10-22", "2021-08-27"):
        folder = tmp_path / day
        folder.mkdir()
        records = []
        for name, x, y, width, height in (
            ("SE", 500020, 960, 2, 1),
            ("NW", 500000, 1000, 1, 2),
            ("NE", 500020, 1000, 2, 2),
            ("SW", 500000, 960, 1, 1),
        ):
            path = folder / f"{name}.tif"
            data = np.ones((3, height, width), dtype=np.float64)
            data[0] = 0 if name == "NE" else 0.5
            data[1] = -0.25
            if day == "2021-10-22":
                data[2] = 0
            elif name == "NE":
                data[2, 0, 0] = 0
                data[1, 1, 1] = np.nan
            with rasterio.open(
                path,
                "w",
                driver="GTiff",
                width=width,
                height=height,
                transform=rasterio.Affine(20, 0, x, 0, -20, y),
                crs="EPSG:32643",
                count=3,
                dtype="float64",
            ) as tile:
                tile.write(data)
            records.append({"tile": name, "path": f"cache\\{day}\\{name}.tif"})
        manifest["dates"].append({"date": day, "files": records})
    _write_manifest(tmp_path, manifest)
    _write_boundary(tmp_path)
    return manifest


def _build(root: Path) -> list[Path]:
    return builder.build_products(root, root / "aoi.geojson", root / "products")


@pytest.mark.usefixtures("acquisition")
def test_masks_grid_and_zero_coverage_date(tmp_path: Path) -> None:
    """Preserve valid zeros, an empty date and the AOI denominator across seams."""
    first, last = _build(tmp_path)
    assert [first.stem, last.stem] == ["2021-08-27", "2021-10-22"]
    with rasterio.open(first) as ds:
        assert ds.descriptions == ("NDVI", "EVI", "valid_observation_mask")
        assert ds.nodata == -9999 and ds.dtypes == ("float32",) * 3
        assert ds.crs.to_epsg() == 32643
        assert ds.transform == rasterio.Affine(20, 0, 500000, 0, -20, 1000)
        assert ds.tags()["acquisition_date"] == first.stem
        assert (
            ds.tags()["manifest_sha256"]
            == hashlib.sha256((tmp_path / "manifest.json").read_bytes()).hexdigest()
        )
        ndvi, evi, flags = ds.read()
    np.testing.assert_array_equal(flags, [[-9999, 0, 1], [-9999, 1, 0], [-9999, 1, 1]])
    assert np.all(ndvi[flags != 1] == -9999)
    assert np.all(evi[flags != 1] == -9999)
    np.testing.assert_array_equal(ndvi[flags == 1], [0, 0, 0.5, 0.5])
    np.testing.assert_array_equal(evi[flags == 1], [-0.25] * 4)
    with rasterio.open(last) as ds:
        assert np.all(ds.read([1, 2]) == -9999)
        np.testing.assert_array_equal(ds.read(3), [[-9999, 0, 0]] * 3)
    original = first.read_bytes()
    with pytest.raises(FileExistsError):
        _build(tmp_path)
    assert first.read_bytes() == original


@pytest.mark.parametrize(
    "error", ["missing", "duplicate", "path", "period", "bounds", "aoi"]
)
def test_inconsistent_manifest_is_rejected(
    tmp_path: Path, acquisition: dict[str, Any], error: str
) -> None:
    """Do not substitute another date or silently merge incomplete inputs."""
    dates = acquisition["dates"]
    if error == "aoi":
        acquisition["aoi"] = "different.geojson"
    elif error == "missing":
        dates[0]["files"].pop()
    elif error == "duplicate":
        dates.append(dates[0])
    elif error == "path":
        dates[0]["files"][0]["path"] = "2021-08-27/SE.tif"
    elif error == "period":
        acquisition["period_end_exclusive"] = "2021-10-22"
    else:
        acquisition["bounds_projected"][0] += 1
    _write_manifest(tmp_path, acquisition)
    with pytest.raises(ValueError):
        _build(tmp_path)
    assert not (tmp_path / "products").exists()


@pytest.mark.usefixtures("acquisition")
@pytest.mark.parametrize("error", ["shift", "crs", "flag", "disjoint", "absent"])
def test_bad_tile_or_boundary_does_not_publish_partial_results(
    tmp_path: Path, error: str
) -> None:
    """A bad second date must not expose even the first date as a finished run."""
    tile = tmp_path / "2021-10-22" / "SE.tif"
    if error == "disjoint":
        _write_boundary(tmp_path, 501000)
    elif error == "absent":
        tile.rename(tile.with_suffix(".absent"))
    else:
        with rasterio.open(tile, "r+") as ds:
            if error == "shift":
                ds.transform = rasterio.Affine(20, 0, 500030, 0, -20, 960)
            elif error == "crs":
                ds.crs = "EPSG:32644"
            else:
                ds.write(np.array([[2.0, 1.0]]), 3)
    with pytest.raises(FileNotFoundError if error == "absent" else ValueError):
        _build(tmp_path)
    assert not list((tmp_path / "products").glob("*"))
