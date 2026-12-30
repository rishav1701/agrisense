# AgriSense Local User Guide

This guide covers the current local research preview. It does not describe a production data service.

## Start the application

For a fresh checkout, start in the repository root with Python 3.12 and Node.js 22 with npm available. These PowerShell commands create a local Python environment, install the preview dependencies and build the browser app from the lockfile. If you already have a project environment, skip the first command. Use the path to your Python executable if `python` is unavailable.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-app.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

Run the local smoke test after the build. This works without Earth Engine credentials, downloaded imagery or the optional science packages.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_dashboard
```

Look for `"status": "passed"`. The check starts a temporary server on an available loopback port, checks the HTML, JavaScript and CSS responses, checks API health and readiness, then submits valid and invalid synthetic study-area requests. The server stops automatically. If the build is missing or an asset fails, rerun the frontend build and repeat the check. This verifies HTTP delivery only. Open the dashboard to check rendering and interaction.

Start the API and served frontend in a separate step.

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. For frontend hot reload, run `npm run dev` from `frontend` and the API in a second terminal. Vite proxies `/api` calls to the local API.

## Check the dashboard in a browser

After the setup above, run the optional Playwright suite from the repository root. It rebuilds the app, starts its own local API on port 8765 using the project's `.venv`, and stops the server when the tests finish. Leave that port free. With Microsoft Edge installed, run these commands in PowerShell.

```powershell
$env:PLAYWRIGHT_CHANNEL = "msedge"
npm.cmd --prefix frontend run test:browser
```

For installed Google Chrome, set the channel to `"chrome"`. To use Playwright's default Chromium instead, start a new shell with no channel set, run `npm.cmd --prefix frontend exec -- playwright install chromium` once, then run the same test command.

The tests run headlessly with desktop and emulated mobile viewports. They exercise a synthetic GeoJSON upload, zoom and reset, date validation, temporal JSON imports, chart gaps, filtering, CSV downloads and recovery from invalid inputs. A 320-pixel layout check covers long filenames and identifiers. Failure screenshots are local to `frontend/node_modules/.cache/agrisense-browser-tests/`. The fixtures contain no pilot data.

## Validate a study-area request

1. Upload a GeoJSON `Polygon` or `MultiPolygon` boundary you are authorized to use. Coordinates must be longitude/latitude in EPSG:4326 order and rings must be closed. The preview supports zoom in, zoom out, and fit-to-boundary controls; it is not a basemap or a scientific map layer.
2. Choose the requested start date and exclusive end date.
3. Select **Validate study request**.

The API validates request structure only. It does not select or approve the AOI, check source permissions, query a provider, or acquire observations. The geometry preview stays in the browser.

## Load temporal analytics

1. Open **Temporal analytics**.
2. Choose a JSON product view produced from a reviewed data handoff.
3. Optionally set a start date and exclusive end date within the product interval to filter the displayed records and stage transitions.
4. Review units, time support, quality, source references, missing-value reasons, and limitations before interpreting the chart or exporting CSV. The CSV contains the selected interval only.

The browser reads the file locally. It is not uploaded or persisted. The importer checks structural metadata and timestamp ordering; it does not verify source authenticity, scientific validity, AOI approval, or method approval. Use only traceable producer outputs for research interpretation.

The JSON object has these fields:

| Field | Required contents |
|---|---|
| `interval` | `start` and `end` calendar dates (`YYYY-MM-DD`); start is inclusive and end is exclusive. |
| `series` | Array of time series. Each series has a unique `id`, `label`, `unit`, `timeSupport`, `sourceReference`, `status` (`observation` or `estimate`), `qualityState`, `samples`, and `limitations`. |
| `series[].samples` | Non-empty, chronologically ordered UTC timestamps inside the interval. `value` is a finite number or `null`; a null value requires a non-empty `missingReason`. |
| `stageTransitions` | Array of optional transition records, each with a UTC `timestamp`, `stageCode`, `method`, `methodVersion`, `qualityState`, and `sourceReference`. |
| `limitations` | Array of non-empty strings describing product-level limitations. |

Each series must include provenance and quality metadata. The importer preserves separate series scales and visible gaps; it does not interpolate missing values. Date filtering uses a half-open interval (start inclusive, end exclusive) and leaves the loaded product unchanged. CSV export includes the selected interval, timestamps, values, units, missing reasons, quality, method, provenance references, and limitations.

### Preview one satellite pixel locally

For a software check, you can export the daily optical and radar history of one grid cell from the provisional [Jurala observation handoff](SCIENTIFIC_TASK_UPDATE_2026-11-28.md). The handoff still needs scientific review. This preview does not represent a field average, crop prediction or growth-stage estimate.

From the repository root in the science environment, point the exporter at the folder containing the satellite `index.json` and window archives. The example uses the center cell of the provisional 2,161 × 3,085 grid. The row and column are zero-based positions in the full grid, starting at the upper left.

```powershell
.\.venv\Scripts\python.exe -m scripts.export_satellite_temporal_view --satellite-dir data/cache/jurala-handoff/satellite --row 1080 --column 1542 --output data/outputs/jurala-pixel-preview.json
```

If you only have the daily satellite products, first run `python -m scripts.build_jurala_satellite_stack --cache-dir data/cache/jurala-satellite-windows` with a new directory and pass that directory to `--satellite-dir`. Choose a new output filename for every export. The exporter rejects cells outside the study boundary.

Open **Temporal analytics**, select **Choose JSON** and load the exported file. Sentinel-2 supplies NDVI and EVI. Sentinel-1 supplies VV and VH in dB and their unitless linear VH/VV ratio. Each sensor retains its own acquisition dates. Midnight UTC labels the day of the mosaic and does not indicate the overpass time. A gap means the pixel's mask excluded that observation. The CSV retains the missing reason, units, source, cell position and provisional status.

### Preview weather and check ET₀ inputs

Run these commands from the repository root with the science dependencies installed. Use the `weather` subdirectory produced by `scripts.prepare_jurala_handoff`. If you have only the original daily ERA5-Land GeoTIFFs and acquisition manifest under `data/cache/satellite-handoff/era5land`, first run `python -m scripts.build_jurala_weather_cache --cache-dir data/cache/jurala-handoff/weather` with a new destination. Git does not include these data files.

List the weather cell centers inside the study area. This PowerShell example selects the first listed cell for a preview. Choose another entry by changing the index. Weather and satellite row numbers refer to different grids.

```powershell
$weatherDir = "data/cache/jurala-handoff/weather"
$weatherGrid = .\.venv\Scripts\python.exe -m scripts.export_weather_temporal_view --weather-dir $weatherDir --list-cells | ConvertFrom-Json
$weatherGrid.cells
$weatherCell = $weatherGrid.cells[0]
.\.venv\Scripts\python.exe -m scripts.export_weather_temporal_view --weather-dir $weatherDir --row $weatherCell.row --column $weatherCell.column --output data/outputs/weather.json
```

Under **Temporal analytics**, choose **Choose JSON** and open `data/outputs/weather.json`. Select a weather variable or all variables and set the date range. **Download CSV** exports the same selection. The end date is exclusive. Missing UTC days, masked cells and invalid numbers appear as gaps with reasons in the CSV. Dated quality warnings describe the full imported series. Suspect finite values stay visible for review.

The charts display daily temperature and dew point in °C, total precipitation in mm, signed 10 m wind components in m/s, net solar and thermal energy in MJ/m² and pressure in kPa. The source units and conversions accompany each series. Each view represents one coarse ERA5-Land reanalysis cell. The source UTC dates are preserved.

To check every in-area weather cell, run the following command. Choose a new filename for each output. Omit `--output` to print the report instead.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_et0_inputs --weather-dir $weatherDir --output data/outputs/et0-inputs.json
```

The report checks candidate inputs for daily temperature extrema, dew point, pressure, both 10 m wind components and both radiation totals. It separates absent UTC days from band issues on present days. It counts a cell with multiple candidate issues only once per day. Mean temperature and precipitation have separate context flags. Negative wind components and net thermal radiation are allowed.

Exit code `1` means a day is missing or a candidate input needs review. Exit code `0` means the candidate checks found no issues, even if context flags exist. Invalid source metadata or an unreadable cache prevents the audit. Neither command calculates ET₀. The day convention, wind-height conversion, vapor-pressure derivation and reference-surface radiation method still need scientific review.

## Current limits

- No producer-backed product API or automated product ingestion is connected.
- The Jurala/Kharif 2021 pilot AOI is documented in `config/study_area.geojson`, but it is not loaded as an active query by the API. No validated crop/stage/stress product or irrigation estimate is bundled.
- A structurally valid temporal JSON file is not proof of scientific correctness or permission to reuse its underlying data.
