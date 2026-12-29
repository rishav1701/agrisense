"""Synthetic software tests for Sentinel-1 mosaics. No live acquisition or field data."""

from pathlib import Path

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
s1 = pytest.importorskip("scripts.acquire_jurala_s1_stack")


def _boundary(left: int, right: int) -> dict[str, object]:
    """Create a synthetic GeoJSON boundary from the test grid's projected edges."""
    ring = [(left, 960), (right, 960), (right, 1000), (left, 1000), (left, 960)]
    return rasterio.warp.transform_geom(
        s1.TARGET_CRS, "EPSG:4326", {"type": "Polygon", "coordinates": [ring]}
    )


def _tile(
    path: Path, left: int, *, crs: str | None = s1.TARGET_CRS, count: int = 4
) -> np.ndarray:
    """Write a two-by-two synthetic tile with independent observation flags."""
    data = np.arange(16, dtype=np.float32).reshape(4, 2, 2)
    data[3] = [[1, 1], [0, 1]]
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        width=2,
        height=2,
        count=count,
        dtype="float32",
        crs=crs,
        transform=rasterio.Affine(20, 0, left, 0, -20, 1000),
    ) as tile:
        tile.write(data[:count])
    return data


def test_projected_mosaic_spans_tile_seam_and_matches_cache(tmp_path: Path) -> None:
    """Keep the middle two columns of four, including one invalid observation."""
    west, east = tmp_path / "west.tif", tmp_path / "east.tif"
    output = tmp_path / "out.tif"
    left = _tile(west, 500000)
    right = _tile(east, 500040)
    aoi = _boundary(500020, 500060)
    grid = s1._mosaic_tiles([east, west], output, aoi)

    assert grid == s1._cached_grid(output, aoi)
    assert grid["crs"] == s1.TARGET_CRS
    assert grid["shape"] == [2, 4]
    assert grid["transform"] == [20, 0, 500000, 0, -20, 1000]
    assert grid["aoi_center_pixels"] == 4
    assert grid["valid_pixels"] == 3
    with rasterio.open(output) as product:
        assert product.descriptions == s1.BANDS
        assert product.nodata == -9999
        actual = product.read()
    np.testing.assert_array_equal(actual[:, :, 1], left[:, :, 1])
    np.testing.assert_array_equal(actual[:, :, 2], right[:, :, 0])
    assert np.all(actual[:, :, [0, 3]] == -9999)


def test_empty_intersection_preserves_previous_product(tmp_path: Path) -> None:
    """A disjoint AOI must fail before creating or replacing any product."""
    tile, output = tmp_path / "tile.tif", tmp_path / "out.tif"
    _tile(tile, 500000)
    _tile(output, 500000)
    original = output.read_bytes()
    disjoint = _boundary(500100, 500140)
    with pytest.raises(ValueError, match="pixel centers"):
        s1._mosaic_tiles([tile], output, disjoint)
    with pytest.raises(ValueError, match="pixel centers"):
        s1._cached_grid(output, disjoint)
    assert output.read_bytes() == original
    assert set(tmp_path.iterdir()) == {tile, output}


def test_no_valid_observations_preserves_footprint(tmp_path: Path) -> None:
    """An empty quality mask is different from a disjoint AOI."""
    tile, output = tmp_path / "tile.tif", tmp_path / "out.tif"
    _tile(tile, 500000)
    with rasterio.open(tile, "r+") as dataset:
        dataset.write(np.array([[0, np.nan], [-9999, np.inf]], dtype=np.float32), 4)
    aoi = _boundary(500000, 500040)
    grid = s1._mosaic_tiles([tile], output, aoi)
    assert grid["aoi_center_pixels"] == 4
    assert grid["valid_pixels"] == 0
    assert grid == s1._cached_grid(output, aoi)


def test_cached_grid_excludes_outside_and_nodata_flags(tmp_path: Path) -> None:
    """Only finite, unmasked positive flags inside the footprint may contribute."""
    tile = tmp_path / "tile.tif"
    _tile(tile, 500000)
    with rasterio.open(tile, "r+") as dataset:
        dataset.nodata = 255
        dataset.write(np.array([[1, 255], [1, 1]], dtype=np.float32), 4)
    grid = s1._cached_grid(tile, _boundary(500020, 500040))
    assert grid["aoi_center_pixels"] == 2
    assert grid["valid_pixels"] == 1


def test_rejects_missing_or_mixed_crs_and_incomplete_tiles(tmp_path: Path) -> None:
    """Fail on ambiguous grids and missing quality bands before writing."""
    tile, other, output = (
        tmp_path / "one.tif",
        tmp_path / "two.tif",
        tmp_path / "out.tif",
    )
    aoi = _boundary(500000, 500040)
    _tile(tile, 500000)
    with pytest.raises(ValueError, match="At least one"):
        s1._mosaic_tiles([], output, aoi)
    _tile(other, 500040, crs=None)
    with pytest.raises(ValueError, match="CRS"):
        s1._mosaic_tiles([other], output, aoi)
    with pytest.raises(ValueError, match="CRS"):
        s1._cached_grid(other, aoi)
    _tile(other, 500040, crs="EPSG:32644")
    with pytest.raises(ValueError, match="CRS"):
        s1._mosaic_tiles([tile, other], output, aoi)
    _tile(other, 500040, count=3)
    with pytest.raises(ValueError, match="four bands"):
        s1._mosaic_tiles([other], output, aoi)
    with pytest.raises(ValueError, match="four Sentinel-1 bands"):
        s1._cached_grid(other, aoi)
    assert not output.exists()
