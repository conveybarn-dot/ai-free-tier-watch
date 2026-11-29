"""Smoke tests for ai-free-tier-watch — stdlib unittest only, no network.

Run:  python3 -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import watch  # noqa: E402


def _tool(tool_id="demo", name="演示工具", check="auto"):
    return {
        "id": tool_id, "name": name, "name_en": "Demo Tool",
        "category": "聊天对话", "category_en": "Chat & Assistants",
        "vendor": "Demo", "free": True,
        "free_tier": "免费版可用", "card_required": None,
        "paid_price": "Pro $10/月",
        "pricing_url": "https://example.com/pricing",
        "check": check, "last_verified": "2026-11-29",
        "notes": "测试用",
    }


class TestHtmlToText(unittest.TestCase):
    def test_strips_tags_and_scripts(self):
        page = ("<html><head><style>.x{color:red}</style></head><body>"
                "<script>var a = 1;</script><h1>Free $10/月</h1>"
                "<p>  Pro   计划 </p></body></html>")
        text = watch.html_to_text(page)
        self.assertIn("Free $10/月", text)
        self.assertIn("Pro 计划", text)
        self.assertNotIn("script", text)
        self.assertNotIn("color:red", text)
        self.assertNotIn("  ", text)

    def test_unescapes_entities(self):
        self.assertEqual(watch.html_to_text("<p>&yen;10 &amp; $5</p>"), "¥10 & $5")


class TestDiffExcerpt(unittest.TestCase):
    def test_finds_first_difference(self):
        old = "Free plan Pro $10 per month Basic plan"
        new = "Free plan Pro $20 per month Basic plan"
        before, after = watch.diff_excerpt(old, new)
        self.assertIn("$10", before)
        self.assertIn("$20", after)

    def test_identical_texts(self):
        before, after = watch.diff_excerpt("same text", "same text")
        self.assertEqual(before, after)


class TestCheckTool(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.snaps = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_first_run_creates_snapshot(self):
        original = watch.fetch_text
        watch.fetch_text = lambda url, timeout=20: (
            "<p>Free $10 per month with unlimited projects and team seats</p>")
        try:
            result = watch.check_tool(_tool(), self.snaps)
        finally:
            watch.fetch_text = original
        self.assertEqual(result["status"], "new")
        self.assertTrue((self.snaps / "demo.txt").exists())

    def test_unchanged(self):
        (self.snaps / "demo.txt").write_text(
            "Free $10 per month with unlimited projects and team seats",
            encoding="utf-8")
        original = watch.fetch_text
        watch.fetch_text = lambda url, timeout=20: (
            "<p>Free $10 per month with unlimited projects and team seats</p>")
        try:
            result = watch.check_tool(_tool(), self.snaps)
        finally:
            watch.fetch_text = original
        self.assertEqual(result["status"], "unchanged")

    def test_changed_records_before_after(self):
        (self.snaps / "demo.txt").write_text(
            "Free $10 per month with unlimited projects and team seats",
            encoding="utf-8")
        original = watch.fetch_text
        watch.fetch_text = lambda url, timeout=20: (
            "<p>Free $20 per month with unlimited projects and team seats</p>")
        try:
            result = watch.check_tool(_tool(), self.snaps)
        finally:
            watch.fetch_text = original
        self.assertEqual(result["status"], "changed")
        self.assertIn("$10", result["before"])
        self.assertIn("$20", result["after"])

    def test_manual_never_fetches(self):
        called = []
        original = watch.fetch_text
        watch.fetch_text = lambda url, timeout=20: called.append(url) or "<p>x</p>"
        try:
            result = watch.check_tool(_tool(check="manual"), self.snaps)
        finally:
            watch.fetch_text = original
        self.assertEqual(result["status"], "manual")
        self.assertEqual(called, [])

    def test_fetch_error_reported_not_crash(self):
        import urllib.error
        original = watch.fetch_text

        def _boom(url, timeout=20):
            raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
        watch.fetch_text = _boom
        try:
            result = watch.check_tool(_tool(), self.snaps)
        finally:
            watch.fetch_text = original
        self.assertEqual(result["status"], "error")


class TestDigestRendering(unittest.TestCase):
    def test_no_change_digest_is_honest(self):
        results = [
            {"tool": _tool("a", "工具甲"), "status": "unchanged",
             "detail": "与上次快照一致"},
            {"tool": _tool("b", "工具乙", check="manual"), "status": "manual",
             "detail": "价目页需人工核实"},
        ]
        md = watch.render_digest(results, datetime(2026, 11, 29, tzinfo=timezone.utc))
        self.assertIn("今日无变化", md)
        self.assertIn("工具甲", md)
        self.assertIn("工具乙", md)
        self.assertIn("人工核实清单", md)

    def test_change_digest_has_x_draft(self):
        results = [
            {"tool": _tool("a", "工具甲"), "status": "changed",
             "detail": "价目页内容有变化",
             "before": "Free $10", "after": "Free $20"},
        ]
        md = watch.render_digest(results, datetime(2026, 11, 29, tzinfo=timezone.utc))
        self.assertIn("今日变化", md)
        self.assertIn("X 帖子草稿", md)
        self.assertIn("工具甲", md)
        self.assertIn("$20", md)
        en, zh = watch.x_draft(_tool("a", "工具甲"), results[0])
        self.assertIn("Demo Tool", en)
        self.assertIn("工具甲", zh)


class TestRecordChanges(unittest.TestCase):
    def test_appends_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "changes.md"
            changed = [{"tool": _tool("a", "工具甲"), "status": "changed",
                        "before": "Free $10", "after": "Free $20"}]
            watch.record_changes(changed, path, datetime(2026, 11, 29,
                                                         tzinfo=timezone.utc))
            text = path.read_text(encoding="utf-8")
            self.assertIn("2026-11-29", text)
            self.assertIn("工具甲", text)
            self.assertIn("$20", text)


class TestToolsFile(unittest.TestCase):
    def test_default_tools_load(self):
        tools = watch.load_tools(
            str(Path(__file__).resolve().parent.parent / "tools.json"))
        self.assertGreaterEqual(len(tools), 35)
        ids = [t["id"] for t in tools]
        self.assertEqual(len(ids), len(set(ids)))  # id 不重复
        for tool in tools:
            self.assertTrue(tool["name"])
            self.assertTrue(tool["pricing_url"].startswith("https://"))
            self.assertIn(tool["check"], ("auto", "manual"))
            self.assertTrue(tool["last_verified"])
            self.assertTrue(tool["free_tier"])
            self.assertTrue(tool["paid_price"])

    def test_categories_cover_coding_office_search(self):
        tools = watch.load_tools(
            str(Path(__file__).resolve().parent.parent / "tools.json"))
        cats = {t["category"] for t in tools}
        for expected in ("编程", "办公效率", "AI 搜索", "聊天对话"):
            self.assertIn(expected, cats)

    def test_pick_only(self):
        tools = watch.load_tools(
            str(Path(__file__).resolve().parent.parent / "tools.json"))
        picked = watch.pick_tools(tools, "kimi,豆包")
        # 按 tools.json 里的顺序返回（豆包在前、Kimi 在后）
        self.assertEqual([t["id"] for t in picked], ["doubao", "kimi"])
        with self.assertRaises(ValueError):
            watch.pick_tools(tools, "不存在的工具")

    def test_both_auto_and_manual_present(self):
        tools = watch.load_tools(
            str(Path(__file__).resolve().parent.parent / "tools.json"))
        checks = {t["check"] for t in tools}
        self.assertEqual(checks, {"auto", "manual"})


if __name__ == "__main__":
    unittest.main()
