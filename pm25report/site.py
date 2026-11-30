"""Write the static web page (index.html) that GitHub Pages serves.

The styling mirrors the homepage (styles.css): off-white paper, deep green ink,
terracotta accent, Georgia headings, square corners.
"""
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
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#253c35">
<meta name="description" content="Weekly PM2.5 report for Metro Vancouver monitoring stations, updated automatically.">
<title>PM2.5 Weekly Report · colinchenxx-ai</title>
<style>
  :root {{ --paper:#f7f6f1; --ink:#253c35; --muted:#5a6157; --body:#4b5249; --line:#d3d8cb; --accent:#bd7044; --accent-text:#a65d33;
           --card:#edeee6; --card-line:#dfe3d6; --down:#4f7a62; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink);
         font-family:"Segoe UI","Microsoft YaHei",sans-serif; font-size:16px; line-height:1.75;
         -webkit-font-smoothing:antialiased; }}
  a {{ color:inherit; text-decoration:none; }}
  a:hover {{ color:var(--accent); }}
  a:focus-visible {{ outline:3px solid var(--accent); outline-offset:4px; }}

  .topbar {{ background:var(--ink); color:#edf0e4; }}
  .topbar-inner {{ max-width:1080px; margin:0 auto; padding:18px 24px; display:flex;
                  justify-content:space-between; align-items:center; gap:16px; }}
  .wordmark {{ font-size:16px; font-weight:600; letter-spacing:2px; }}
  .wordmark span {{ color:#9dafa0; margin:0 8px; font-weight:400; }}
  .topbar a.home {{ font-size:15px; color:#e4eadc; border-bottom:1px solid #ffffff40; padding-bottom:2px; }}
  .topbar a.home:hover {{ color:#f1bd8f; }}

  main {{ max-width:1080px; margin:0 auto; padding:0 24px; }}
  .eyebrow {{ font-size:12px; letter-spacing:1.6px; font-weight:600; margin:0; }}
  header.hero {{ padding:64px 0 40px; }}
  header.hero .eyebrow {{ color:var(--accent-text); }}
  h1 {{ font-family:Georgia,"Songti SC","SimSun",serif; font-weight:400;
       font-size:clamp(38px,5vw,64px); line-height:1.15; letter-spacing:-1.5px; margin:18px 0 16px; }}
  h1 .dot {{ color:var(--accent); }}
  .lede {{ color:var(--body); font-size:18px; max-width:680px; margin:0; }}
  .meta {{ margin-top:20px; font-size:13px; letter-spacing:1px; color:var(--muted); }}
  .meta b {{ color:var(--ink); font-weight:600; }}

  .stats {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:16px; margin:8px 0 0; }}
  .stat {{ background:var(--card); border:1px solid var(--card-line); padding:18px 22px; }}
  .stat span {{ display:block; font-size:12px; line-height:1.45; letter-spacing:1.2px; color:var(--muted); text-transform:uppercase; }}
  .stat b {{ display:block; font:400 38px/1.2 Georgia,serif; margin-top:6px; }}
  .stat small {{ font:15px "Segoe UI",sans-serif; color:var(--muted); margin-left:4px; }}

  .section {{ display:grid; grid-template-columns:170px minmax(0,1fr); gap:32px;
             padding:52px 0; border-top:1px solid var(--line); margin-top:52px; }}
  .section + .section {{ margin-top:0; }}
  .section-number {{ font-size:12px; letter-spacing:1.4px; color:var(--muted); text-transform:uppercase; }}
  h2 {{ font-size:28px; font-weight:500; margin:8px 0 0; }}

  .alerts {{ list-style:none; margin:0; padding:0; }}
  .alerts li {{ display:flex; flex-wrap:wrap; align-items:baseline; gap:6px 16px;
               padding:14px 0; border-bottom:1px solid var(--line); font-size:17px; }}
  .alerts li:first-child {{ padding-top:0; }}
  .alerts .name {{ font-weight:600; flex:1 1 220px; }}
  .alerts .chg {{ font:20px Georgia,serif; min-width:64px; }}
  .alerts .up .chg {{ color:var(--accent-text); }}
  .alerts .dn .chg {{ color:var(--down); }}
  .alerts .vals {{ color:var(--muted); font-size:15px; }}
  .calm {{ margin:0; color:var(--muted); }}

  figure {{ margin:0; }}
  figure img {{ display:block; width:100%; height:auto; background:#fff;
               border:1px solid var(--card-line); }}
  figcaption {{ font-size:14px; color:var(--muted); margin-top:10px; }}
  .button {{ display:inline-flex; gap:28px; align-items:center; margin-top:24px; background:var(--ink);
            color:#fff; padding:13px 22px; font-size:15px; }}
  .button:hover {{ color:#fff; background:#41584e; }}

  .archive {{ list-style:none; margin:0; padding:0; columns:2; column-gap:32px; }}
  .archive li {{ break-inside:avoid; border-bottom:1px solid var(--line); }}
  .archive a {{ display:flex; justify-content:space-between; padding:10px 0; font-size:16px; }}
  .archive a span {{ color:var(--muted); font-size:14px; }}
  .archive a:hover span {{ color:var(--accent); }}

  .notes p {{ margin:0 0 14px; font-size:16px; color:var(--body); }}
  .notes b {{ color:var(--ink); font-weight:600; }}
  footer {{ display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap;
           border-top:1px solid var(--line); padding:24px 0 40px; font-size:13px; color:var(--muted); }}

  @media (max-width:820px) {{
    .stats {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
    .section {{ display:block; padding:40px 0; }}
    .section-heading {{ margin-bottom:22px; }}
    .archive {{ columns:1; }}
  }}
  @media (max-width:420px) {{
    .stat {{ padding:14px 16px; }}
    .stat b {{ font-size:28px; }}
    header.hero {{ padding:44px 0 28px; }}
  }}
</style>
</head>
<body>
<div class="topbar"><div class="topbar-inner">
  <a class="wordmark" href="../">C<span>/</span>PROJECTS</a>
  <a class="home" href="../#projects">← Back to homepage</a>
</div></div>
<main>
<header class="hero">
  <p class="eyebrow">PROJECT · GIS · AUTOMATION</p>
  <h1>Vancouver PM2.5 Weekly Report<span class="dot">.</span></h1>
  <p class="lede">Hourly PM2.5 from every Metro Vancouver and Lower Fraser Valley monitoring
  station, summarised each week and mapped. Stations whose 7-day mean shifts sharply from
  the week before are flagged.</p>
  <p class="meta"><b>{period}</b> &nbsp;·&nbsp; UPDATED EVERY MONDAY</p>
</header>

<div class="stats">
  <div class="stat"><span>Network 7-day mean</span><b>{net:.1f}<small>µg/m³</small></b></div>
  <div class="stat"><span>Previous week</span><b>{prev:.1f}<small>µg/m³</small></b></div>
  <div class="stat"><span>Significant changes</span><b>{n_anom}</b></div>
  <div class="stat"><span>Days over {obj:g} µg/m³</span><b>{n_exc}</b></div>
</div>

<section class="section">
  <div class="section-heading"><span class="section-number">01 / Alerts</span><h2>This week</h2></div>
  <div>{alerts}</div>
</section>

<section class="section">
  <div class="section-heading"><span class="section-number">02 / Map</span><h2>Station map</h2></div>
  <div><figure>
    <a href="latest.png" target="_blank" rel="noopener"><img src="latest.png" alt="Map of 7-day mean PM2.5 at each monitoring station, with week-over-week change"></a>
    <figcaption>Colour shows the 7-day mean; triangles mark significant increases (▲) or decreases (▼). Click the map to open it full size.</figcaption>
  </figure>
  <a class="button" href="{pdf}"><span>Download full PDF report</span><span>↘</span></a></div>
</section>

<section class="section">
  <div class="section-heading"><span class="section-number">03 / Archive</span><h2>Past reports</h2></div>
  <ul class="archive">{archive}</ul>
</section>

<section class="section notes">
  <div class="section-heading"><span class="section-number">04 / Method</span><h2>About the data</h2></div>
  <div>
    <p><b>Anomaly rule.</b> The 7-day mean changes by at least {pct:.0%} and at least {absd:g} µg/m³
    from the previous 7 days, with ≥{comp:.0%} valid hours in both weeks.</p>
    <p><b>Data.</b> BC Ministry of Environment &amp; Climate Change Strategy / Metro Vancouver,
    unverified real-time hourly data. Basemap: Esri, HERE, Garmin, © OpenStreetMap contributors.</p>
  </div>
</section>

<footer><span>colinchenxx-ai · PM2.5 Weekly Report</span><a href="../">Homepage ↑</a></footer>
</main>
</body>
</html>
"""


def write_site(r: WeeklyReport, out_dir: Path, pdf_name: str) -> None:
    st = r.stations
    items = []
    for _, s in r.anomalies.iterrows():
        cls, arrow = ("up", "▲") if s["status"] == "Increase" else ("dn", "▼")
        items.append(f'<li class="{cls}"><span class="name">{html.escape(s["station"])}</span>'
                     f'<span class="chg">{arrow} {s["change_pct"]:+.0%}</span>'
                     f'<span class="vals">{s["prev_mean"]:.1f} → {s["this_mean"]:.1f} µg/m³</span></li>')
    for _, s in r.exceedances.iterrows():
        items.append(f'<li class="up"><span class="name">{html.escape(s["station"])}</span>'
                     f'<span class="chg">{s["days_over_objective"]} d</span>'
                     f'<span class="vals">above {config.DAILY_OBJECTIVE:g} µg/m³ (BC 24-h objective)</span></li>')
    alerts = (f'<ul class="alerts">{"".join(items)}</ul>' if items
              else '<p class="calm">No significant week-over-week changes this week.</p>')

    pdfs = sorted(out_dir.glob("pm25-report-*.pdf"), reverse=True)
    archive = "".join(
        f'<li><a href="{p.name}">{p.stem.replace("pm25-report-", "")}<span>PDF ↗</span></a></li>'
        for p in pdfs)

    fmt = "%b %d, %Y"
    period = f"{(r.this_start + pd.Timedelta(hours=1)):{fmt}} – {r.end:{fmt}}".upper()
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
