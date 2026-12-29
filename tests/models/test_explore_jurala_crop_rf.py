"""Synthetic software tests for local input handling. No field data is used."""

import json
from pathlib import Path

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
pilot = pytest.importorskip("scripts.explore_jurala_crop_rf")


def test_review_attestation_required_before_input_access(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Do not implicitly attest to review of the label source."""
    with pytest.raises(SystemExit) as exc:
        pilot.main([])
    assert exc.value.code == 2
    assert "--labels-verified" in capsys.readouterr().err


def test_rejects_mismatched_label_window(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stop before sampling if synthetic label metadata disagrees with the pilot."""
    path = tmp_path / "synthetic.json"
    path.write_text('{"study_window": {}}', encoding="utf-8")
    monkeypatch.setattr(pilot, "LABEL_PATH", path)
    with pytest.raises(ValueError, match="study window"):
        pilot.main(["--labels-verified"])


def test_manifest_controls_product_selection(tmp_path: Path) -> None:
    """Ignore stale files, sort dates, and fail when a listed file is absent."""
    root = tmp_path / "products"
    root.mkdir()
    for day in ("2021-08-27", "2021-09-05", "2021-10-22", "2021-10-23"):
        (root / f"{day}.tif").touch()
    (tmp_path / "manifest.json").write_text(
        json.dumps({"dates": [{"date": "2021-10-22"}, {"date": "2021-08-27"}]}),
        encoding="utf-8",
    )
    assert pilot._season_products(root) == [
        root / "2021-08-27.tif",
        root / "2021-10-22.tif",
    ]
    with pytest.raises(FileNotFoundError, match="Missing declared"):
        pilot._season_products(tmp_path / "empty")


@pytest.mark.parametrize(
    "days", [[], ["2021-08-26"], ["2021-10-23"], ["2021-09-10"] * 2]
)
def test_rejects_invalid_manifest_dates(tmp_path: Path, days: list[str]) -> None:
    """Require unique acquisition dates inside the half-open study window."""
    (tmp_path / "manifest.json").write_text(
        json.dumps({"dates": [{"date": day} for day in days]}), encoding="utf-8"
    )
    with pytest.raises(ValueError):
        pilot._season_products(tmp_path / "products")


def _write_raster(
    path: Path,
    bands: tuple[str, ...],
    data: list[float],
    *,
    shift: int = 0,
    masked: bool = False,
) -> None:
    """Write one explicitly synthetic, two-pixel software fixture."""
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        crs="EPSG:32643",
        width=2,
        height=1,
        count=len(bands),
        transform=rasterio.Affine(20, 0, 500000 + shift, 0, -20, 1000),
        dtype="float32",
        nodata=-9999,
    ) as dst:
        dst.write(np.asarray(data, dtype=np.float32).reshape(len(bands), 1, 2))
        dst.descriptions = bands
        if masked:
            dst.write_mask(np.array([[255, 0]], dtype=np.uint8))


@pytest.mark.parametrize("masked", [False, True])
def test_feature_order_masks_and_grid_checks(tmp_path: Path, masked: bool) -> None:
    """Check a synthetic paired series with nodata or an external validity mask."""
    optical = ("NDVI", "EVI", "valid_observation_mask")
    radar = ("VV_dB", "VH_dB", "VH_VV_linear_ratio", "valid_observation_mask")
    first, last, sar = [tmp_path / name for name in ("a.tif", "b.tif", "c.tif")]
    _write_raster(
        first, optical, [1, 2 if masked else -9999, 4, 5, 1, 1], masked=masked
    )
    _write_raster(last, optical, [3, 2, 8, 4, 1, 0])
    _write_raster(sar, radar, [2, 3, 4, 5, 6, 7, 1, 1])
    xs, ys = pilot.transform("EPSG:32643", "EPSG:4326", [500010, 500030], [990, 990])
    rows = [{"longitude": x, "latitude": y} for x, y in zip(xs, ys, strict=True)]
    matrix, names, included = pilot._raster_features(rows, [first, last], [sar])
    assert included == [0]
    assert len(names) == 13
    np.testing.assert_array_equal(matrix, [[2, 3, 6, 8, 1, 3, 2, 2, 4, 6, 0, 0, 1]])
    _write_raster(sar, radar, [1] * 8, shift=10)
    with pytest.raises(ValueError, match="grid"):
        pilot._raster_features(rows, [first], [sar])
    _write_raster(sar, radar[::-1], [1] * 8)
    with pytest.raises(ValueError, match="band order"):
        pilot._raster_features(rows, [first], [sar])
