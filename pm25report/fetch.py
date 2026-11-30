"""Download and filter PM2.5 data for the Metro Vancouver network."""
import io
from pathlib import Path

import pandas as pd
import requests

from . import config


def _read_csv(source: str) -> pd.DataFrame:
    """Read a CSV from a URL or a local path."""
    if source.startswith("http"):
        resp = requests.get(
            source, timeout=120, headers={"User-Agent": "pm25-weekly-report/1.0"}
        )
        resp.raise_for_status()
        return pd.read_csv(io.BytesIO(resp.content), encoding_errors="replace")
    return pd.read_csv(Path(source), encoding_errors="replace")


def load_region_pm25(
    pm25_source: str = config.PM25_URL,
    stations_source: str = config.STATIONS_URL,
    region: str = config.REGION_CATEGORY,
) -> pd.DataFrame:
    """Return hourly PM2.5 for stations in `region`.

    Columns: time, ems_id, station, lat, lon, value (µg/m³).
    """
    stations = _read_csv(stations_source)
    in_region = stations["CATEGORY"].astype(str).str.upper().str.strip() == region
    ids = set(stations.loc[in_region, "EMS_ID"].astype(str))
    if not ids:
        raise RuntimeError(f"No stations found with CATEGORY == {region!r}")

    pm = _read_csv(pm25_source)
    pm = pm[pm["EMS_ID"].astype(str).isin(ids)].copy()
    if pm.empty:
        raise RuntimeError("PM2.5 file contains no rows for the selected region")

    out = pd.DataFrame(
        {
            "time": pd.to_datetime(pm["DATE_PST"], errors="coerce"),
            "ems_id": pm["EMS_ID"].astype(str),
            "station": pm["STATION_NAME"].astype(str).str.strip(),
            "lat": pd.to_numeric(pm["LATITUDE"], errors="coerce"),
            "lon": pd.to_numeric(pm["LONGITUDE"], errors="coerce"),
            "value": pd.to_numeric(pm["REPORTED_VALUE"], errors="coerce"),
        }
    )
    return out.dropna(subset=["time", "lat", "lon"])
