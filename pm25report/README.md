# 温哥华 PM2.5 周报（自动化）

每周一自动执行：抓取 Metro Vancouver / 菲沙河谷下游监测网全部站点的逐小时 PM2.5 →
计算周均值和环比变化 → 生成 GIS 地图 PDF 报告 → 提交到 GitHub Pages 网站。

## 输出

| 文件 | 说明 |
|---|---|
| `pm25/index.html` | 网页：摘要卡片、异常列表、地图预览、历史报告存档 |
| `pm25/pm25-report-YYYY-MM-DD.pdf` | 3 页 PDF：①站点地图 ②各站统计表 ③近 14 天日均趋势 |
| `pm25/latest.pdf` / `latest.png` | 最新一期，链接地址固定，方便在网站其他页面引用 |
| `pm25/latest.json` | 机器可读的本周统计数据 |
| `data/pm25-hourly-YYYY-MM-DD.csv` | 每周的逐小时原始数据存档（数据源只保留约 30 天） |

## 异常规则（在 `pm25report/config.py` 中修改）

- **显著变化**：相邻两周平均浓度的绝对差超过季节性 P95 试行阈值（冬 2.81、春 2.89、夏 3.95、秋 5.71 µg/m³）。百分比变化仅供参考。
- 阈值基于 [ECCC NAPS](https://data-donnees.az.ec.gc.ca/data/air/monitor/national-air-pollution-surveillance-naps-program/) Mahon Park 站（100132）2020–2023 年小时数据，以周一 15:00 固定 PST 为结束点，对两周均有 ≥126/168 有效小时的 204 个相邻周变化，排除与 [BC TFEE 日期](https://open.canada.ca/data/en/dataset/77eeadf4-0c19-48bf-a47a-fa9eef01f409) 重叠的 13 个后算经验 P95（线性插值）。2024 年独立测试 45 个周变化中标记 2 个。阈值是全网暂用的北温单站试行筛查标准，非仪器故障/官方空气质量标准，其他站点和实时滚动窗口尚待单独校准。
- **数据不足**：任一周有效小时数不到 75%，不做判断。
- **超标日**：日均值 > 25 µg/m³（BC 省 24 小时目标值）的天数。
- 地图颜色使用固定分级，各周之间可以直接比较。

数据源：BC 省环境厅未经校验的实时数据
（`Hourly_Raw_Air_Data/Air_Quality/PM25.csv` 和 `bc_air_monitoring_stations.csv`）。

## 部署到你的 GitHub Pages 网站

本网站（colinchenxx-ai.github.io）从 `main` 分支根目录发布，报告直接放在仓库根目录。

1. 把以下文件和文件夹上传到仓库根目录：`.github/`、`pm25report/`、`pm25/`、`data/`、
   `run_report.py`、`requirements.txt`、`.gitignore`，以及修改过的 `content.js`。
2. 打开仓库的 **Actions** 页面，选择 “Weekly PM2.5 report”，点 **Run workflow** 先手动跑一次。
   （工作流文件里已经声明了 `contents: write`，可以把报告提交回仓库，不需要另外改设置。）
3. 报告地址：https://colinchenxx-ai.github.io/pm25/ ，首页的 Projects 栏目也有链接。

注意：
- 工作流每周都会往 GitHub 上的仓库提交新报告。如果你在本地也保存了一份网站文件，
  修改前先从 GitHub 拉取最新版本（推荐用 GitHub Desktop 克隆仓库），否则会覆盖掉自动生成的报告。
- 网站有 `.nojekyll` 文件，`data/` 里的 CSV 也会被公开访问。这些都是公开数据，没有影响。
- 定时任务失败时，GitHub 会发邮件通知你。如果数据源超过 48 小时没有更新，程序会主动报错，避免静默停更。

## 本地运行

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python run_report.py
```

常用参数：`--out <文件夹>`、`--no-basemap`（不下载底图）、
`--pm25 <本地csv> --stations <本地csv> --skip-freshness`（用保存的数据离线测试）。

底图使用 Esri World Gray Canvas（不需要 API key），图上已注明出处。
