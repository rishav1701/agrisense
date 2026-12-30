# Google Earth Engine Access Readiness

> These instructions describe what an AgriSense team member must verify. No private account was accessed, and no credentials are stored here.

## Project setup checklist

1. Use a Google account authorized for the team project.
2. Select or create a Google Cloud Project. Register it for Earth Engine noncommercial use (appropriate for eligible academic research) or commercial use as applicable; do not infer eligibility.
3. Enable the Earth Engine API on that project.
4. Ensure the account has permission to use the project. Follow the organization's Cloud IAM policy; project creation/registration may require an administrator.
5. Install the pinned development requirements from the [README](../README.md#development-prerequisites). From the project root on Windows, run `.\.venv\Scripts\earthengine.exe authenticate` and sign in with an authorized account. Keep credentials local.
6. Set `EE_PROJECT_ID` for this terminal to the authorized project documented in `.env.example`, then run `.\.venv\Scripts\python.exe -m scripts.verify_gee` from the repository root. It initializes through `src/data/gee_auth.py` and probes metadata access for the three listed collections. Share only the pass/fail output and a redacted project identifier if the team needs to diagnose it.

Google documents that Earth Engine calls route through a Cloud project; it must have the API enabled, be registered for commercial/noncommercial use, and grant appropriate permissions. Python uses `ee.Authenticate()` and `ee.Initialize(project="...")`. See [access](https://developers.google.com/earth-engine/guides/access) and [authentication](https://developers.google.com/earth-engine/guides/auth).

## Verification scope

Expected output is three lines indicating accessible collections. This proves authenticated collection metadata/query access only; it does not prove spatial/temporal coverage, usable imagery, quota suitability or analysis results. The project ID is supplied through the non-secret `EE_PROJECT_ID` environment variable; no personal identifier or credential is committed.

## Troubleshooting

- **API disabled / not used:** enable Earth Engine API on the project passed to `ee.Initialize`.
- **Project not registered / access denied:** complete Earth Engine registration and confirm IAM access for the signed-in account.
- **No project ID:** set `EE_PROJECT_ID` to the non-secret Cloud project ID, or pass a project ID directly to `initialize_earth_engine()` when using it from Python. The verification script reads `EE_PROJECT_ID` from the environment.
- **Expired or missing credentials:** authenticate locally again. Do not paste tokens into code, `.env.example`, logs, chat or Git.
- **Dataset not found:** check collection ID spelling and current Earth Engine catalog status.
- **Noncommercial eligibility:** follow the current Google verification flow; do not mark access ready until the project is accepted and the script succeeds.

## Current project state

The 2026-11-28 authenticated probe retrieved collection metadata for Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated. Each execution environment still needs local authentication. See `T-P1-DE-001` in the [milestone work breakdown](TASK_ASSIGNMENTS.md) for verification scope and [project status](STATUS.md) for remaining work.

## Jurala weather source export

Optional native-grid JSON acquisition for candidate weather-band review only. Use existing GeoTIFF caches and the offline handoff in USER_GUIDE.md for the pilot when available; do not reacquire data unnecessarily. After an authorized metadata probe succeeds, this separate export can request the pilot image dates into an ignored cache. Its rows sample the bounding rectangle; the JSON is not the GeoTIFF weather-cache input.

```powershell
.\.venv\Scripts\python.exe -m scripts.acquire_era5land_daily_aoi --aoi config/study_area.geojson --start-date 2021-08-27 --end-date 2021-10-23 --output data/cache/jurala_era5land_2021_daily_source.json
```

The command uses the established pilot query interval with an exclusive end date. It requests a small bounding rectangle on the provider's native grid and preserves Earth Engine image IDs, UTC timestamps, source units, and nulls. The saved diagnostics identify dates without returned rows and count negative flow-band values for review. The candidate fields support later weather review. Crop evapotranspiration and local-day aggregation need their own reviewed inputs and methods. [ERA5-Land collection and attribution](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR) · [Native-grid request API](https://developers.google.com/earth-engine/apidocs/ee-imagecollection-getregion)
