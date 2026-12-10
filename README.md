# Colin 的个人网站

网址：https://colinchenxx-ai.github.io/

中英双语个人主页，默认显示英文，右上角可以切换中文。整个网站只用一幅背景画：梵高《星月夜》（公共领域作品，放在 `images/art`）。开场是这幅画加上左下角一个看星星的线条小人；往下是一整块从画上滑上来的毛玻璃面板。经历页和 PM2.5 页面用的是同一套设计。

网站一共三个页面：

- 主页：https://colinchenxx-ai.github.io/
- 经历页：https://colinchenxx-ai.github.io/experience/ （主页的“经历”栏目只放简短卡片，点“查看详情”跳到这里）
- PM2.5 周报：https://colinchenxx-ai.github.io/pm25/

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
| 开场大标题（你的名字） | `content.js` | 就是 `name`，英文版和中文版分别显示 |
| 名字下面那行身份（Environmental Engineer / 环境工程师） | `content.js` | `role`，写成 `""` 就不显示 |
| PM2.5 页面左上角和页脚的名字 | `pm25report/template.html` 和 `pm25/index.html` | 搜索 `Colin Chen`，两个文件都要改 |
| 开场名字上方的小标题 | `site.js` | 第 6 行（英文）和第 7 行（中文）里的 `welcome` |
| 按钮、栏目名、导航等界面文字 | `site.js` | 同上两行里的其他项，比如 `viewDetails`、`about`、`backToTop` |
| 经历页的内容（每段经历的全部文字、标签、照片） | `content.js` | 和主页共用 `experience: [ … ]`，改一处两个页面一起更新 |
| 经历页顶部的标题和小字 | `experience/experience.js` | 开头 `en:` 和 `zh:` 两行里的 `eyebrow`、`title`、`lede` |
| PM2.5 报告页的标题和说明 | `pm25report/template.html` | 普通的 HTML 文件，直接改里面的文字（`class="en"` 是英文，`class="zh"` 是中文）。改完要去 Actions 页面点 **Run workflow** 重新生成一次，或者等下周一自动更新 |

### `content.js` 的写法

- 一段文字里要换行，写 `\n`。
- 文字里要用英文双引号，写成 `\"`。
- 想加一条经历或项目：复制一整段 `{ … }`，贴在后面，两段之间用英文逗号 `,` 隔开。
- 某个栏目不想显示：把它写成 `[]`，栏目和导航会自动隐藏。
- `email` 留空 `""` 表示不公开邮箱。项目的 `url` 留空，就不显示项目链接。

### 新增一段经历

在 `content.js` 里找到 `experience: [`，复制一整段 `{ period: … }`。新经历想排在最前面就贴在最前面，两段之间用英文逗号 `,` 隔开。英文版和中文版要各加一段。每一项的意思：

| 字段 | 显示在哪里 | 说明 |
|---|---|---|
| `period` | 主页 + 经历页 | 时间，例如 `"June 2026 — August 2026"` |
| `title` | 主页 + 经历页 | 单位名称 |
| `subtitle` | 主页 + 经历页 | 职位 · 地点 |
| `summary` | 只在主页卡片 | 一句话概括；不写的话，主页自动用 `description` 的第一条 |
| `tags` | 只在经历页 | 标签，例如 `["AAS", "ICP-AES"]`；不需要就删掉这一行 |
| `description` | 只在经历页 | 详细内容。每条用 `\n• ` 开头会变成列表；`标题: 内容` 或 `标题：内容` 里的标题会自动加粗 |
| `photos` | 经历页（第一张也会作为主页卡片的小图） | 照片放进 `images` 文件夹，`ratio` 是宽 ÷ 高，`caption` 是图片说明；可以放多张，用逗号隔开 |

经历页会按顺序给每段经历编号（`#exp-1`、`#exp-2` …），主页的“查看详情”会直接跳到对应的那一段。

改坏了也不用担心：GitHub 会保留每一个历史版本。打开文件，点 **History**，就能看到并恢复以前的版本。

## 其他设置

- **背景画**：换成别的图片时，把新图片放进 `images/art`，再把 `styles.css` 和 `pm25report/template.html` 里的 `starry-night.webp` 改成新文件名。页脚的画作署名在 `site.js` 的 `artCredit`。
- **颜色和透明度**：在 `styles.css` 开头的 “tokens” 部分。`--sheet` 是面板的透明度（0.64，数字越大越不透明），`--yellow-top` / `--yellow-bottom` 是黄色按钮的颜色。
- **看星星的小人**：在 `index.html` 里 `class="stargazer"` 的那段 SVG，每一笔都有注释。
- **字体**：英文标题用 Source Serif 4，正文用 Source Sans 3，两套字体都放在 `fonts` 文件夹里，由网站自己提供（开源的 SIL OFL 字体，许可证文件也在同一个文件夹）。中文使用访客设备自带的黑体：苹果设备是苹方，Windows 是微软雅黑。字体设置在 `styles.css` 开头的 “fonts” 部分。

## PM2.5 周报

每周一早上 9 点（温哥华时间），GitHub Actions 会自动抓取数据、生成报告并发布到 https://colinchenxx-ai.github.io/pm25/ 。详细说明见 [pm25report/README.md](pm25report/README.md)。
