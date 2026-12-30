"""Rebuild provisional Jurala Sentinel-2 daily products from cached quadrants.

Run after scripts.acquire_jurala_s2_stack. This offline step uses the source
NDVI, EVI and validity bands as downloaded. It does not resample, fill gaps,
change cloud screening, or establish the suitability of the provisional grid.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.windows import Window

from src.data.sentinel_stac_assets import load_aoi_geometry

ROOT = Path("data/cache/satellite-handoff/sentinel2")
AOI = Path("config/study_area.geojson")
BANDS = ("NDVI", "EVI", "valid_observation_mask")
NODATA = -9999.0


def _grid(manifest: dict[str, Any]) -> tuple[rasterio.Affine, dict[str, Window]]:
    """Recover the producer's snapped grid and south-west rounded split."""
    scale = manifest["target_pixel_size_m"]
    if (
        manifest["source"] != "COPERNICUS/S2_SR_HARMONIZED"
        or manifest["target_crs"] != "EPSG:32643"
        or scale != 20
    ):
        raise ValueError("Unexpected Jurala Sentinel-2 source or grid")
    left, bottom, right, top = manifest["bounds_projected"]
    if any(coordinate % scale for coordinate in (left, bottom, right, top)):
        raise ValueError("Projected bounds must be snapped to the pixel grid")
    width, height = int((right - left) / scale), int((top - bottom) / scale)
    if min(width, height) < 2:
        raise ValueError("Projected bounds must contain four nonempty quadrants")
    # The downloader rounds both midpoint coordinates down. Row zero is north.
    west, south = width // 2, height // 2
    east, north = width - west, height - south
    transform = rasterio.Affine(scale, 0, left, 0, -scale, top)
    return transform, {
        "NW": Window(0, 0, west, north),
        "NE": Window(west, 0, east, north),
        "SW": Window(0, north, west, south),
        "SE": Window(west, north, east, south),
    }


def _read_tile(
    path: Path, crs: str, transform: rasterio.Affine, inside: np.ndarray
) -> np.ndarray:
    """Check registration and distinguish invalid AOI cells from exterior nodata."""
    with rasterio.open(path) as tile:
        if tile.crs != crs or tile.transform != transform or tile.shape != inside.shape:
            raise ValueError(f"Unexpected quadrant grid: {path}")
        if tile.count != 3 or tile.descriptions not in (
            (None, None, None),
            ("NDVI", "EVI", "valid"),
            BANDS,
        ):
            raise ValueError(f"Unexpected NDVI/EVI/validity bands: {path}")
        data = tile.read(masked=True, out_dtype="float32").filled(np.nan)
    flags = data[2]
    if np.any(np.isfinite(flags) & (flags != 0) & (flags != 1)):
        raise ValueError(f"Unexpected validity flag: {path}")
    valid = inside & (flags == 1) & np.isfinite(data[:2]).all(axis=0)
    data[:2, ~valid] = NODATA
    flags[:] = valid
    flags[~inside] = NODATA
    return data


def _acquisition_dates(
    root: Path, manifest: dict[str, Any], windows: dict[str, Window]
) -> list[date]:
    """Check manifest dates and all four local file references before writing."""
    start = date.fromisoformat(manifest["period_start_inclusive"])
    end = date.fromisoformat(manifest["period_end_exclusive"])
    dates = set()
    for record in manifest["dates"]:
        day = date.fromisoformat(record["date"])
        if day in dates or not start <= day < end:
            raise ValueError(f"Duplicate or out-of-period acquisition: {day}")
        dates.add(day)
        files = record["files"]
        if len(files) != 4 or {item["tile"] for item in files} != set(windows):
            raise ValueError(f"Expected four distinct quadrants for {day}")
        for item in files:
            # Manifests may have been written on Windows. Resolve only local tiles.
            recorded = PurePosixPath(item["path"].replace("\\", "/"))
            name = f"{item['tile']}.tif"
            if recorded.parts[-2:] != (day.isoformat(), name):
                raise ValueError(f"Tile path and acquisition disagree: {recorded}")
            tile = root / day.isoformat() / name
            if not tile.is_file():
                raise FileNotFoundError(tile)
    if not dates:
        raise ValueError("No declared Sentinel-2 acquisition dates")
    return sorted(dates)


def build_products(root: Path, aoi_path: Path, output_dir: Path) -> list[Path]:
    """Assemble the exact acquisition dates listed in a local Sentinel-2 manifest.

    Args:
        root: Acquisition directory with manifest.json and dated tile folders.
        aoi_path: Pilot boundary in EPSG:4326.
        output_dir: Destination without existing GeoTIFF products.

    Returns:
        Paths of the completed three-band GeoTIFFs in chronological order.

    Raises:
        ValueError: If the grid, dates, tile declarations or boundary are inconsistent.
        FileNotFoundError: If a declared tile or input document is missing.
        FileExistsError: If the destination already contains GeoTIFFs.
    """
    raw_manifest = (root / "manifest.json").read_bytes()
    manifest = json.loads(raw_manifest)
    if PurePosixPath(manifest["aoi"].replace("\\", "/")).name != aoi_path.name:
        raise ValueError("Boundary file does not match the acquisition manifest")
    transform, windows = _grid(manifest)
    crs = manifest["target_crs"]
    dates = _acquisition_dates(root, manifest, windows)
    products = [output_dir / f"{day}.tif" for day in dates]
    if any(output_dir.glob("*.tif")):
        raise FileExistsError(
            f"Choose a directory without existing GeoTIFFs: {output_dir}"
        )

    height = windows["NW"].height + windows["SW"].height
    width = windows["NW"].width + windows["NE"].width
    geometry = load_aoi_geometry(aoi_path)
    boundary = transform_geom("EPSG:4326", crs, geometry)
    manifest_digest = hashlib.sha256(raw_manifest).hexdigest()
    geometry_digest = hashlib.sha256(
        json.dumps(geometry, sort_keys=True).encode()
    ).hexdigest()
    inside = geometry_mask(
        [boundary],
        out_shape=(height, width),
        transform=transform,
        invert=True,
        all_touched=False,
    )
    if not inside.any():
        raise ValueError("No Sentinel-2 pixel centers inside the AOI")

    output_dir.mkdir(parents=True, exist_ok=True)
    # Stage the complete run before publishing any dates. A bad tile late in
    # the season must not leave an apparently usable partial set of products.
    with TemporaryDirectory(dir=output_dir) as temporary:
        for product in products:
            with rasterio.open(
                Path(temporary) / product.name,
                "w",
                driver="GTiff",
                width=width,
                height=height,
                count=3,
                dtype="float32",
                nodata=NODATA,
                crs=crs,
                transform=transform,
                tiled=True,
                compress="deflate",
                predictor=3,
            ) as dst:
                dst.descriptions = BANDS
                dst.update_tags(
                    source=manifest["source"],
                    acquisition_date=product.stem,
                    source_manifest="manifest.json",
                    manifest_sha256=manifest_digest,
                    aoi_geometry_sha256=geometry_digest,
                    mask_rule="AOI pixel center, source flag 1 and finite NDVI/EVI",
                )
                for name, window in windows.items():
                    path = root / product.stem / f"{name}.tif"
                    tile = _read_tile(
                        path,
                        crs,
                        dst.window_transform(window),
                        inside[window.toslices()],
                    )
                    dst.write(tile, window=window)
        for product in products:
            (Path(temporary) / product.name).rename(product)
    return products


def main() -> int:
    """Build offline products without overwriting an existing cache."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "products",
        help="Use a separate directory for a verification run.",
    )
    args = parser.parse_args()
    products = build_products(ROOT, AOI, args.output_dir)
    print(f"Built {len(products)} provisional Sentinel-2 products in {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
