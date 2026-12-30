"""Synthetic integration checks for the provisional Jurala observation handoff."""

import json
from pathlib import Path

import pytest

from src.data.cache import read_observation_cache

pytest.importorskip("rasterio")
prep = pytest.importorskip("scripts.prepare_jurala_handoff")
inventory_cache = pytest.importorskip(
    "tests.data.test_build_jurala_seasonal_manifest"
).cache


@pytest.fixture
def inputs(inventory_cache: Path) -> Path:
    """Extend the synthetic inventory fixture with weather provenance and units."""
    path = inventory_cache / "era5land/manifest.json"
    manifest = json.loads(path.read_bytes())
    manifest.update(
        source_projection={"crs": "EPSG:4326", "transform": [0.1, 0, 0, 0, -0.1, 0]},
        source_nominal_pixel_size_m=11132,
        timestamps="Synthetic daily UTC",
        aggregation="Synthetic aggregation",
        limitations=["Software test only"],
        citation="Synthetic weather fixture",
    )
    manifest["download_grid"].update(aoi_center_pixels=2, resampling="Synthetic")
    for band in manifest["bands"]:
        band["units"] = "test units"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return inventory_cache


def test_read_only_and_published_handoff(
    inputs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Prepare, publish and reload both components without merging their grids."""
    old = prep.season.OUTPUT_PATH
    old.write_text("prior inventory", encoding="utf-8")
    args = ["--window-size", "1"]
    assert prep.main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert not list(inputs.rglob("*.npz"))
    assert report["satellite_windows"] == 4
    assert report["satellite_shape"] == [2, 2]
    assert report["weather_shape"] == [1, 2]
    assert report["dates_by_source"] == {"sentinel1": 1, "sentinel2": 2, "era5land": 2}
    assert report["zero_valid_dates"] == {
        "sentinel1": [],
        "sentinel2": ["2021-09-03"],
        "era5land": ["2021-08-29"],
    }
    assert report["missing_weather_dates"][0] == "2021-08-28"
    assert len(report["missing_weather_dates"]) == 55
    args.extend(["--cache-dir", "out"])
    assert prep.main(args) == 0
    assert json.loads(Path("out/summary.json").read_bytes()) == report
    inventory = json.loads(Path("out/inventory.json").read_bytes())
    assert not inventory["grid_decisions"]["weather_reprojection_to_satellite_grid"]
    index = json.loads(Path("out/satellite/index.json").read_bytes())
    assert len(index["products"]) == 4
    for item in index["products"]:
        stack = read_observation_cache(item["stack_id"], cache_dir="out/satellite")
        assert stack.manifest.analysis_crs == "EPSG:32643"
        assert stack.variables["VV_dB"].shape == (1, 1, 1)
        assert stack.variables["EVI"].shape == (2, 1, 1)
    wx = read_observation_cache(report["weather_stack_id"], cache_dir="out/weather")
    assert wx.manifest.analysis_crs == "EPSG:4326"
    assert wx.variables["synthetic_a"].shape == (2, 1, 2)
    assert old.read_text(encoding="utf-8") == "prior inventory"
    with pytest.raises(FileExistsError):
        prep.main(args)


@pytest.mark.parametrize(
    ("field", "message"),
    [
        ("grid_shape", "satellite grid"),
        ("timestamps", "satellite dates"),
        ("source_by_variable", "source mapping"),
        ("valid_pixels_by_date", "satellite mask counts"),
        ("changed", "inputs changed"),
    ],
)
def test_late_mismatch_discards_staged_files(
    inputs: Path, monkeypatch: pytest.MonkeyPatch, field: str, message: str
) -> None:
    """Simulate a producer disagreement after satellite archives are written."""
    original = prep.satellite._assemble

    def inconsistent(size: int, output: Path) -> dict:
        result = original(size, output)
        if field == "changed":
            with (inputs / "sentinel1/manifest.json").open("a", encoding="utf-8") as f:
                f.write(" ")
        else:
            result[field] = {}
        return result

    monkeypatch.setattr(prep.satellite, "_assemble", inconsistent)
    with pytest.raises(ValueError, match=message):
        prep.main(["--cache-dir", "out"])
    assert not Path("out").exists()
    assert not list(Path(".").rglob("*.npz"))


@pytest.mark.usefixtures("inputs")
@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("dates", "weather dates"),
        ("units", "weather variables or units"),
        ("counts", "weather mask counts"),
        ("joint", "joint weather coverage"),
    ],
)
def test_weather_disagreement(case: str, message: str) -> None:
    """Check both the individual variables and the intersection of their masks."""
    stack = prep.weather.build_weather_stack()
    inventory = prep.season._build_manifest(
        prep.season.CACHE_ROOT, prep.load_aoi_geometry(prep.season.AOI_PATH)
    )
    source = inventory["sources"][2]
    if case == "dates":
        source["timestamps"].reverse()
    elif case == "units":
        source["variables"][0]["units"] = "different"
    elif case == "counts":
        source["coverage"]["dates"][0]["valid_pixels_by_variable"]["synthetic_a"] += 1
    else:
        source["coverage"]["dates"][0]["valid_pixels"] += 1
    with pytest.raises(ValueError, match=message):
        prep._check_weather(stack, source)


def test_bad_window_size_rejected_before_input_access() -> None:
    """Fail before starting a costly inventory scan."""
    with pytest.raises(ValueError, match="window size"):
        prep.main(["--window-size", "0"])
