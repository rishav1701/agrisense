# Active Milestones and Remaining Work

> **Updated:** 2026-12-12

P1 and P2 are active. The immediate dependency for the real-data pilot is a reviewed observation stack for Jurala, Kharif 2021. See [project status](STATUS.md) for the count across all seven milestones.

## P1 — Foundation and contracts

- **In place:** Python dependency files and tooling configuration, shared schemas, test-only fixtures, source and label inventories, and browser/API and regional profile documentation.
- **Access evidence:** The 2026-11-28 probe retrieved collection metadata for Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated using the authorized Earth Engine project (`T-P1-DE-001`).
- **Environment repair (2026-12-11):** Installed the pinned development and science dependencies in the workspace's Python 3.11 `.venv`. The environment passes `pip check` and all 103 Python tests, and the API health and readiness routes return HTTP 200. Ruff and isort pass. The new weather files pass Black, which flags six pre-existing formatting differences elsewhere.
- **To close:** Verify Earth Engine access from the workspace CLI, address the six existing Black findings, confirm the documented setup and checks from a clean environment, and record Gate 1 acceptance.

## P2 — Module implementation

| Deliverable | In place | Next acceptance evidence |
| --- | --- | --- |
| Sentinel-2 (`T-P2-DE-002`) | Verified 80 raster assets in 20 tile-date products over seven dates. Two supplemental October 20 tiles are cached separately from the original scene-cloud screen. | Review the native SCL diagnostics and agree on cloud/shadow treatment, overlap handling, the analysis grid, resampling, and temporal coverage before accepting features. |
| Sentinel-1 (`T-P2-DE-003`) | 4 of 4 cataloged Sentinel-1 RTC VV/VH pairs passed local native-grid checks. | Review gamma0 RTC product limits, cadence, and alignment with optical observations before preparing features. |
| Satellite time series (`T-P2-DE-005`) | Generic assembler and software tests. | Use accepted optical and SAR inputs and verify actual alignment, source timestamps, observed coverage, native resolution, and provenance. |
| ERA5-Land and `CON-03` (`T-P2-DE-004`, `T-P2-DE-006`) | Native-grid daily source export command with synthetic software tests, plus the existing ET₀ kernel and assembly/cache software. | Authenticate locally and verify the raw Jurala export. Review data quality, native grid and time support before deriving weather inputs or assembling `CON-03`. [Export instructions](GEE_SETUP.md#jurala-weather-source-export) |
| Crop classification (`T-P2-SC-002`) | Random Forest adapter and source-backed labels accepted for limited feasibility. | Use the reviewed stack, supported classes, traceable label/feature mappings, and spatially isolated splits. Document per-class support and limits. |
| Phenology (`T-P2-SC-003`) | Utility for generic slope/peak candidates. | Calibrated crop-stage outputs require sourced local crop calendars and suitable observations. |
| API and dashboard (`T-P2-AP-002`, `T-P2-AP-003`) | Readiness API, AOI preview, local chart import, date filter, and CSV export. | Connect accepted producers and test map/analytics integration with provenance, units, quality states, and missing data. |

Stress validation, field water balance and irrigation advice (`T-P2-SC-004`, `T-P2-SC-005`), and canal summaries (`T-P2-AP-001`) require later scope and supporting evidence. Existing ETc code computes a calculation from supplied inputs. Closing the crop-mapping pilot follows `DEC-14`.

## Jurala source evidence — 2026-12-11

The existing source query interval is 2021-08-27 inclusive to 2021-10-22 exclusive. Outputs are local under `data/cache/`. The source audit uses the configured TGRAC polygon and counts native grid cells with centers inside it.

| Sentinel-2 UTC date | Joint B02/B04/B08 source-mask coverage on EPSG:32643 | Native 20 m SCL review |
| --- | ---: | --- |
| 2021-10-05 | 7,144,926 / 7,289,132 (98.02%) | 555,524 of 1,786,191 valid cells flagged in at least one tile |
| 2021-10-20 | 7,289,132 / 7,289,132 (100%) | 497,806 of 1,822,254 valid cells flagged in at least one tile |

The optical diagnostic unions the joint band masks only on congruent native grids. It leaves the EPSG:32644 tiles separate. The SCL diagnostic counts cells where at least one granule reports class 3, 8, 9, or 10. The granules can disagree in overlap areas. These counts guide quality review before selecting a cloud mask or merging tiles. The other five originally cached dates had 0.16%–9.14% source-mask coverage on EPSG:32643. [Earth Search source](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a) · [ESA SCL classes](https://sentinels.copernicus.eu/documents/247904/685211/Sentinel-2-Products-Specification-Document.pdf/fb1fc4dc-12ca-4674-8f78-b06efa871ab9#page=304)

The original and supplementary clips are in `data/cache/jurala_sentinel2_2021_pilot/` and `data/cache/jurala_sentinel2_2021_supplement/`. Their asset-level checks and native-grid counts are in `jurala_sentinel2_source_audit_with_supplement_2026-12-11.json`. The SCL overlap check is in `jurala_sentinel2_scl_screen_2026-12-11.json`.

Earth Search returned 206 items across 22 UTC dates. The catalog lists all four EPSG:32643 reference tiles on 22 of those dates. The date screen records tile availability. Per-date pixel quality still needs inspection. The catalog audit and the raster SHA-256 inventory are in `data/cache/jurala_sentinel2_catalog_date_screen_2026-12-11.json` and `data/cache/jurala_sentinel_asset_checksums_2026-12-11.json`.

### Sentinel-1 RTC

All four catalog matches are Sentinel-1A IW on descending relative orbit 165. The checks below count finite positive linear-power samples jointly valid in VV and VH on the source grid. They establish file and mask support for the technical samples. Review observation gaps and native-grid alignment before combining this series with the optical inputs.

| UTC acquisition date | Pass and relative orbit | Jointly valid, finite positive pixel centers / AOI pixel centers |
| --- | --- | ---: |
| 2021-08-29 | descending, 165 | 7,289,790 / 7,289,791 |
| 2021-09-10 | descending, 165 | 7,289,791 / 7,289,791 |
| 2021-09-22 | descending, 165 | 7,289,791 / 7,289,791 |
| 2021-10-16 | descending, 165 | 7,289,791 / 7,289,791 |

Read the source GeoTIFF windows and per-item manifests in `data/cache/jurala_sentinel1_2021_rtc/`. The folder's `source_screen.json` records checked assets and any acquisition failures. The RTC sample values are gamma0 in linear power. [Planetary Computer Sentinel-1 RTC collection](https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-1-rtc) · [RTC radiometry documentation](https://github.com/microsoft/ai4g-flood/blob/main/README.md)

### ERA5-Land

The 2026-12-12 Earth Engine probe stopped at authentication. The Python environment found neither a saved Earth Engine CLI credential nor Google Cloud application default credentials for this Windows profile. The weather command is software-verified. After the reported terminal sign-in, a fresh probe still found no credential in the export process. A read-only browser sign-in was opened from that process, with the export queued after successful authorization. Verify the returned dates, unique native-grid cell records, source units, missing values and flagged accumulations. Preserve raw daily asset times and flow values, including negative values flagged for review. Compare the provider's UTC support with the agreed agricultural day before deriving ET₀. [Earth Engine authentication](https://developers.google.com/earth-engine/guides/auth) · [ERA5-Land daily aggregates](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR)

## After the active milestones

P3 connects the accepted inputs, crop classifier, and dashboard. P4 runs the seasonal feasibility pilot. P5 documents what the independent evidence can support and where it falls short. P6 packages the reproducible demo and academic submission. See the [milestone roadmap](EXECUTION_PLAN.md) for the exit evidence.
