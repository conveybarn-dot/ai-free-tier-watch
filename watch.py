#!/usr/bin/env python3
"""ai-free-tier-watch — 每天盯一批常用 AI 工具的免费额度与价格变没变。

只用 Python 标准库，零第三方依赖、零 API Key。

做法：
  1. 对每个 check=auto 的工具，抓取其官方价目页，去掉 HTML 标签后算哈希，
     与 snapshots/<工具 id>.txt 里的上一次快照比对。
  2. 快照不存在：首次建立快照，不算变化。
  3. 内容变了：记进 changes.md（日期、工具、变化前后摘录），并在当天简报里附一条
     X 帖子草稿（英文帖文 + 中文意思）。
  4. check=manual 的工具（价目页需登录、被反爬拦截或为 JS 渲染）不自动抓，
     列进简报的“人工核实清单”，等人工核对后手动改 tools.json 里的
     free_tier / paid_price / last_verified。

用法：
  python3 watch.py --check                 # 跑一次检查并生成当天简报
  python3 watch.py --check --only kimi,豆包  # 只查某一个或几个工具
  python3 watch.py --check --out digests/2026-11-29.md
  python3 watch.py --check --tools my-tools.json
"""

import argparse
import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.0.0"
DEFAULT_TOOLS = Path(__file__).resolve().parent / "tools.json"
DEFAULT_SNAPSHOTS = Path(__file__).resolve().parent / "snapshots"
DEFAULT_CHANGES = Path(__file__).resolve().parent / "changes.md"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

# ---------------------------------------------------------------------------
# 工具清单
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = {
    "id", "name", "name_en", "category", "category_en", "vendor",
    "free", "free_tier", "card_required", "paid_price",
    "pricing_url", "check", "last_verified", "notes",
}


def load_tools(path):
    """读取工具清单，校验每个工具的必填字段。"""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    tools = data["tools"] if isinstance(data, dict) else data
    for tool in tools:
        missing = REQUIRED_FIELDS - set(tool)
        if missing:
            raise ValueError(f"工具 {tool.get('id', '?')} 缺少字段：{sorted(missing)}")
        if tool["check"] not in ("auto", "manual"):
            raise ValueError(f"工具 {tool['id']} 的 check 必须是 auto 或 manual")
        if not tool["pricing_url"].startswith("https://"):
            raise ValueError(f"工具 {tool['id']} 的 pricing_url 必须是 https 链接")
    return tools


def pick_tools(tools, only):
    """按 id 或中文名只挑几个工具；不指定则全挑。"""
    if not only:
        return tools
    wanted = [w.strip() for w in only.split(",") if w.strip()]
    picked = [t for t in tools if t["id"] in wanted or t["name"] in wanted]
    unknown = [w for w in wanted
               if w not in {t["id"] for t in tools} | {t["name"] for t in tools}]
    if unknown:
        raise ValueError(f"找不到这些工具：{', '.join(unknown)}")
    return picked


# ---------------------------------------------------------------------------
# 抓取与比对
# ---------------------------------------------------------------------------

def fetch_text(url, timeout=20, retries=1):
    """抓一个网页的原始 HTML（可被测试替换）。

    价目页偶尔会因反爬返回 403（实测 Cursor 连续抓两次时出现过），
    遇到 403/429 或网络错误时等 5 秒重试一次，仍失败才报错。
    """
    import time

    last_error = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", "ignore")
        except (urllib.error.URLError, urllib.error.HTTPError,
                TimeoutError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(5)
    raise last_error


def html_to_text(page_html):
    """去掉 script/style/标签与多余空白，只留正文，方便比对。"""
    text = re.sub(r"<script[^>]*>.*?</script>", " ", page_html, flags=re.S | re.I)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def digest_of(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def diff_excerpt(old, new, window=120):
    """找出新旧正文第一个不一样的位置，前后各截一段，方便人一眼看懂变了哪。"""
    old_words = old.split(" ")
    new_words = new.split(" ")
    i = 0
    while i < min(len(old_words), len(new_words)) and old_words[i] == new_words[i]:
        i += 1
    old_part = " ".join(old_words[max(0, i - 10):i + 10])
    new_part = " ".join(new_words[max(0, i - 10):i + 10])
    return old_part[:window], new_part[:window]


def check_tool(tool, snapshots_dir):
    """检查一个工具。返回 dict：status 为 new / unchanged / changed / manual / error。"""
    if tool["check"] == "manual":
        return {"tool": tool, "status": "manual", "detail": "价目页需人工核实"}
    snap_path = Path(snapshots_dir) / f"{tool['id']}.txt"
    try:
        page = fetch_text(tool["pricing_url"])
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
        return {"tool": tool, "status": "error", "detail": f"抓取失败：{exc}"}
    text = html_to_text(page)
    if len(text) < 50:
        return {"tool": tool, "status": "error",
                "detail": "抓到的正文太短（可能被反爬或 JS 渲染），不做比对"}
    new_hash = digest_of(text)
    if not snap_path.exists():
        snap_path.write_text(text, encoding="utf-8")
        return {"tool": tool, "status": "new", "detail": "首次建立快照"}
    old_text = snap_path.read_text(encoding="utf-8")
    if digest_of(old_text) == new_hash:
        return {"tool": tool, "status": "unchanged", "detail": "与上次快照一致"}
    old_part, new_part = diff_excerpt(old_text, text)
    snap_path.write_text(text, encoding="utf-8")
    return {"tool": tool, "status": "changed", "detail": "价目页内容有变化",
            "before": old_part, "after": new_part}


# ---------------------------------------------------------------------------
# 简报与变化记录
# ---------------------------------------------------------------------------

def x_draft(tool, result):
    """给一次变化写 X 帖子草稿：英文帖文 + 中文意思。"""
    en = (
        f"🚨 {tool['name_en']} just changed its pricing page — "
        f"free tier / prices may have moved. "
        f"Before: \"{result.get('before', '')}\" → "
        f"After: \"{result.get('after', '')}\". "
        f"Check the official pricing page before you pay."
    )
    zh = (f"{tool['name']}的官方价目页今天变了，免费额度或价格可能动了，"
          f"下单前先去官方价目页核对一次。变化前后见当天简报。")
    return en, zh


def render_digest(results, when):
    """生成当天中文简报。"""
    changed = [r for r in results if r["status"] == "changed"]
    auto_total = sum(1 for r in results if r["tool"]["check"] == "auto")
    date_str = when.strftime("%Y-%m-%d")
    lines = [
        f"# 👀 AI 免费额度观察 — {date_str}",
        "",
        f"> 共检查 {len(results)} 个工具，其中自动盯 {auto_total} 个、"
        f"人工核实 {len(results) - auto_total} 个。"
        f"由 [ai-free-tier-watch](https://github.com/conveybarn-dot/ai-free-tier-watch) 生成"
        f"——只比对官方价目页，不编造、不追踪。",
        "",
    ]
    if changed:
        lines += [f"## ⚠️ 今日变化（{len(changed)} 个）", ""]
        for r in changed:
            tool = r["tool"]
            lines += [
                f"### {tool['name']}（{tool['name_en']}）",
                "",
                f"- 变化前：{r.get('before', '')}",
                f"- 变化后：{r.get('after', '')}",
                f"- 官方价目页：{tool['pricing_url']}",
                "",
                "X 帖子草稿（英文帖文）：",
                "",
                f"> {x_draft(tool, r)[0]}",
                "",
                f"中文意思：{x_draft(tool, r)[1]}",
                "",
            ]
    else:
        lines += ["## ✅ 今日无变化", "",
                  "自动盯的工具价目页与上次快照一致，没有发现免费额度或价格变动。",
                  "人工核实的工具见下方清单，改了请手动更新 tools.json。",
                  ""]
    lines += ["## 自动盯的结果", ""]
    for r in results:
        if r["tool"]["check"] != "auto":
            continue
        mark = {"new": "🆕", "unchanged": "✅", "changed": "⚠️",
                "error": "❌"}.get(r["status"], "❓")
        lines.append(f"- {mark} {r['tool']['name']}：{r['detail']}")
    lines += ["", "## 人工核实清单", "",
              "下面这些工具的价目页需登录、被反爬拦截或为 JS 渲染，程序不自动抓，"
              "请定期打开官方价目页核对，变了就改 tools.json 里的 free_tier / "
              "paid_price / last_verified：",
              ""]
    for r in results:
        if r["tool"]["check"] == "manual":
            lines.append(f"- {r['tool']['name']}（{r['tool']['name_en']}）："
                         f"{r['tool']['pricing_url']}")
    lines += ["", f"_由 ai-free-tier-watch 于 {when.strftime('%Y-%m-%d %H:%M')} UTC 生成。_"]
    return "\n".join(lines)


def record_changes(changed, changes_path, when):
    """把变化追加进 changes.md（不存在则新建并写表头）。"""
    path = Path(changes_path)
    if not path.exists():
        path.write_text(
            "# 📋 免费额度变化记录\n\n"
            "每次自动比对发现价目页变化，就记一条。只记官方价目页的实际变化，\n"
            "不记传闻、不记推测。\n\n",
            encoding="utf-8")
    with open(path, "a", encoding="utf-8") as f:
        for r in changed:
            tool = r["tool"]
            f.write(f"## {when.strftime('%Y-%m-%d')} — {tool['name']}\n\n")
            f.write(f"- 官方价目页：{tool['pricing_url']}\n")
            f.write(f"- 变化前：{r.get('before', '')}\n")
            f.write(f"- 变化后：{r.get('after', '')}\n\n")


# ---------------------------------------------------------------------------
# 命令行入口
# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="watch.py",
        description="每天盯一批 AI 工具的免费额度与价格变没变（中文简报）。")
    parser.add_argument("--check", action="store_true",
                        help="跑一次检查并生成当天简报")
    parser.add_argument("--tools", default=str(DEFAULT_TOOLS),
                        help="工具清单文件（默认 tools.json）")
    parser.add_argument("--out", default=None,
                        help="简报输出路径（默认 digests/YYYY-MM-DD.md）")
    parser.add_argument("--only", default=None,
                        help="只查某一个或几个工具，用逗号分隔，如 --only kimi,豆包")
    parser.add_argument("--snapshots-dir", default=str(DEFAULT_SNAPSHOTS),
                        help="快照目录（默认 snapshots/）")
    parser.add_argument("--changes", default=str(DEFAULT_CHANGES),
                        help="变化记录文件（默认 changes.md）")
    args = parser.parse_args(argv)

    if not args.check:
        parser.print_help()
        return 0

    tools = load_tools(args.tools)
    tools = pick_tools(tools, args.only)
    snapshots_dir = Path(args.snapshots_dir)
    snapshots_dir.mkdir(parents=True, exist_ok=True)

    results = [check_tool(t, snapshots_dir) for t in tools]
    changed = [r for r in results if r["status"] == "changed"]
    now = datetime.now(timezone.utc)

    out = Path(args.out) if args.out else (
        Path(__file__).resolve().parent / "digests" / f"{now:%Y-%m-%d}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_digest(results, now), encoding="utf-8")

    if changed:
        record_changes(changed, args.changes, now)

    n_new = sum(1 for r in results if r["status"] == "new")
    n_ok = sum(1 for r in results if r["status"] == "unchanged")
    n_err = sum(1 for r in results if r["status"] == "error")
    n_manual = sum(1 for r in results if r["status"] == "manual")
    print(f"检查了 {len(results)} 个工具："
          f"变化 {len(changed)} 个，首次快照 {n_new} 个，"
          f"无变化 {n_ok} 个，抓取失败 {n_err} 个，人工核实 {n_manual} 个。")
    print(f"简报已生成：{out}")
    if changed:
        print(f"变化已记入：{args.changes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
