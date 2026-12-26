"""Write the static web page (pm25/index.html) that GitHub Pages serves.

The page layout lives in template.html next to this file: plain HTML/CSS with
@@name@@ placeholders that are filled in here. Edit template.html to change
the look of the report page; no Python changes are needed for that.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd

from . import config
from .analyze import WeeklyReport

TEMPLATE = Path(__file__).with_name("template.html")


def render(fields: dict[str, str]) -> str:
    page = TEMPLATE.read_text(encoding="utf-8")
    for key, value in fields.items():
        page = page.replace(f"@@{key}@@", value)
    if "@@" in page:
        raise ValueError("template.html has a placeholder that write_site does not fill")
    return page


def write_site(r: WeeklyReport, out_dir: Path, pdf_name: str) -> None:
    st = r.stations
    items = []
    for _, s in r.anomalies.iterrows():
        cls, arrow = ("up", "▲") if s["status"] == "Increase" else ("dn", "▼")
        items.append(f'<li class="{cls}"><span class="name">{html.escape(s["station"])}</span>'
                     f'<span class="chg">{arrow} {s["change"]:+.2f} µg/m³</span>'
                     f'<span class="vals">{s["prev_mean"]:.1f} → {s["this_mean"]:.1f} µg/m³</span></li>')
    for _, s in r.exceedances.iterrows():
        items.append(f'<li class="up"><span class="name">{html.escape(s["station"])}</span>'
                     f'<span class="chg">{s["days_over_objective"]} <span class="en">d</span><span class="zh">天</span></span>'
                     f'<span class="vals"><span class="en">above {config.DAILY_OBJECTIVE:g} µg/m³ (BC 24-h objective)</span>'
                     f'<span class="zh">高于 {config.DAILY_OBJECTIVE:g} µg/m³（BC 省 24 小时目标值）</span></span></li>')
    alerts = (f'<ul class="alerts">{"".join(items)}</ul>' if items
              else '<p class="calm"><span class="en">No significant week-over-week changes this week.</span>'
                   '<span class="zh">本周没有显著的环比变化。</span></p>')

    pdfs = sorted(out_dir.glob("pm25-report-*.pdf"), reverse=True)
    archive = "".join(
        f'<li><a class="card" href="{p.name}">{p.stem.replace("pm25-report-", "")}<span>PDF ›</span></a></li>'
        for p in pdfs)

    fmt = "%b %d, %Y"
    start = r.this_start + pd.Timedelta(hours=1)
    period = f"{start:{fmt}} – {r.end:{fmt}}".upper()
    period_zh = f"{start.year} 年 {start.month} 月 {start.day} 日 – {r.end.year} 年 {r.end.month} 月 {r.end.day} 日"
    page = render({
        "period": period, "period_zh": period_zh,
        "net": f"{st['this_mean'].mean():.1f}", "prev": f"{st['prev_mean'].mean():.1f}",
        "n_anom": str(len(r.anomalies)), "n_exc": str(int(st["days_over_objective"].sum())),
        "obj": f"{config.DAILY_OBJECTIVE:g}", "alerts": alerts, "pdf": "latest.pdf", "archive": archive,
        "comp": f"{config.MIN_COMPLETENESS:.0%}",
        "active_cutoff": f"{config.change_threshold(r.end.month):.2f}",
        **{season: f"{value:.2f}" for season, value in config.SEASONAL_CHANGE_THRESHOLDS.items()},
    })
    (out_dir / "index.html").write_text(page, encoding="utf-8")

    summary = {
        "period_end": str(r.end), "period_start": str(r.this_start),
        "change_rule": config.THRESHOLD_METHOD,
        "threshold_season": config.threshold_season(r.end.month),
        "change_threshold_ug_m3": config.change_threshold(r.end.month),
        "seasonal_thresholds_ug_m3": config.SEASONAL_CHANGE_THRESHOLDS,
        "network_mean": round(float(st["this_mean"].mean()), 2),
        "previous_network_mean": round(float(st["prev_mean"].mean()), 2),
        "stations": json.loads(st.drop(columns=["lat", "lon"]).to_json(orient="records")),
    }
    (out_dir / "latest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
