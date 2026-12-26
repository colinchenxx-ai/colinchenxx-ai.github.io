"""Weekly PM2.5 report: fetch -> analyse -> map PDF -> web page.

Usage:
    python run_report.py                      # live data, writes to ./pm25 and ./data
    python run_report.py --out docs/pm25      # different output folder
    python run_report.py --pm25 PM25.csv --stations stations.csv   # offline files
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

import pandas as pd

from pm25report import config
from pm25report.analyze import check_freshness, clean_hourly, weekly_report
from pm25report.fetch import load_region_pm25
from pm25report.render import render_report
from pm25report.site import write_site


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.environ.get("REPORT_DIR", "pm25"),
                    help="folder served by GitHub Pages (default: pm25)")
    ap.add_argument("--data-dir", default="data", help="where weekly CSV snapshots are kept")
    ap.add_argument("--pm25", default=config.PM25_URL, help="PM25.csv URL or path")
    ap.add_argument("--stations", default=config.STATIONS_URL, help="stations CSV URL or path")
    ap.add_argument("--no-basemap", action="store_true", help="skip downloading map tiles")
    ap.add_argument("--skip-freshness", action="store_true",
                    help="don't fail when the data is old (for testing with saved files)")
    args = ap.parse_args()

    out_dir, data_dir = Path(args.out), Path(args.data_dir)
    out_dir.mkdir(parents=True, exist_ok=True); data_dir.mkdir(parents=True, exist_ok=True)

    raw = load_region_pm25(args.pm25, args.stations)
    hourly = clean_hourly(raw)
    if not args.skip_freshness:
        # Data timestamps are PST (UTC-8, no daylight saving).
        now_pst = pd.Timestamp.now(tz="UTC").tz_convert("Etc/GMT+8").tz_localize(None)
        check_freshness(hourly, now_pst)

    report = weekly_report(hourly)
    stamp = f"{report.end:%Y-%m-%d}"

    # Keep our own archive: the source only holds ~30 days.
    week = hourly[hourly["time"] > report.this_start]
    week.to_csv(data_dir / f"pm25-hourly-{stamp}.csv", index=False)

    pdf_name = f"pm25-report-{stamp}.pdf"
    render_report(report, out_dir / pdf_name, out_dir / "latest.png",
                  basemap=not args.no_basemap)
    shutil.copyfile(out_dir / pdf_name, out_dir / "latest.pdf")
    write_site(report, out_dir, pdf_name)

    # Console / GitHub Actions summary
    lines = [f"## PM2.5 weekly report ({report.this_start:%Y-%m-%d} → {stamp})", ""]
    if report.anomalies.empty and report.exceedances.empty:
        lines.append("No significant changes or objective exceedances.")
    for _, s in report.anomalies.iterrows():
        lines.append(f"- **{s['station']}**: {s['status']} {s['change']:+.2f} µg/m³ "
                     f"({s['prev_mean']:.1f} → {s['this_mean']:.1f} µg/m³)")
    for _, s in report.exceedances.iterrows():
        lines.append(f"- **{s['station']}**: {s['days_over_objective']} day(s) > "
                     f"{config.DAILY_OBJECTIVE:g} µg/m³")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(f"\nWrote {out_dir / pdf_name}, {out_dir / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
