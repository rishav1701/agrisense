"""Software checks for the raw weather export using synthetic provider rows."""

import unittest
from datetime import date, datetime, timezone
from unittest.mock import MagicMock

from scripts.acquire_era5land_daily_aoi import (
    BAND_UNITS,
    COLLECTION,
    prepare_daily_cache,
)

# Software-test geometry only. No part of this test queries a live collection.
TEST_AOI = {
    "type": "Polygon",
    "coordinates": [[[1, 1], [2, 1], [2, 2], [1, 1]]],
}


class ERA5LandAcquisitionTests(unittest.TestCase):
    """Verify acquisition behavior with test-only Earth Engine responses."""

    def test_cache_records_native_grid_and_unmodified_source_values(self) -> None:
        """Pass the projection to Earth Engine and preserve missing and negative data."""
        ee = MagicMock()
        source = ee.ImageCollection.return_value
        collection = (
            source.filterDate.return_value.filterBounds.return_value.select.return_value
        )
        collection.size.return_value.getInfo.return_value = 1
        projection = {"crs": "EPSG:4326", "transform": [0.1, 0, 0, 0, -0.1, 0]}
        collection.first.return_value.projection.return_value.getInfo.return_value = (
            projection
        )
        when = datetime(2021, 8, 27, tzinfo=timezone.utc).timestamp() * 1000
        row = ["test-only", 1.5, 1.5, when, 291, 301, None, 99_000, 2, 1, 400, -0.00001]
        collection.getRegion.return_value.getInfo.return_value = [
            ["id", "longitude", "latitude", "time", *BAND_UNITS],
            row,
        ]

        output = prepare_daily_cache(ee, TEST_AOI, date(2021, 8, 27), date(2021, 8, 29))

        ee.ImageCollection.assert_called_once_with(COLLECTION)
        source.filterDate.assert_called_once_with("2021-08-27", "2021-08-29")
        collection.getRegion.assert_called_once_with(
            geometry=ee.Geometry.return_value.bounds.return_value,
            crs="EPSG:4326",
            crsTransform=projection["transform"],
        )
        assert output["native_projection"] == projection
        assert output["rows"] == [row]
        assert output["image_dates_without_rows_utc"] == ["2021-08-28"]
        assert output["null_cells_by_band"]["dewpoint_temperature_2m"] == 1
        assert output["negative_cells_by_flow_band"]["total_precipitation_sum"] == 1

    def test_cache_stops_when_source_has_no_images(self) -> None:
        """Fail the acquisition explicitly when the provider has no images."""
        ee = MagicMock()
        source = ee.ImageCollection.return_value
        collection = (
            source.filterDate.return_value.filterBounds.return_value.select.return_value
        )
        collection.size.return_value.getInfo.return_value = 0
        with self.assertRaisesRegex(ValueError, "No ERA5-Land daily images"):
            prepare_daily_cache(ee, TEST_AOI, date(2021, 8, 27), date(2021, 8, 29))
        collection.getRegion.assert_not_called()
