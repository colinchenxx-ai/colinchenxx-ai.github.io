"""Write the static web page (index.html) that GitHub Pages serves.

The styling mirrors the homepage: a starry night-sky header, then content that
follows the visitor's local time (off-white by day, soft navy by night).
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
<meta name="theme-color" content="#05060d">
<meta name="description" content="Weekly PM2.5 report for Metro Vancouver monitoring stations, updated automatically.">
<title>PM2.5 Weekly Report · Colin</title>
<script>/* theme: day = 07:00-18:59 local time (same rule as the homepage).
   language: shared with the homepage through localStorage "profile-language". */
(function(){{var d=document.documentElement,h=new Date().getHours(),l='en';
d.setAttribute('data-theme',h>=7&&h<19?'day':'night');
try{{if(localStorage.getItem('profile-language')==='zh')l='zh';}}catch(e){{}}
d.setAttribute('data-lang',l);d.lang=l==='zh'?'zh-CN':'en';}})();</script>
<style>
  :root, :root[data-theme=night] {{
    --paper:#10142a; --ink:#e9e7df; --muted:#a5abc4; --body:#c0c4d6; --line:#262c48;
    --accent:#f0cf8a; --accent-text:#f0cf8a; --card:#171c36; --card-line:#272e4d;
    --up:#f4a77a; --down:#8fc1e3; --btn-bg:#f0cf8a; --btn-fg:#0a0b12; --btn-hover:#f6dfab; }}
  :root[data-theme=day] {{
    --paper:#f7f6f1; --ink:#1c2238; --muted:#565b70; --body:#474c60; --line:#dcdbd2;
    --accent:#c9a24a; --accent-text:#8a5d0f; --card:#eeede6; --card-line:#dfded5;
    --up:#a3461f; --down:#2f6690; --btn-bg:#1c2238; --btn-fg:#ffffff; --btn-hover:#2f3758; }}
  /* bilingual text: every phrase exists as .en and .zh, one is hidden */
  :root:not([data-lang=zh]) .zh, :root[data-lang=zh] .en {{ display:none !important; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink);
         font-family:"Segoe UI","Microsoft YaHei",sans-serif; font-size:16px; line-height:1.75;
         -webkit-font-smoothing:antialiased; }}
  a {{ color:inherit; text-decoration:none; }}
  a:hover {{ color:var(--accent-text); }}
  a:focus-visible, button:focus-visible {{ outline:3px solid var(--accent); outline-offset:4px; }}

  /* starry header: always night, like the homepage opening */
  .sky {{ position:relative; overflow:hidden; color:#f3f0e6;
         background:radial-gradient(ellipse 80% 70% at 80% 20%,#141a33 0,transparent 70%),
                    radial-gradient(ellipse 60% 60% at 5% 100%,#0f1a1c 0,transparent 70%),#05060d; }}
  .sky canvas {{ position:absolute; inset:0; width:100%; height:100%; display:block; }}
  .sky-inner {{ position:relative; max-width:1080px; margin:0 auto; padding:22px 24px 56px; }}
  .topbar {{ display:flex; justify-content:space-between; align-items:center; gap:16px; flex-wrap:wrap; }}
  .topbar-right {{ display:flex; align-items:center; gap:18px; }}
  .wordmark {{ font-size:16px; font-weight:600; letter-spacing:2px; color:#f6f3ea; }}
  .wordmark span.dot {{ color:#f0cf8a; margin:0 8px; font-weight:400; }}
  .home {{ font-size:15px; color:#dcdff0; border-bottom:1px solid #ffffff40; padding-bottom:2px; }}
  .sky a:hover {{ color:#f0cf8a; }}
  .lang {{ display:flex; align-items:center; gap:4px; padding:3px 6px; border:1px solid #ffffff2e;
          background:#ffffff0d; border-radius:2px; font-size:13px; }}
  .lang button {{ font:inherit; border:0; background:transparent; color:#a9afc6; cursor:pointer;
                 padding:5px 7px; min-width:36px; min-height:30px; }}
  .lang button[aria-pressed=true] {{ color:#fff; font-weight:700; box-shadow:inset 0 -2px #f0cf8a; }}
  .lang > span {{ color:#4a5070; }}
  .eyebrow {{ font-size:12px; letter-spacing:1.6px; font-weight:600; margin:0; }}
  .sky .eyebrow {{ color:#c9cde6; letter-spacing:3px; margin-top:64px; }}
  h1 {{ font-family:Georgia,"Songti SC","SimSun",serif; font-weight:400; color:#f6f3ea;
       font-size:clamp(38px,5vw,64px); line-height:1.15; letter-spacing:-1.5px; margin:18px 0 16px; }}
  :root[data-lang=zh] h1 {{ letter-spacing:0; }}
  h1 em {{ font-style:normal; color:#f0cf8a; text-shadow:0 0 28px #f0cf8a40; }}
  .lede {{ color:#c4c8dc; font-size:18px; max-width:680px; margin:0; }}
  .meta {{ margin:20px 0 0; font-size:13px; letter-spacing:1px; color:#a9afc6; }}
  .meta b {{ color:#f6f3ea; font-weight:600; }}

  main {{ max-width:1080px; margin:0 auto; padding:0 24px; }}
  .stats {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:16px; margin:40px 0 0; }}
  .stat {{ background:var(--card); border:1px solid var(--card-line); padding:18px 22px; }}
  .stat > span {{ display:block; font-size:12px; line-height:1.45; letter-spacing:1.2px; color:var(--muted); text-transform:uppercase; }}
  .stat b {{ display:block; font:400 38px/1.2 Georgia,serif; margin-top:6px; }}
  .stat small {{ font:15px "Segoe UI",sans-serif; color:var(--muted); margin-left:4px; }}

  .section {{ display:grid; grid-template-columns:170px minmax(0,1fr); gap:32px;
             padding:52px 0; border-top:1px solid var(--line); margin-top:52px; }}
  .section + .section {{ margin-top:0; }}
  h2 {{ font-size:28px; font-weight:500; margin:0; }}

  .alerts {{ list-style:none; margin:0; padding:0; }}
  .alerts li {{ display:flex; flex-wrap:wrap; align-items:baseline; gap:6px 16px;
               padding:14px 0; border-bottom:1px solid var(--line); font-size:17px; }}
  .alerts li:first-child {{ padding-top:0; }}
  .alerts .name {{ font-weight:600; flex:1 1 220px; }}
  .alerts .chg {{ font:20px Georgia,serif; min-width:64px; }}
  .alerts .up .chg {{ color:var(--up); }}
  .alerts .dn .chg {{ color:var(--down); }}
  .alerts .vals {{ color:var(--muted); font-size:15px; }}
  .calm {{ margin:0; color:var(--muted); }}

  figure {{ margin:0; }}
  figure img {{ display:block; width:100%; height:auto; background:#fff; border:1px solid var(--card-line); }}
  figcaption {{ font-size:14px; color:var(--muted); margin-top:10px; }}
  .button {{ display:inline-flex; gap:28px; align-items:center; margin-top:24px; background:var(--btn-bg);
            color:var(--btn-fg); padding:13px 22px; font-size:15px; }}
  .button:hover {{ color:var(--btn-fg); background:var(--btn-hover); }}

  .archive {{ list-style:none; margin:0; padding:0; columns:2; column-gap:32px; }}
  .archive li {{ break-inside:avoid; border-bottom:1px solid var(--line); }}
  .archive a {{ display:flex; justify-content:space-between; padding:10px 0; font-size:16px; }}
  .archive a span {{ color:var(--muted); font-size:14px; }}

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
  @media (max-width:520px) {{
    .topbar-right {{ width:100%; justify-content:space-between; }}
  }}
  @media (max-width:420px) {{
    .stat {{ padding:14px 16px; }} .stat b {{ font-size:28px; }}
    .sky .eyebrow {{ margin-top:40px; }} .home {{ font-size:14px; }}
  }}
</style>
</head>
<body>
<header class="sky">
  <canvas aria-hidden="true"></canvas>
  <div class="sky-inner">
    <div class="topbar">
      <a class="wordmark" href="../">C<span class="dot">.</span><span class="en">PROJECTS</span><span class="zh">项目</span></a>
      <div class="topbar-right">
        <a class="home" href="../#projects"><span class="en">← Back to homepage</span><span class="zh">← 返回主页</span></a>
        <div class="lang" role="group" aria-label="Language / 语言">
          <button type="button" data-set-lang="en" lang="en" aria-pressed="true">EN</button><span aria-hidden="true">/</span><button type="button" data-set-lang="zh" lang="zh-CN" aria-pressed="false">中文</button>
        </div>
      </div>
    </div>
    <p class="eyebrow"><span class="en">PROJECT · GIS · AUTOMATION</span><span class="zh">项目 · GIS · 自动化</span></p>
    <h1><span class="en">Vancouver PM2.5 Weekly <em>Report</em></span><span class="zh">温哥华 PM2.5 <em>周报</em></span></h1>
    <p class="lede"><span class="en">Hourly PM2.5 from every Metro Vancouver and Lower Fraser Valley monitoring
    station, summarised each week and mapped. Stations whose 7-day mean shifts sharply from
    the week before are flagged.</span><span class="zh">汇总 Metro Vancouver 和菲沙河谷下游所有监测站的逐小时 PM2.5 数据，每周生成一份地图报告，并标出 7 天均值较上周变化明显的站点。</span></p>
    <p class="meta"><b><span class="en">{period}</span><span class="zh">{period_zh}</span></b> &nbsp;·&nbsp; <span class="en">UPDATED EVERY MONDAY</span><span class="zh">每周一更新</span></p>
  </div>
</header>
<main>
<div class="stats">
  <div class="stat"><span><span class="en">Network 7-day mean</span><span class="zh">全网 7 天均值</span></span><b>{net:.1f}<small>µg/m³</small></b></div>
  <div class="stat"><span><span class="en">Previous week</span><span class="zh">上周均值</span></span><b>{prev:.1f}<small>µg/m³</small></b></div>
  <div class="stat"><span><span class="en">Significant changes</span><span class="zh">显著变化站点</span></span><b>{n_anom}</b></div>
  <div class="stat"><span><span class="en">Days over {obj:g} µg/m³</span><span class="zh">超过 {obj:g} µg/m³ 的天数</span></span><b>{n_exc}</b></div>
</div>

<section class="section">
  <div class="section-heading"><h2><span class="en">This week</span><span class="zh">本周异常</span></h2></div>
  <div>{alerts}</div>
</section>

<section class="section">
  <div class="section-heading"><h2><span class="en">Station map</span><span class="zh">站点地图</span></h2></div>
  <div><figure>
    <a href="latest.png" target="_blank" rel="noopener"><img src="latest.png" alt="Map of 7-day mean PM2.5 at each monitoring station, with week-over-week change"></a>
    <figcaption><span class="en">Colour shows the 7-day mean; triangles mark significant increases (▲) or decreases (▼). Click the map to open it full size.</span><span class="zh">颜色表示 7 天均值，三角形表示显著上升（▲）或下降（▼）。点击地图可查看大图。地图和 PDF 报告为英文。</span></figcaption>
  </figure>
  <a class="button" href="{pdf}"><span><span class="en">Download full PDF report</span><span class="zh">下载完整 PDF 报告</span></span><span>↘</span></a></div>
</section>

<section class="section">
  <div class="section-heading"><h2><span class="en">Past reports</span><span class="zh">往期报告</span></h2></div>
  <ul class="archive">{archive}</ul>
</section>

<section class="section notes">
  <div class="section-heading"><h2><span class="en">About the data</span><span class="zh">数据说明</span></h2></div>
  <div>
    <p class="en"><b>Anomaly rule.</b> The 7-day mean changes by at least {pct:.0%} and at least {absd:g} µg/m³
    from the previous 7 days, with ≥{comp:.0%} valid hours in both weeks.</p>
    <p class="zh"><b>异常规则。</b>7 天均值与前 7 天相比，变化至少 {pct:.0%}，且至少 {absd:g} µg/m³；两周的有效小时数都需达到 {comp:.0%} 以上。</p>
    <p class="en"><b>Data.</b> BC Ministry of Environment &amp; Climate Change Strategy / Metro Vancouver,
    unverified real-time hourly data. Basemap: Esri, HERE, Garmin, © OpenStreetMap contributors.</p>
    <p class="zh"><b>数据来源。</b>BC 省环境与气候变化战略部 / Metro Vancouver 发布的未经校验的实时逐小时数据。底图：Esri、HERE、Garmin、© OpenStreetMap 贡献者。</p>
  </div>
</section>

<footer><span><span class="en">Colin · PM2.5 Weekly Report</span><span class="zh">陈昊哲 · PM2.5 周报</span></span><a href="../"><span class="en">Homepage ↑</span><span class="zh">返回主页 ↑</span></a></footer>
</main>
<script>
/* Language switch: same setting as the homepage, remembered in this browser. */
(function () {{
  var titles = {{en: 'PM2.5 Weekly Report · Colin', zh: 'PM2.5 周报 · 陈昊哲'}};
  function apply(l) {{
    var d = document.documentElement;
    d.setAttribute('data-lang', l); d.lang = l === 'zh' ? 'zh-CN' : 'en'; document.title = titles[l];
    document.querySelectorAll('[data-set-lang]').forEach(function (b) {{
      b.setAttribute('aria-pressed', String(b.getAttribute('data-set-lang') === l)); }});
  }}
  apply(document.documentElement.getAttribute('data-lang') === 'zh' ? 'zh' : 'en');
  document.querySelectorAll('[data-set-lang]').forEach(function (b) {{
    b.addEventListener('click', function () {{
      var l = b.getAttribute('data-set-lang'); apply(l);
      try {{ localStorage.setItem('profile-language', l); }} catch (e) {{}}
    }});
  }});
}})();
/* Twinkling stars in the header (static under reduced motion, paused off screen). */
(function () {{
  var canvas = document.querySelector('.sky canvas');
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext('2d'), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tints = ['#ffffff', '#ffffff', '#dfe8ff', '#fff1d6'], stars = [], w = 0, h = 0, run = false, raf = 0;
  function seed() {{
    var dpr = Math.min(2, devicePixelRatio || 1), b = canvas.getBoundingClientRect();
    w = b.width; h = b.height; canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    stars = [];
    for (var i = 0, n = Math.min(400, Math.round(w * h / 2300)); i < n; i++) {{
      var bright = Math.random() < 0.07;
      stars.push({{x: Math.random() * w, y: Math.random() * h, r: bright ? 1.2 + Math.random() : 0.3 + Math.random() * 0.9,
                  a: bright ? 0.9 : 0.25 + Math.random() * 0.6, s: 0.4 + Math.random() * 1.6,
                  p: Math.random() * 6.283, c: tints[Math.floor(Math.random() * tints.length)], bright: bright}});
    }}
  }}
  function draw(t) {{
    ctx.clearRect(0, 0, w, h);
    stars.forEach(function (s) {{
      var tw = still ? 1 : 0.6 + 0.4 * Math.sin(t / 1000 * s.s + s.p);
      ctx.globalAlpha = s.a * tw; ctx.fillStyle = s.c;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.283); ctx.fill();
      if (s.bright) {{
        var g = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r * 5);
        g.addColorStop(0, 'rgba(225,232,255,0.35)'); g.addColorStop(1, 'rgba(225,232,255,0)');
        ctx.globalAlpha = tw; ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r * 5, 0, 6.283); ctx.fill();
      }}
    }});
    ctx.globalAlpha = 1;
  }}
  function frame(t) {{ draw(t); raf = run ? requestAnimationFrame(frame) : 0; }}
  function set(on) {{ on = on && !still && !document.hidden;
    if (on && !run) {{ run = true; raf = requestAnimationFrame(frame); }}
    else if (!on) {{ run = false; cancelAnimationFrame(raf); draw(performance.now()); }} }}
  seed(); draw(0);
  var visible = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) {{ visible = e[0].isIntersecting; set(visible); }}).observe(canvas);
  document.addEventListener('visibilitychange', function () {{ set(visible); }});
  addEventListener('resize', function () {{ seed(); draw(performance.now()); }});
  set(true);
}})();
</script>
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
                     f'<span class="chg">{s["days_over_objective"]} <span class="en">d</span><span class="zh">天</span></span>'
                     f'<span class="vals"><span class="en">above {config.DAILY_OBJECTIVE:g} µg/m³ (BC 24-h objective)</span>'
                     f'<span class="zh">高于 {config.DAILY_OBJECTIVE:g} µg/m³（BC 省 24 小时目标值）</span></span></li>')
    alerts = (f'<ul class="alerts">{"".join(items)}</ul>' if items
              else '<p class="calm"><span class="en">No significant week-over-week changes this week.</span>'
                   '<span class="zh">本周没有显著的环比变化。</span></p>')

    pdfs = sorted(out_dir.glob("pm25-report-*.pdf"), reverse=True)
    archive = "".join(
        f'<li><a href="{p.name}">{p.stem.replace("pm25-report-", "")}<span>PDF ↗</span></a></li>'
        for p in pdfs)

    fmt = "%b %d, %Y"
    start = r.this_start + pd.Timedelta(hours=1)
    period = f"{start:{fmt}} – {r.end:{fmt}}".upper()
    period_zh = f"{start.year} 年 {start.month} 月 {start.day} 日 – {r.end.year} 年 {r.end.month} 月 {r.end.day} 日"
    (out_dir / "index.html").write_text(PAGE.format(
        period=period, period_zh=period_zh, net=st["this_mean"].mean(), prev=st["prev_mean"].mean(),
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
