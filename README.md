# Colin 的个人网站

网址：https://colinchenxx-ai.github.io/

中英双语个人主页，默认显示英文，右上角可以切换中文。开场是星空页面，开场以下的内容按访客的当地时间切换配色：白天（7:00–18:59）米白，晚上深蓝。

## 怎么修改文字（在 GitHub 网页上操作）

1. 打开 https://github.com/colinchenxx-ai/colinchenxx-ai.github.io
2. 点开要改的文件，点右上角的铅笔图标（Edit this file）。
3. 只改**英文双引号或单引号里面**的文字，引号、逗号、括号都不要动。
4. 改完点 **Commit changes…**，再点一次 **Commit changes**。
5. 等大约 1 分钟网站会自动更新。如果看到的还是旧内容，按 **Ctrl + F5** 刷新；浏览器缓存最多会让你多等约 10 分钟。

### 要改什么 → 改哪个文件

| 想改的内容 | 文件 | 位置 |
|---|---|---|
| 名字、一句话介绍、关于我、技能、教育、经历、项目、联系说明 | `content.js` | `en: { … }` 是英文版，`zh: { … }` 是中文版，两边要分别改 |
| 开场文字（Colin’s magical place 等） | `site.js` | 第 6 行（英文）和第 7 行（中文）里的 `welcome`、`openingOne`、`openingTwo`、`openingThree`、`openingCaption` |
| 按钮、栏目名、导航等界面文字 | `site.js` | 同上两行里的其他项，比如 `explore`、`about`、`backToTop` |
| PM2.5 报告页的标题和说明 | `pm25report/site.py` | `PAGE = """` 后面的 HTML 文字。改完要去 Actions 页面点 **Run workflow** 重新生成一次，或者等下周一自动更新 |

### `content.js` 的写法

- 一段文字里要换行，写 `\n`。
- 文字里要用英文双引号，写成 `\"`。
- 想加一条经历或项目：复制一整段 `{ … }`，贴在后面，两段之间用英文逗号 `,` 隔开。
- 某个栏目不想显示：把它写成 `[]`，栏目和导航会自动隐藏。
- `email` 留空 `""` 表示不公开邮箱。项目的 `url` 留空，就不显示项目链接。

改坏了也不用担心：GitHub 会保留每一个历史版本。打开文件，点 **History**，就能看到并恢复以前的版本。

## 其他设置

- **白天和晚上的切换时间**：在 `index.html` 开头那行 `h>=7&&h<19` 里，7 和 19 分别是白天开始和结束的小时。PM2.5 报告页在 `pm25report/site.py` 里也有同样的一行。
- **颜色**：在 `styles.css` 最后的 “Day / night theme” 部分。`:root[data-theme=day]` 是白天的颜色，`:root[data-theme=night]` 是晚上的颜色。

## PM2.5 周报

每周一早上 9 点（温哥华时间），GitHub Actions 会自动抓取数据、生成报告并发布到 https://colinchenxx-ai.github.io/pm25/ 。详细说明见 [pm25report/README.md](pm25report/README.md)。
