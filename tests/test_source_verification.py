"""照合記録の変更を一時ファイルで検査する。"""
from pathlib import Path
import tempfile
import unittest

from scripts import check_baseline as baseline


class SourceVerification(unittest.TestCase):
    def setUp(self):
        self.original = baseline.VERIFICATION.read_text(encoding="utf-8")
        self.editions = {row[0]: row[3] for row in baseline.rows_under(
            baseline.SOURCES, baseline.SOURCE_HEADER)}
        self.refs = {}
        for pid, _, _, sources in baseline.rows_under(baseline.PRINCIPLES, baseline.PRINCIPLE_HEADER):
            for source in sources.split(","):
                self.refs.setdefault(source.strip().split()[0], set()).add(pid)

    def errors(self, content):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "verification.md"
            path.write_text(content, encoding="utf-8")
            return baseline.check_verification(path, self.editions, self.refs)

    def test_current(self):
        self.assertEqual([], self.errors(self.original))

    def test_missing_duplicate_and_unknown(self):
        row = next(l for l in self.original.splitlines() if l.startswith("| SRC-WB |"))
        for replacement in ("", row + "\n" + row, row.replace("SRC-WB", "SRC-UNKNOWN")):
            self.assertTrue(self.errors(self.original.replace(row, replacement)))

    def test_scope_role_date_and_principles(self):
        for old, new in [("関連規格 | 公式概要", "直接根拠 | 公式概要"),
                         ("| 参考資料 |", "| 不明 |"), ("| 関連節本文 |", "| 不明 |"),
                         ("| 2026-12-26 |", "| 2026-02-30 |"), ("| P-16 |", "| P-99 |"),
                         ("| P-16 |", "| P-16, P-16 |")]:
            with self.subTest(new=new):
                self.assertIn(old, self.original)
                self.assertTrue(self.errors(self.original.replace(old, new, 1)))

    def test_edition(self):
        self.editions["SRC-METI-AI"] = "第1.1版"
        self.assertTrue(self.errors(self.original))

    def test_archived(self):
        self.refs["SRC-ISO15288"] = {"P-11"}
        self.assertTrue(self.errors(self.original))

    def test_urls(self):
        for value in ("-", "https://", "[判断記録](decisions/missing.md)"):
            self.assertFalse(baseline.valid_link(value))
        self.assertTrue(baseline.valid_link("https://www.qa4ai.jp/"))

    def test_bibliography_is_not_direct_evidence(self):
        changed = self.original.replace("参考資料 | 書誌・著者解説", "直接根拠 | 書誌・著者解説")
        self.assertTrue(any("SRC-WB" in e for e in self.errors(changed)))

    def test_excerpt_can_support_a_specific_claim(self):
        changed = self.original.replace("直接根拠 | 関連節本文", "直接根拠 | 公開抜粋", 1)
        self.assertNotEqual(changed, self.original)
        self.assertEqual([], self.errors(changed))

    def test_policy_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "decisions/0007-source-scope.md"
            target.parent.mkdir()
            for name in ("principles.md", "sources.md", "source-verification.md"):
                (root / name).write_text("[0007](decisions/0007-source-scope.md)", encoding="utf-8")
            self.assertTrue(baseline.check_source_policy(root))
            target.touch()
            self.assertEqual([], baseline.check_source_policy(root))
            (root / "sources.md").write_text("", encoding="utf-8")
            self.assertTrue(baseline.check_source_policy(root))

    def test_confirmation_date(self):
        self.assertFalse(baseline.valid_date("2026-02-29"))
        self.assertTrue(baseline.valid_date("2024-02-29"))
