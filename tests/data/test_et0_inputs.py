"""Synthetic software tests for raw ERA5-Land input diagnostics only."""

import json
from pathlib import Path

import numpy as np
import pytest

from src.data.cache import write_observation_cache

pytest.importorskip("rasterio")
checks = pytest.importorskip("scripts.check_et0_inputs")
weather_cache = pytest.importorskip("tests.fixtures.weather_cache").weather_cache


def test_missing_days_and_masks(weather_cache: Path) -> None:
    """Count each interior cell-day once and retain masks and signed values."""
    grid = checks.read_weather_grid(weather_cache)
    report = checks.audit_et0_inputs(grid)
    assert report["missing_utc_days"] == ["2021-08-28"]
    assert report["expected_cell_days"] == 6
    assert report["absent_cell_days"] == 2
    assert report["flagged_candidate_cell_days"] == 1
    assert report["unflagged_candidate_cell_days"] == 3
    assert report["flagged_context_cell_days"] == 0
    assert report["flagged_cells"] == [
        {
            "timestamp": "2021-08-29T00:00:00Z",
            "row": 0,
            "column": 1,
            "issues": {"temperature_2m_max": "Masked weather cell"},
        }
    ]
    assert report["issues_by_band_on_present_days"] == {"temperature_2m_max": 1}


def test_simultaneous_issues(weather_cache: Path) -> None:
    """Keep independent reasons for several bad values on the same day."""
    grid = checks.read_weather_grid(weather_cache)
    values = grid.stack.variables
    values["temperature_2m_min"][0, 0, 0] = 282
    values["dewpoint_temperature_2m"][0, 0, 0] = 0
    values["surface_pressure"][0, 0, 0] = -1
    values["surface_net_solar_radiation_sum"][0, 0, 0] = -5
    values["u_component_of_wind_10m"][0, 0, 0] = np.nan
    values["total_precipitation_sum"][0, 0, 0] = -0.001
    report = checks.audit_et0_inputs(grid)
    assert report["flagged_candidate_cell_days"] == 2
    assert report["flagged_context_cell_days"] == 1
    issues = report["flagged_cells"][0]["issues"]
    assert len(issues) == 6
    assert "exceeds" in issues["temperature_2m_min"]
    assert "Non-finite" in issues["u_component_of_wind_10m"]
    assert values["total_precipitation_sum"][0, 0, 0] < 0


def test_missing_band(weather_cache: Path) -> None:
    """Flag a missing candidate separately from the days absent for all bands."""
    grid = checks.read_weather_grid(weather_cache)
    name = "surface_pressure"
    grid.stack.manifest.variables = [
        v for v in grid.stack.manifest.variables if v.name != name
    ]
    del grid.stack.variables[name]
    del grid.stack.validity_masks[name]
    write_observation_cache(grid.stack, cache_dir=weather_cache)
    report = checks.audit_et0_inputs(checks.read_weather_grid(weather_cache))
    assert report["missing_bands"] == [name]
    assert report["issues_by_band_on_present_days"][name] == 4
    assert report["unflagged_candidate_cell_days"] == 0


def test_cli_gaps_and_context_only(
    weather_cache: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Return a failing status for candidate issues and keep context warnings separate."""
    args = ["--weather-dir", str(weather_cache)]
    path = weather_cache / "audit.json"
    assert checks.main([*args, "--output", str(path)]) == 1
    assert json.loads(path.read_bytes())["absent_cell_days"] == 2
    with pytest.raises(FileExistsError):
        checks.main([*args, "--output", str(path)])
    stack = checks.read_weather_grid(weather_cache).stack
    stack.manifest.sources[0].timestamps[1] = "2021-08-28T00:00:00Z"
    stack.manifest.requested_interval.end = "2021-08-29"
    stack.validity_masks["temperature_2m_max"][1, 0, 1] = True
    stack.variables["temperature_2m"][0, 0, 0] = 300
    stack.validity_masks["total_precipitation_sum"][0, 0, 1] = False
    write_observation_cache(stack, cache_dir=weather_cache)
    assert checks.main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["flagged_context_cell_days"] == 2
    assert report["unflagged_candidate_cell_days"] == 4
