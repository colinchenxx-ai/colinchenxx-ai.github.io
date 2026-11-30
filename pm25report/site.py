"""Write the static web page (index.html) that GitHub Pages serves."""
from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd

from . import config
from .analyze import WeeklyReport

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PM2.5 Weekly Report</title>
<style>
  :root {{ --fg:#1d1d1f; --muted:#666; --bg:#fff; --card:#f6f7f9; --up:#b2182b; --dn:#2166ac; }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --fg:#eee; --muted:#aaa; --bg:#16171a; --card:#222428; --up:#f4807a; --dn:#7fb3e6; }}
  }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
         font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }}
  main {{ max-width:1000px; margin:0 auto; padding:24px 16px 48px; }}
  h1 {{ font-size:1.6rem; margin:0 0 4px; }}
  .muted {{ color:var(--muted); font-size:.92rem; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:20px 0; }}
  .card {{ background:var(--card); border-radius:10px; padding:12px 14px; }}
  .card b {{ display:block; font-size:1.5rem; }}
  img {{ width:100%; height:auto; border-radius:8px; border:1px solid #8883; }}
  a.btn {{ display:inline-block; margin:14px 0; padding:8px 16px; border-radius:8px;
          background:var(--fg); color:var(--bg); text-decoration:none; font-weight:600; }}
  ul.alerts li.up {{ color:var(--up); }} ul.alerts li.dn {{ color:var(--dn); }}
  .archive a {{ color:inherit; }}
</style>
</head>
<body><main>
<p class="muted"><a href="../" style="color:inherit">← Home</a></p>
<h1>PM2.5 Weekly Report — Metro Vancouver</h1>
<div class="muted">{period} · updated automatically every week</div>
<div class="cards">
  <div class="card"><span class="muted">Network 7-day mean</span><b>{net:.1f} µg/m³</b></div>
  <div class="card"><span class="muted">Previous week</span><b>{prev:.1f} µg/m³</b></div>
  <div class="card"><span class="muted">Significant changes</span><b>{n_anom}</b></div>
  <div class="card"><span class="muted">Days over {obj:g} µg/m³</span><b>{n_exc}</b></div>
</div>
<h2>Alerts</h2>
{alerts}
<a href="{pdf}"><img src="latest.png" alt="Map of PM2.5 7-day means by monitoring station"></a>
<a class="btn" href="{pdf}">Download full PDF report</a>
<h2>Archive</h2>
<ul class="archive">{archive}</ul>
<p class="muted">Anomaly rule: week-over-week change in the 7-day mean of at least {pct:.0%}
and at least {absd:g} µg/m³, with ≥{comp:.0%} valid hours in both weeks.
Data: BC Ministry of Environment &amp; Climate Change Strategy / Metro Vancouver (unverified
real-time data). Basemap: Esri, HERE, Garmin, © OpenStreetMap contributors.</p>
</main></body></html>
"""


def write_site(r: WeeklyReport, out_dir: Path, pdf_name: str) -> None:
    st = r.stations
    items = []
    for _, s in r.anomalies.iterrows():
        cls, word = ("up", "up") if s["status"] == "Increase" else ("dn", "down")
        items.append(f'<li class="{cls}"><b>{html.escape(s["station"])}</b>: {word} '
                     f'{s["change_pct"]:+.0%} ({s["prev_mean"]:.1f} → {s["this_mean"]:.1f} µg/m³)</li>')
    for _, s in r.exceedances.iterrows():
        items.append(f'<li class="up"><b>{html.escape(s["station"])}</b>: '
                     f'{s["days_over_objective"]} day(s) above {config.DAILY_OBJECTIVE:g} µg/m³</li>')
    alerts = (f'<ul class="alerts">{"".join(items)}</ul>' if items
              else "<p>No significant week-over-week changes this week.</p>")

    pdfs = sorted(out_dir.glob("pm25-report-*.pdf"), reverse=True)
    archive = "".join(f'<li><a href="{p.name}">{p.stem.replace("pm25-report-", "")}</a></li>'
                      for p in pdfs)

    fmt = "%b %d, %Y"
    period = f"{(r.this_start + pd.Timedelta(hours=1)):{fmt}} – {r.end:{fmt}}"
    (out_dir / "index.html").write_text(PAGE.format(
        period=period, net=st["this_mean"].mean(), prev=st["prev_mean"].mean(),
        n_anom=len(r.anomalies), n_exc=int(st["days_over_objective"].sum()),
        obj=config.DAILY_OBJECTIVE, alerts=alerts, pdf=pdf_name, archive=archive,
        pct=config.REL_CHANGE_THRESHOLD, absd=config.ABS_CHANGE_THRESHOLD,
        comp=config.MIN_COMPLETENESS), encoding="utf-8")

    summary = {
        "period_end": str(r.end), "period_start": str(r.this_start),
        "network_mean": round(float(st["this_mean"].mean()), 2),
        "previous_network_mean": round(float(st["prev_mean"].mean()), 2),
        "stations": json.loads(st.drop(columns=["lat", "lon"]).to_json(orient="records")),
    }
    (out_dir / "latest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
