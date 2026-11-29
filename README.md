![AI 免费额度观察](assets/banner.png)

# 👀 AI 免费额度观察 | AI Free Tier Watch

> **English Summary:** A daily watcher for free tiers and prices of 42 popular AI tools, in Chinese. It compares official pricing pages against snapshots, logs every change, and writes a Chinese digest — plus a ready-to-post X draft for each change. Python stdlib only, no API keys.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Daily Check](https://github.com/conveybarn-dot/ai-free-tier-watch/actions/workflows/daily.yml/badge.svg)](https://github.com/conveybarn-dot/ai-free-tier-watch/actions/workflows/daily.yml)
[![Tools](https://img.shields.io/badge/tools-42-orange)](tools.json)
[![No API Key](https://img.shields.io/badge/API%20Key-not%20needed-brightgreen)](tools.json)

## 这是什么

AI 工具的免费额度说变就变：昨天还免费的东西，今天可能就缩水、涨价、改限制了。用 AI 工具的人最怕两件事：一是花了钱才发现免费版就够用，二是按旧价格做了预算结果账单变了。

这个项目每天盯着 **42 个常用 AI 工具**的官方价目页，变了就记一条、出一份中文简报，还附一条能直接发的 X 帖子草稿。

> **English Summary:** AI tools change their free tiers without warning. This project watches the official pricing pages of 42 popular AI tools every day, logs each change, and publishes a Chinese digest — with a ready-to-post X draft for every change.

## 功能特点

- **42 个工具，分 9 类**：聊天对话、AI 搜索、学习研究、编程、办公效率、视频剪辑、图片视频生成、设计、音乐语音，海外国内都有。
- **每天自动检查**：GitHub Actions 每天 00:00 UTC 跑一次，变了就记进 `changes.md`，没变也不打扰。
- **只比官方价目页**：每个事实都带官方价目页链接和核实日期，没来源的不写、不编。
- **变化直接出帖子**：每次变化附一条 X 帖子草稿（英文帖文 + 中文意思），能直接当海外账号的素材。
- **零依赖、零 Key**：Python 只用标准库，任何人 clone 下来就能跑。

> **English Summary:** 42 tools in 9 categories; daily automatic checks via GitHub Actions; every fact links to the official pricing page with a verification date; each change ships with a ready-to-post X draft; stdlib only, no API keys.

## 快速开始

小白照着下面 5 步做，3 分钟就能跑起来。

> **English Summary:** Five steps, three minutes, no experience needed.

### 第 1 步：确认你有 Python

打开终端（Windows 用命令提示符或 PowerShell，Mac 用终端），输入：

```bash
python3 --version
```

看到 `Python 3.10` 或更高的版本号就行。如果提示找不到 Python，先去 [python.org](https://www.python.org/downloads/) 下载安装，安装时勾选 "Add Python to PATH"。

### 第 2 步：下载这个项目

```bash
git clone https://github.com/conveybarn-dot/ai-free-tier-watch.git
cd ai-free-tier-watch
```

没有装 Git 的话，直接点仓库页面右上角绿色的 **Code** 按钮 → **Download ZIP**，解压后进文件夹也行。

### 第 3 步：跑一次检查

```bash
python3 watch.py --check
```

第一次跑会给 12 个能自动盯的工具各建一份快照，并生成当天简报：

```
检查了 42 个工具：变化 0 个，首次快照 12 个，无变化 0 个，抓取失败 0 个，人工核实 30 个。
简报已生成：digests/2026-11-29.md
```

### 第 4 步：看简报

打开 `digests/2026-11-29.md`，就是今天的中文简报：哪些工具变了、哪些没变、哪些要人工核实，一目了然。

### 第 5 步：让它每天自动跑（可选）

不用你做任何事。仓库里的 GitHub Actions 每天 00:00 UTC 自动跑一次，变化会自动提交回仓库。你也可以点仓库 **Actions** 标签页 → **Daily Free Tier Watch** → **Run workflow** 手动触发一次。

## 用法

> **English Summary:** One command for a daily check; options to check only some tools or use a custom list.

```bash
python3 watch.py --check                  # 跑一次检查并生成当天简报
python3 watch.py --check --only kimi,豆包  # 只查某一个或几个工具（id 或中文名）
python3 watch.py --check --out 我的简报.md  # 简报写到指定路径
python3 watch.py --check --tools my-tools.json  # 用自己的工具清单
python3 watch.py --help                   # 查看全部参数
```

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| `--check` | 跑一次检查并生成简报（不加这个只会显示帮助） | — |
| `--tools` | 工具清单文件 | `tools.json` |
| `--out` | 简报输出路径 | `digests/YYYY-MM-DD.md` |
| `--only` | 只查某几个工具，逗号分隔，如 `--only kimi,豆包` | 全部 42 个 |
| `--snapshots-dir` | 快照目录 | `snapshots/` |
| `--changes` | 变化记录文件 | `changes.md` |

## 盯的工具列表

共 42 个工具，核实日期全部是 **2026-11-29**。每个工具的免费额度与价格都来自其官方价目页（链接见 `tools.json`），价格随时会变，下单前请以官方页面为准。

> **English Summary:** 42 tools, all verified on 2026-11-29. Prices change often — always check the official page before paying.

### 怎么读这张表

- **自动盯**：价目页服务端 HTML 里含有价格内容，程序每天自动抓取比对。
- **人工核实**：价目页需登录、被反爬拦截或为 JS 渲染，程序不自动抓，请定期打开官方价目页核对，变了就改 `tools.json`。
- **绑卡**：多数工具的绑卡情况未在公开价目页写明，统一标注“未核实”，不猜。

### 聊天对话

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| ChatGPT | 免费版可用，消息限额；2026 年起美国免费档含广告 | Go $8/月；Plus $20/月；Pro $100、$200/月 | 自动盯 |
| Claude | 免费版可用（含联网搜索、记忆、文件创建） | Pro $20/月（年付 $17/月）；Max $100、$200/月 | 自动盯 |
| Gemini | Gemini 应用免费版可用 | Google AI Plus $4.99/月；AI Pro $19.99/月；AI Ultra $99.99、$199.99/月 | 人工核实 |
| Perplexity | 基础搜索不限量，Pro Search 每日少量 | Pro $20/月；Max $200/月；学生版 $10/月 | 人工核实 |
| DeepSeek | 网页和 App 全功能免费 | 仅 API 按量计费（deepseek-chat 输入 ¥1/百万 tokens、输出 ¥2） | 自动盯 |
| 豆包 | 免费服务持续保留 | 标准版 ¥68/月；加强版 ¥200/月；专业版 ¥500/月（2026-06-24 开卖） | 人工核实 |
| Kimi | 免费档 Adagio：Agent 用量约 6 个/月 | Andante ¥49/月；Moderato ¥99/月；Allegretto ¥199/月；Allegro ¥699/月 | 人工核实 |
| 通义千问 | 公开信息显示免费 | 未见公开付费档 | 人工核实 |
| 文心一言 | 2025-04-01 起全面免费；网页版 2026-06-25 起迁移为百度文心助手 | 无付费档 | 人工核实 |
| 智谱清言 | 有免费版 | 连续包月 ¥19/月；单月 ¥59/月；年卡 ¥399（App Store 内购价） | 人工核实 |
| 腾讯元宝 | 智能问答、文档处理、AI 创作全部免费 | 暂无付费会员 | 人工核实 |
| 讯飞星火 | 基础对话免费 | 连续包月 ¥15/月；连续包季 ¥36；新用户首月 ¥9.9（App Store 内购价） | 人工核实 |

### AI 搜索

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| 秘塔AI | AI 搜索免费，无广告 | 未见公开付费档 | 人工核实 |
| 纳米 AI 搜索 | 搜索免费，可切换多家大模型 | 未见公开付费档 | 人工核实 |

### 学习研究

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| NotebookLM | 免费版可用（用量有限） | NotebookLM Plus 包含在 Google AI Pro（$19.99/月）中 | 人工核实 |
| 豆包爱学 | 基础拍照搜题、作业批改、教学视频免费 | 未见公开付费档 | 人工核实 |

### 编程

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| Cursor | Hobby 免费版（限量补全与请求） | Pro $20/月；Ultra $200/月 | 自动盯 |
| Qoder | 体验版免费：300 Credits + 2 周 Pro 试用 | Pro ¥59/月（新客首月 ¥19.9）；Pro+ ¥169/月；Ultra ¥559/月 | 自动盯 |
| Trae | 国际版免费档：每月 5,000 次代码补全；国内版免费 | 国际版 Pro $20/月 | 人工核实 |
| 豆包 MarsCode | 基础补全与问答免费 | 产品线已并入 Trae 插件，独立权益不再演进 | 人工核实 |
| CodeBuddy | 新用户免费试用 Pro 两周：500 Credits + 每日 50 | 个人版 $10/月（含 1000 Credits + 每日 100） | 人工核实 |
| 通义灵码 | 社区版免费：基础代码补全与问答不计费 | 个人专业版每月 2,000 Credits（见 Qoder）；企业版 ¥29/人/月 | 人工核实 |

### 办公效率

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| Notion | 免费版可用 | Plus $10/用户/月；Business $20/用户/月 | 自动盯 |
| Gamma | 免费 400 个一次性积分（不是每月续） | Plus $10/月；Pro $20/月 | 人工核实 |
| Otter.ai | 免费版：每月 300 分钟转录 | Pro $16.99/月（年付约 $8.33/月） | 自动盯 |
| WPS AI | 有免费体验（具体额度未核实） | 未核实，以官网购买页为准 | 人工核实 |
| 飞书 | 基础版免费 | 未核实，以官网为准 | 人工核实 |
| 腾讯文档 AI | 基础文档免费 | 未核实，以官网为准 | 人工核实 |
| Work Buddy | 免费试用 + Credits 计量 | 企业版 $40/座席/月 | 人工核实 |

### 视频剪辑

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| CapCut | 免费版：剪辑、自动字幕、基础模板免费 | CapCut Pro 约 $9.99/月（年付约 $89.99/年） | 自动盯 |
| 剪映 | 基础剪辑免费，导出 1080P 无水印 | VIP 连续包月 ¥25/月；SVIP 连续包月 ¥45–59/月，连续包年 ¥499/年 | 人工核实 |
| 必剪 | 基础剪辑免费 | 未核实，以官网/App 内为准 | 人工核实 |
| Descript | 免费版：每月 1 小时转录 | Hobbyist $12/人/月（按年付）；Creator $24/人/月（按年付） | 自动盯 |

### 图片视频生成

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| Midjourney | 无免费版（需订阅后使用） | Basic $10/月；Standard $30/月；Pro $60/月；Mega $120/月 | 人工核实 |
| Runway | 免费版：125 积分（一次性） | Standard $12/用户/月起（按年付，月付 $15） | 自动盯 |
| 即梦AI | 每天登录领积分（约 60 分/天，当天清零） | 基础 ¥69/月（首月 ¥33）；标准 ¥199/月；高级 ¥998/月；超级 ¥4299/月 | 自动盯 |
| 可灵AI | 免费版：每天 66 积分（24 小时过期） | Standard $10/月；Pro $37/月；Premier $92/月；Ultra $180/月 | 人工核实 |

### 设计

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| Canva | 免费版可用 | Pro $15/月（年付 $120/年）；Teams $10/人/月 | 人工核实 |
| 稿定 AI | 有免费体验（具体额度未核实） | 未核实，以官网为准 | 人工核实 |
| 美图 AI | 未核实 | 未核实，以官网/App 内为准 | 人工核实 |

### 音乐语音

| 工具 | 免费版 | 付费起价 | 盯法 |
| --- | --- | --- | --- |
| Suno | 免费版：每天 50 积分（约 10 首歌） | Pro $10/月；Premier $30/月 | 人工核实 |
| ElevenLabs | 免费版：每月 10,000 字符 | Starter $5/月；Creator $22/月；Pro $99/月 | 自动盯 |

## 变化怎么记

> **English Summary:** How changes are detected and recorded.

- **自动盯的工具**：每天抓官方价目页，去掉 HTML 标签后算哈希，和 `snapshots/<工具 id>.txt` 里的上一次快照比对。内容变了，就把变化前后各截一段记进 `changes.md`，并在当天简报里附一条 X 帖子草稿。
- **第一次跑**：没有快照时先建快照，不算变化（不然第一天会把 12 个工具全记成“变了”）。
- **抓不到的页面**：正文太短（可能被反爬或 JS 渲染）时不做比对，记一次“抓取失败”，不编数据。
- **人工核实的工具**：程序不自动抓。定期打开官方价目页核对，变了就手动改 `tools.json` 里的 `free_tier` / `paid_price` / `last_verified`。

## 示例输出

下面是今天真实跑出来的简报原文摘录（`digests/2026-11-29.md`，第一次跑，12 个工具建快照，无变化）：

> **English Summary:** Real output from today's first run.

```markdown
# 👀 AI 免费额度观察 — 2026-11-29

> 共检查 42 个工具，其中自动盯 12 个、人工核实 30 个。

## ✅ 今日无变化

自动盯的工具价目页与上次快照一致，没有发现免费额度或价格变动。

## 自动盯的结果

- 🆕 ChatGPT：首次建立快照
- 🆕 Claude：首次建立快照
- 🆕 DeepSeek：首次建立快照
- 🆕 Cursor：首次建立快照
- 🆕 Qoder：首次建立快照
- 🆕 Notion：首次建立快照
- 🆕 Otter.ai：首次建立快照
- 🆕 CapCut：首次建立快照
- 🆕 Descript：首次建立快照
- 🆕 Runway：首次建立快照
- 🆕 即梦AI：首次建立快照
- 🆕 ElevenLabs：首次建立快照
```

有变化时，简报会多出“今日变化”一节，每条变化附 X 帖子草稿，例如（模拟演示）：

```markdown
### Cursor（Cursor）

- 变化前：… Ultra $200 /month …
- 变化后：… Ultra $250 /month …

X 帖子草稿（英文帖文）：

> 🚨 Cursor just changed its pricing page — free tier / prices may have moved. …

中文意思：Cursor 的官方价目页今天变了，免费额度或价格可能动了，下单前先去官方价目页核对一次。
```

## 如何添加新工具

给大神看的。加一个工具只要两步，不用改代码：

> **English Summary:** Add a tool in two steps, no code changes.

### 第 1 步：在 tools.json 里加一条

每个工具是一个 JSON 对象，字段如下（全部必填，`card_required` 和 `free` 未核实时填 `null`）：

| 字段 | 说明 |
| --- | --- |
| `id` | 英文标识，小写字母数字，如 `kimi`；快照文件就叫 `<id>.txt` |
| `name` / `name_en` | 中文名 / 英文名 |
| `category` / `category_en` | 分类（中文 / 英文），如 `编程` / `Coding` |
| `vendor` | 厂商，如 `月之暗面` |
| `free` | 有没有免费版：`true` / `false`，未核实填 `null` |
| `free_tier` | 免费额度是多少，未核实就写“未核实” |
| `card_required` | 免费版要不要绑卡：`true` / `false`，未核实填 `null` |
| `paid_price` | 付费价格，未核实就写“未核实（以官网为准）” |
| `pricing_url` | 官方价目页链接，必须是 `https://` 开头 |
| `check` | `auto`（服务端 HTML 含价格内容，可自动比对）或 `manual`（需登录、被反爬或 JS 渲染，只能人工核实） |
| `last_verified` | 最后核实日期，如 `2026-11-29` |
| `notes` | 备注，如合并、首月价、暂缓开放等需要提醒的事 |

### 第 2 步：跑一次检查

```bash
python3 watch.py --check --only 新工具的id
```

- `check=auto` 的工具会立刻建快照，第二天起正式开始比对。
- `check=manual` 的工具会出现在简报的“人工核实清单”里。
- 判断 `check` 该填什么：先用浏览器打开价目页，再用 `curl` 抓一次（或直接看 `watch.py` 的抓取结果），服务端 HTML 里能看到价格数字就填 `auto`，看不到就填 `manual`，不要硬填 `auto`。

## 快照比对逻辑（给大神看的）

> **English Summary:** How the snapshot comparison works under the hood.

- `fetch_text()` 用 `urllib` 带浏览器 User-Agent 抓价目页，超时 20 秒。
- `html_to_text()` 去掉 `<script>` / `<style>` / 全部标签，做 HTML 实体解码，压缩空白，只留正文再算 SHA-256。
- 比对的是**整页正文哈希**，不是某个价格数字：价目页任何文字变动都会触发“变化”，宁可误报、不可漏报；误报时人看一眼变化前后的摘录就能判断。
- `diff_excerpt()` 找出新旧正文第一个不一样的词，前后各截 10 个词，写进简报和 `changes.md`。
- 快照存在 `snapshots/<id>.txt`，是纯文本正文，不是原始 HTML，方便直接打开看。

## 自动运行

> **English Summary:** GitHub Actions runs the check daily and commits the results.

`.github/workflows/daily.yml`：每天 00:00 UTC 跑一次，也可以在仓库 **Actions** 标签页手动触发。每次运行后自动提交 `digests/`、`changes.md`、`snapshots/` 三处改动。

## 测试

> **English Summary:** 16 tests, stdlib unittest, no network.

```bash
python3 -m unittest discover -s tests -v
```

测试用标准库 `unittest`，不依赖网络（抓取函数用本地样例数据替换），覆盖：HTML 去标签、变化前后摘录、首次快照建立、无变化、有变化、人工核实不抓取、抓取失败不崩溃、简报渲染（有变化/无变化）、X 帖子草稿、变化记录追加、工具清单字段校验、分类覆盖、`--only` 过滤。

## 项目结构

> **English Summary:** Project layout.

```
ai-free-tier-watch/
├── watch.py                  # 主程序（标准库 only）
├── tools.json                # 工具清单（42 个工具，含来源与核实日期）
├── changes.md                # 变化记录（自动追加，首次运行后生成）
├── snapshots/                # 价目页正文快照（自动盯的 12 个工具各一份）
├── digests/                  # 每天的中文简报
│   └── 2026-11-29.md
├── assets/banner.png         # README 顶部横幅图
├── tests/test_smoke.py       # 冒烟测试（stdlib unittest）
├── .github/workflows/daily.yml  # 每天 00:00 UTC 自动跑
├── README.md
├── LICENSE                   # MIT
└── .gitignore
```

## 参与贡献

> **English Summary:** Contributions welcome — especially new tools and corrections.

欢迎提 Issue 或 PR：

- **加新工具**：按上面“如何添加新工具”在 `tools.json` 里加一条，附上官方价目页链接和核实日期。
- **纠错**：某个工具的免费额度或价格写错了、变了，请直接改 `tools.json` 并更新 `last_verified`。
- **改代码**：先跑通测试（`python3 -m unittest discover -s tests -v`），再提交。

## 开源协议

> **English Summary:** MIT License.

MIT License，详见 [LICENSE](LICENSE)。

## 免责

价格随时会变。本项目只记录官方价目页的**变化**，`tools.json` 里的价格是某一天核实的人工快照，下单、订阅前请以官方价目页为准。

> **English Summary:** Prices change often. This project tracks changes on official pricing pages; the prices in tools.json are a snapshot from a single verification date. Always check the official page before paying.
