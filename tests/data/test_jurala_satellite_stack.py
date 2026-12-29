"""Synthetic software checks for windowed satellite assembly and cache publication."""

import json
from pathlib import Path

import numpy as np
import pytest

from src.data.cache import read_observation_cache

rasterio = pytest.importorskip("rasterio")
builder = pytest.importorskip("scripts.build_jurala_satellite_stack")


@pytest.fixture
def products(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Make small, irregular synthetic time series on one five-by-three grid."""
    monkeypatch.chdir(tmp_path_factory.mktemp("win"))
    root = builder.season.CACHE_ROOT
    Path("config").mkdir()
    ring = [(500000, 0), (500100, 0), (500100, 60), (500000, 60), (500000, 0)]
    geometry = rasterio.warp.transform_geom(
        "EPSG:32643", "EPSG:4326", {"type": "Polygon", "coordinates": [ring]}
    )
    builder.season.AOI_PATH.write_text(json.dumps(geometry), encoding="utf-8")
    grid = {
        "crs": "EPSG:32643",
        "shape": [3, 5],
        "transform": [20, 0, 500000, 0, -20, 60],
    }
    for sensor, dates in (
        ("sentinel1", ["2021-09-02"]),
        ("sentinel2", ["2021-09-05", "2021-08-27"]),
    ):
        folder = root / sensor
        (folder / "products").mkdir(parents=True)
        manifest = {
            "aoi": "config/study_area.geojson",
            "source": builder.season.COLLECTIONS[sensor],
            "target_crs": grid["crs"],
            "dates": [],
        }
        if sensor == "sentinel1":
            bands = builder.season.S1_BANDS
            manifest.update(
                period=["2021-08-27", "2021-10-23"],
                scale_m=20,
                filter_choices={"orbit_pass": "synthetic"},
            )
        else:
            bands = builder.season.S2_BANDS
            manifest.update(
                period_start_inclusive="2021-08-27",
                period_end_exclusive="2021-10-23",
                target_pixel_size_m=20,
                bounds_projected=[500000, 0, 500100, 60],
                reflectance_scale=0.0001,
                scl_excluded_classes=[1],
            )
        for day in dates:
            path = folder / "products" / f"{day}.tif"
            values = np.ones((len(bands), 3, 5), dtype="float32")
            values[0] = np.arange(15).reshape(3, 5)
            if day == "2021-09-05":
                values[-1] = 0
            elif sensor == "sentinel2":
                values[-1, 1, 1] = 0
            else:
                values[:, 0, 0] = -9999
            with rasterio.open(
                path,
                "w",
                driver="GTiff",
                width=5,
                height=3,
                crs=grid["crs"],
                transform=rasterio.Affine(*grid["transform"]),
                count=len(bands),
                dtype="float32",
                nodata=-9999,
            ) as dst:
                dst.descriptions = bands
                dst.write(values)
            manifest["dates"].append({"date": day, "product": str(path), "grid": grid})
        (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root


@pytest.mark.usefixtures("products")
def test_windows_reconstruct_full_stack_without_losing_dates() -> None:
    """Reassemble partial edge windows and compare every value and mask."""
    [(_, full)] = builder.iter_satellite_windows(8)
    pieces = list(builder.iter_satellite_windows(2))
    assert len(pieces) == 6
    assert len({stack.manifest.stack_id for _, stack in pieces}) == 6
    last = pieces[-1][1].manifest
    assert last.grid_shape == (1, 1)
    assert last.grid_transform == (20, 0, 500080, 0, -20, 20)
    assert last.analysis_crs == "EPSG:32643"
    assert full.variables["NDVI"].shape == (2, 3, 5)
    assert full.variables["VV_dB"].shape == (1, 3, 5)
    assert full.variables["NDVI"][0, 0, 0] == 0
    assert np.isnan(full.variables["VV_dB"][0, 0, 0])
    assert np.isnan(full.variables["NDVI"][0, 1, 1])
    assert full.variables["VV_dB"][0, 1, 1] == 6
    assert not full.validity_masks["EVI"][1].any()
    assert full.valid_data_fraction["EVI"] == pytest.approx(14 / 30)
    assert full.valid_data_fraction["VV_dB"] == pytest.approx(14 / 15)
    for name, data in full.variables.items():
        reconstructed = np.empty_like(data)
        coverage = np.zeros(data.shape[1:], dtype=int)
        for window, stack in pieces:
            rows, cols = window.toslices()
            reconstructed[:, rows, cols] = stack.variables[name]
            coverage[rows, cols] += 1
        assert np.all(coverage == 1)
        np.testing.assert_array_equal(reconstructed, data)
        np.testing.assert_array_equal(
            np.isfinite(reconstructed), full.validity_masks[name]
        )


@pytest.mark.usefixtures("products")
def test_cache_round_trip_and_read_only_summary(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Check independent time axes, units, cache IDs and no-overwrite behavior."""
    assert builder.main(["--window-size", "2"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["grid_shape"] == [3, 5]
    assert summary["timestamps"] == {
        "sentinel1": ["2021-09-02"],
        "sentinel2": ["2021-08-27", "2021-09-05"],
    }
    assert summary["valid_pixels_by_date"]["NDVI"] == [14, 0]
    assert summary["valid_pixels_by_date"]["VH_VV_linear_ratio"] == [14]
    assert not list(Path(".").rglob("*.npz"))
    args = ["--cache-dir", "out", "--window-size", "2"]
    assert builder.main(args) == 0
    index = json.loads(Path("out/index.json").read_bytes())
    entries = index.pop("products")
    assert index == summary
    assert len(entries) == 6
    for item, (_, stack) in zip(
        entries, builder.iter_satellite_windows(2), strict=True
    ):
        assert (Path("out") / item["file"]).is_file()
        restored = read_observation_cache(item["stack_id"], cache_dir="out")
        assert restored.manifest == stack.manifest
        units = {band.name: band.units for band in restored.manifest.variables}
        assert units["VH_dB"] == "dB" and units["VH_VV_linear_ratio"] == "unitless"
        for name in stack.variables:
            np.testing.assert_array_equal(
                restored.variables[name], stack.variables[name]
            )
            np.testing.assert_array_equal(
                restored.validity_masks[name], stack.validity_masks[name]
            )
    with pytest.raises(FileExistsError):
        builder.main(args)


@pytest.mark.parametrize("size", [0, -1, 1.5, True])
def test_invalid_size_rejected_before_cache_access(size: int | float) -> None:
    """Require a positive integral window size."""
    with pytest.raises(ValueError, match="window_size"):
        next(builder.iter_satellite_windows(size))


def test_mismatched_sensor_grids_rejected(products: Path) -> None:
    """Reject a radar grid that matches its manifest but differs from optical."""
    radar = products / "sentinel1"
    manifest_path = radar / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    transform = manifest["dates"][0]["grid"]["transform"]
    transform[2] += 20
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with rasterio.open(radar / "products/2021-09-02.tif", "r+") as ds:
        ds.transform = rasterio.Affine(*transform)
    with pytest.raises(ValueError, match="inconsistent satellite registration"):
        next(builder.iter_satellite_windows(2))


@pytest.mark.parametrize("case", ["nonbinary", "missing", "shift", "outside"])
def test_rejected_product_leaves_no_partial_cache(products: Path, case: str) -> None:
    """A late invalid pixel must not publish earlier successful windows."""
    path = products / "sentinel2/products/2021-08-27.tif"
    if case == "outside":
        ring = [(500000, 0), (500080, 0), (500080, 60), (500000, 60), (500000, 0)]
        geometry = rasterio.warp.transform_geom(
            "EPSG:32643", "EPSG:4326", {"type": "Polygon", "coordinates": [ring]}
        )
        builder.season.AOI_PATH.write_text(json.dumps(geometry), encoding="utf-8")
    else:
        with rasterio.open(path, "r+") as ds:
            if case == "shift":
                ds.transform = rasterio.Affine(20, 0, 500020, 0, -20, 60)
            else:
                data = ds.read()
                if case == "missing":
                    data[0, -1, -1] = -9999
                else:
                    data[-1, -1, -1] = 2
                ds.write(data)
    with pytest.raises(
        ValueError, match="non-binary|missing satellite|bounds|outside AOI"
    ):
        builder.main(["--window-size", "2", "--cache-dir", "out"])
    assert not Path("out").exists()
    assert not list(Path(".").rglob("*.npz"))
