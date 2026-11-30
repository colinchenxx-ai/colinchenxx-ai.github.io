"""Render the weekly report: a GIS map page, a table page and a trend page."""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrow, Patch
from matplotlib_scalebar.scalebar import ScaleBar
from pyproj import Transformer

from . import config
from .analyze import WeeklyReport

A4_LANDSCAPE = (11.69, 8.27)
SOURCE_NOTE = ("Data: BC Ministry of Environment & Climate Change Strategy / Metro Vancouver, "
               "unverified real-time hourly PM2.5. Basemap: Esri, HERE, Garmin, © OpenStreetMap contributors.")
STATUS_STYLE = {  # marker, edge colour, edge width
    "Increase": ("^", "#b2182b", 2.2),
    "Decrease": ("v", "#2166ac", 2.2),
    "Normal": ("o", "#333333", 0.8),
    "Insufficient data": ("o", "#888888", 1.0),
}
_to_merc = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)


def bin_color(v: float) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "#ffffff"
    idx = np.digitize([v], config.BINS[1:-1])[0]
    return config.BIN_COLORS[idx]


def _period(r: WeeklyReport) -> str:
    fmt = "%b %d, %Y %H:%M"
    return f"{(r.this_start + pd.Timedelta(hours=1)).strftime(fmt)} – {r.end.strftime(fmt)} PST"


def _fmt_pct(p: float) -> str:
    return "–" if pd.isna(p) else f"{p:+.0%}"


# ---------------------------------------------------------------- page 1: map
def draw_map(r: WeeklyReport, basemap: bool = True) -> plt.Figure:
    st = r.stations.copy()
    st["x"], st["y"] = _to_merc.transform(st["lon"].values, st["lat"].values)

    fig = plt.figure(figsize=A4_LANDSCAPE)
    ax = fig.add_axes([0.03, 0.08, 0.68, 0.80])

    # Fit the station extent (plus margin) to the axes' aspect ratio so the
    # map fills the frame instead of being squashed into a strip.
    x0, x1 = st["x"].min(), st["x"].max()
    y0, y1 = st["y"].min(), st["y"].max()
    w, h = (x1 - x0) * 1.15 + 8000, (y1 - y0) * 1.25 + 8000
    box = ax.get_position()
    target = (box.height * A4_LANDSCAPE[1]) / (box.width * A4_LANDSCAPE[0])  # h / w
    if h / w < target:
        h = w * target
    else:
        w = h / target
    cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
    ax.set_xlim(cx_ - w / 2, cx_ + w / 2)
    ax.set_ylim(cy_ - h / 2, cy_ + h / 2)
    ax.set_aspect("equal")

    if basemap:
        try:
            import contextily as cx
            # Esri light-grey canvas: no API key, muted so the data stands out.
            cx.add_basemap(ax, crs="EPSG:3857", source=cx.providers.Esri.WorldGrayCanvas,
                           attribution=False)
        except Exception as exc:  # network trouble shouldn't kill the report
            print(f"[warn] basemap unavailable: {exc}")
            ax.set_facecolor("#eef2f5")

    for _, s in st.iterrows():
        marker, edge, lw = STATUS_STYLE[s["status"]]
        face = "#ffffff" if s["status"] == "Insufficient data" else bin_color(s["this_mean"])
        size = 230 if s["status"] in ("Increase", "Decrease") else 130
        ax.scatter(s["x"], s["y"], s=size, marker=marker, c=face, edgecolors=edge,
                   linewidths=lw, zorder=5)

    texts = []
    for _, s in st.iterrows():
        flagged = s["status"] in ("Increase", "Decrease") or s["days_over_objective"] > 0
        label = _fmt_pct(s["change_pct"])
        if flagged:
            label = f"{s['station']}\n{label}"
        texts.append(ax.text(s["x"], s["y"], label, fontsize=7.5 if flagged else 6.5,
                             fontweight="bold" if flagged else "normal", zorder=6,
                             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none",
                                       alpha=0.75)))
    try:
        from adjustText import adjust_text
        adjust_text(texts, ax=ax, expand=(1.3, 1.6),
                    arrowprops=dict(arrowstyle="-", color="#666", lw=0.5))
    except Exception as exc:
        print(f"[warn] label adjustment skipped: {exc}")

    # Scale bar: Web Mercator is stretched by 1/cos(lat), so correct it.
    lat0 = float(st["lat"].mean())
    ax.add_artist(ScaleBar(math.cos(math.radians(lat0)), units="m", location="lower left",
                           box_alpha=0.8, font_properties={"size": 8}))
    ax.add_patch(FancyArrow(0.04, 0.90, 0, 0.035, width=0.008, head_width=0.025,
                            head_length=0.025, transform=ax.transAxes, color="#222",
                            zorder=7))
    ax.text(0.04, 0.89, "N", transform=ax.transAxes, ha="center", va="top",
            fontsize=11, fontweight="bold", zorder=7)
    ax.set_xticks([]); ax.set_yticks([])

    # Title + legend panel
    fig.text(0.03, 0.95, "PM2.5 Weekly Report — Metro Vancouver & Lower Fraser Valley",
             fontsize=16, fontweight="bold")
    fig.text(0.03, 0.915, f"7-day mean concentration and week-over-week change  ·  {_period(r)}",
             fontsize=10, color="#444")

    lax = fig.add_axes([0.73, 0.08, 0.25, 0.80]); lax.axis("off")
    conc = [Patch(fc=c, ec="#333", label=f"{l} µg/m³")
            for c, l in zip(config.BIN_COLORS, config.BIN_LABELS)]
    leg1 = lax.legend(handles=conc, title="7-day mean PM2.5", loc="upper left",
                      frameon=False, fontsize=9, title_fontsize=10)
    lax.add_artist(leg1)
    pct = int(config.REL_CHANGE_THRESHOLD * 100)
    stat = [
        Line2D([], [], marker="^", ls="", mfc="#ddd", mec="#b2182b", mew=2, ms=11,
               label=f"Increase ≥{pct}% and ≥{config.ABS_CHANGE_THRESHOLD:g} µg/m³"),
        Line2D([], [], marker="v", ls="", mfc="#ddd", mec="#2166ac", mew=2, ms=11,
               label=f"Decrease ≥{pct}% and ≥{config.ABS_CHANGE_THRESHOLD:g} µg/m³"),
        Line2D([], [], marker="o", ls="", mfc="#ddd", mec="#333", ms=9, label="Normal"),
        Line2D([], [], marker="o", ls="", mfc="white", mec="#888", ms=9,
               label="Insufficient data (<75% hours)"),
    ]
    lax.legend(handles=stat, title="Week-over-week status", loc="upper left",
               bbox_to_anchor=(0, 0.62), frameon=False, fontsize=8.5, title_fontsize=10)

    n_up = (st["status"] == "Increase").sum(); n_dn = (st["status"] == "Decrease").sum()
    n_ex = (st["days_over_objective"] > 0).sum(); n_ok = (st["status"] != "Insufficient data").sum()
    region_now = st["this_mean"].mean(); region_prev = st["prev_mean"].mean()
    summary = (
        f"Stations reporting: {n_ok} / {len(st)}\n"
        f"Network mean: {region_now:.1f} µg/m³ (prev. {region_prev:.1f})\n"
        f"Significant increases: {n_up}\n"
        f"Significant decreases: {n_dn}\n"
        f"Stations with a day > {config.DAILY_OBJECTIVE:g} µg/m³: {n_ex}"
    )
    lax.text(0, 0.30, "Summary", fontsize=10, fontweight="bold", va="top")
    lax.text(0, 0.26, summary, fontsize=9, va="top", linespacing=1.6)

    fig.text(0.03, 0.035, SOURCE_NOTE, fontsize=7, color="#666")
    fig.text(0.03, 0.018, "Labels show % change in the 7-day mean vs. the previous 7 days. "
             f"BC 24-h objective: {config.DAILY_OBJECTIVE:g} µg/m³.", fontsize=7, color="#666")
    return fig


# -------------------------------------------------------------- page 2: table
def draw_table(r: WeeklyReport) -> plt.Figure:
    st = r.stations
    fig = plt.figure(figsize=A4_LANDSCAPE)
    fig.text(0.04, 0.95, "Station statistics", fontsize=15, fontweight="bold")
    fig.text(0.04, 0.92, _period(r), fontsize=10, color="#444")
    ax = fig.add_axes([0.04, 0.06, 0.92, 0.84]); ax.axis("off")

    cols = ["Station", "This week\n(µg/m³)", "Prev. week\n(µg/m³)", "Change\n(µg/m³)",
            "Change\n(%)", "Max hour\n(µg/m³)", "Valid hours\n(this / prev)",
            f"Days >\n{config.DAILY_OBJECTIVE:g}", "Status"]
    f = lambda v: "–" if pd.isna(v) else f"{v:.1f}"
    rows = [[s["station"], f(s["this_mean"]), f(s["prev_mean"]),
             "–" if pd.isna(s["change"]) else f"{s['change']:+.1f}",
             _fmt_pct(s["change_pct"]), f(s["this_max"]),
             f"{s['this_hours']} / {s['prev_hours']}", str(s["days_over_objective"]),
             s["status"]] for _, s in st.iterrows()]
    tbl = ax.table(cellText=rows, colLabels=cols, loc="upper center", cellLoc="center",
                   colWidths=[0.26, 0.09, 0.09, 0.09, 0.08, 0.09, 0.11, 0.07, 0.12])
    tbl.auto_set_font_size(False); tbl.set_fontsize(7.5)
    tbl.scale(1, min(1.45, 30 / max(len(rows), 1)))
    row_bg = {"Increase": "#fde0dd", "Decrease": "#deebf7", "Insufficient data": "#f0f0f0"}
    for (i, j), cell in tbl.get_celld().items():
        cell.set_edgecolor("#ccc")
        if i == 0:
            cell.set_facecolor("#333"); cell.set_text_props(color="white", fontweight="bold")
            cell.set_height(cell.get_height() * 1.6)
            continue
        s = st.iloc[i - 1]
        cell.set_facecolor(row_bg.get(s["status"], "white"))
        if j == 0:
            cell.set_text_props(ha="left"); cell._loc = "left"
        if j == 7 and s["days_over_objective"] > 0:
            cell.set_text_props(color="#b2182b", fontweight="bold")
    return fig


# -------------------------------------------------------------- page 3: trend
def draw_trends(r: WeeklyReport) -> plt.Figure:
    d = r.daily.merge(r.stations[["ems_id", "station", "status"]], on="ems_id")
    d["date"] = d["date"] + pd.Timedelta(hours=12)  # plot each daily mean at mid-day
    fig, ax = plt.subplots(figsize=A4_LANDSCAPE)
    fig.subplots_adjust(left=0.07, right=0.72, top=0.87, bottom=0.12)
    flagged = set(r.anomalies["ems_id"]) | set(r.exceedances["ems_id"])
    palette = plt.get_cmap("tab10")
    k = 0
    for eid, g in d.groupby("ems_id"):
        g = g.sort_values("date")
        if eid in flagged:
            ax.plot(g["date"], g["daily_mean"], marker="o", ms=3.5, lw=1.8,
                    color=palette(k % 10), label=g["station"].iloc[0], zorder=3)
            k += 1
        else:
            ax.plot(g["date"], g["daily_mean"], color="#bbbbbb", lw=0.9, zorder=2)
    net = d.groupby("date")["daily_mean"].mean()
    ax.plot(net.index, net.values, color="black", lw=2.6, ls="--", label="Network mean",
            zorder=4)
    ax.axhline(config.DAILY_OBJECTIVE, color="#b2182b", lw=1, ls=":")
    ax.text(net.index.min(), config.DAILY_OBJECTIVE, f" BC 24-h objective "
            f"({config.DAILY_OBJECTIVE:g})", color="#b2182b", fontsize=8, va="bottom")
    ax.axvspan(r.this_start, r.end, color="#ffe9a8", alpha=0.35, lw=0, zorder=1)
    ax.text(r.this_start, ax.get_ylim()[1], " this week", fontsize=8, va="top", color="#8a6d00")
    ax.set_ylabel("Daily mean PM2.5 (µg/m³)")
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#eee"); ax.spines[["top", "right"]].set_visible(False)
    fig.autofmt_xdate()
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False, fontsize=8.5,
              title="Flagged stations (grey: others)", title_fontsize=9)
    fig.text(0.07, 0.94, "Daily mean PM2.5, last 14 days", fontsize=15, fontweight="bold")
    fig.text(0.07, 0.905, "Coloured lines: stations with a significant change or an "
             "objective exceedance this week.", fontsize=9.5, color="#444")
    fig.text(0.07, 0.03, SOURCE_NOTE, fontsize=7, color="#666")
    return fig


def render_report(r: WeeklyReport, pdf_path: Path, png_path: Path,
                  basemap: bool = True) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    map_fig = draw_map(r, basemap=basemap)
    map_fig.savefig(png_path, dpi=130)
    with PdfPages(pdf_path) as pdf:
        for fig in (map_fig, draw_table(r), draw_trends(r)):
            pdf.savefig(fig)
            plt.close(fig)
        meta = pdf.infodict()
        meta["Title"] = f"PM2.5 Weekly Report {r.end:%Y-%m-%d}"
        meta["Subject"] = "Metro Vancouver PM2.5 week-over-week anomalies"
