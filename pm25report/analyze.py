"""Clean hourly data, compute weekly statistics and flag anomalies."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import config

WEEK = pd.Timedelta(days=7)
HOURS_PER_WEEK = 7 * 24


def clean_hourly(raw: pd.DataFrame) -> pd.DataFrame:
    """Drop invalid values, clamp small negatives to 0, one value per station-hour."""
    lo, hi = config.VALID_RANGE
    df = raw[(raw["value"] >= lo) & (raw["value"] <= hi)].copy()
    df["value"] = df["value"].clip(lower=0)
    # Some stations report from more than one instrument: average them.
    return (
        df.groupby(["ems_id", "time"], as_index=False)
        .agg(value=("value", "mean"), station=("station", "first"),
             lat=("lat", "first"), lon=("lon", "first"))
        .sort_values(["ems_id", "time"])
    )


def daily_means(hourly: pd.DataFrame) -> pd.DataFrame:
    """Daily mean per station; days with too few hours are NaN."""
    d = hourly.assign(date=hourly["time"].dt.floor("D"))
    g = d.groupby(["ems_id", "date"])["value"].agg(["mean", "count"]).reset_index()
    g.loc[g["count"] < config.MIN_HOURS_PER_DAY, "mean"] = np.nan
    return g.rename(columns={"mean": "daily_mean", "count": "hours"})


@dataclass
class WeeklyReport:
    end: pd.Timestamp            # newest hour in the data
    this_start: pd.Timestamp
    prev_start: pd.Timestamp
    stations: pd.DataFrame       # one row per station
    daily: pd.DataFrame          # daily means for the last 14 days

    @property
    def anomalies(self) -> pd.DataFrame:
        return self.stations[self.stations["status"].isin(["Increase", "Decrease"])]

    @property
    def exceedances(self) -> pd.DataFrame:
        return self.stations[self.stations["days_over_objective"] > 0]


def classify_changes(st: pd.DataFrame, end: pd.Timestamp) -> np.ndarray:
    """Flag changes beyond the seasonal Mahon Park pilot threshold.

    Percent changes remain descriptive, never a gating criterion.
    """
    need = config.MIN_COMPLETENESS * HOURS_PER_WEEK
    complete = (st["this_hours"] >= need) & (st["prev_hours"] >= need) & st["change"].notna()
    cutoff = config.change_threshold(end.month)
    return np.select(
        [~complete, st["change"] > cutoff, st["change"] < -cutoff],
        ["Insufficient data", "Increase", "Decrease"],
        default="Normal",
    )


def weekly_report(hourly: pd.DataFrame, end: pd.Timestamp | None = None) -> WeeklyReport:
    end = end or hourly["time"].max()
    this_start = end - WEEK          # window: (this_start, end]
    prev_start = end - 2 * WEEK      # window: (prev_start, this_start]

    this_w = hourly[(hourly["time"] > this_start) & (hourly["time"] <= end)]
    prev_w = hourly[(hourly["time"] > prev_start) & (hourly["time"] <= this_start)]

    meta = hourly.groupby("ems_id")[["station", "lat", "lon"]].first()
    this_s = this_w.groupby("ems_id")["value"].agg(this_mean="mean", this_hours="count",
                                                   this_max="max")
    prev_s = prev_w.groupby("ems_id")["value"].agg(prev_mean="mean", prev_hours="count")
    st = meta.join(this_s).join(prev_s)
    st[["this_hours", "prev_hours"]] = st[["this_hours", "prev_hours"]].fillna(0).astype(int)

    st["change"] = st["this_mean"] - st["prev_mean"]
    st["change_pct"] = st["change"] / st["prev_mean"].where(st["prev_mean"] > 0)

    # Days in the current week whose daily mean exceeds the BC objective.
    daily = daily_means(hourly[hourly["time"] > prev_start])
    # Calendar days that start inside the current window (the last 7 dates).
    first_day = this_start.floor("D") + pd.Timedelta(days=1)
    days_this = daily[(daily["date"] >= first_day) & (daily["date"] <= end.floor("D"))]
    over = (days_this[days_this["daily_mean"] > config.DAILY_OBJECTIVE]
            .groupby("ems_id").size())
    st["days_over_objective"] = over.reindex(st.index).fillna(0).astype(int)

    st["status"] = classify_changes(st, end)
    st = st.reset_index().sort_values("station").reset_index(drop=True)
    return WeeklyReport(end, this_start, prev_start, st, daily)


def check_freshness(hourly: pd.DataFrame, now: pd.Timestamp) -> None:
    newest = hourly["time"].max()
    age = (now - newest) / pd.Timedelta(hours=1)
    if age > config.MAX_DATA_AGE_HOURS:
        raise RuntimeError(f"Newest data is {age:.0f} h old ({newest}); source may be stale")
