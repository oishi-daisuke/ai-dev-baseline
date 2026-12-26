"""配布したプロジェクトの通常モードで検査する。"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INIT = ROOT / "skills/baseline-kickoff/scripts/init_project.py"


def cli(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, encoding="utf-8")


class ProjectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs = self.root / "docs"
        self.trace = self.docs / "traceability.md"
        self.nfr = self.docs / "nfr-grade-mapping.md"
        result = cli(INIT, self.root, "--agents-md")
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in self.docs.glob("*.md"):
            self.replace(path, "（例）", "", required=False)
        self.replace(self.docs / "requirements.md", "| 候補 |", "| 承認 |")
        self.replace(self.nfr,
                     "未決定の理由を書く | 必要な情報を書く | 見直しの条件を書く",
                     "部門未確定 | 対象人数 | 契約締結時に再評価する")

    def replace(self, path, old, new, required=True):
        text = path.read_text(encoding="utf-8")
        if required:
            self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def check(self, failure=None):
        result = cli(self.root / "scripts/check_trace.py")
        self.assertEqual(result.returncode, int(bool(failure)), result.stdout + result.stderr)
        self.assertFalse(result.stderr)
        if failure:
            self.assertIn(failure, result.stdout)

    def test_approval_revision_warning_only(self):
        for name in ("AGENTS.md", "docs/human-approval.md", "docs/requirements.md"):
            path = self.root / name
            current = path.read_text(encoding="utf-8")
            self.assertIn("承認規則の改訂 1", current)
            for marker in ("", "承認規則の改訂 0", "承認規則の改訂 2"):
                with self.subTest(name=name, marker=marker):
                    path.write_text(current.replace("承認規則の改訂 1", marker), encoding="utf-8")
                    before = path.read_bytes()
                    result = cli(INIT, self.root, "--agents-md", "--diff")
                    self.assertEqual(result.returncode, 0, result.stdout)
                    self.assertIn("WARN: " + name + " 承認規則の改訂", result.stdout)
                    self.assertIn("CHANGELOG.md", result.stdout)
                    self.assertEqual(before, path.read_bytes())
            path.write_text(current, encoding="utf-8")
        result = cli(INIT, self.root, "--agents-md", "--diff")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("WARN:", result.stdout)

    def test_claude_rules_survive_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(cli(INIT, root).returncode, 0)
            path = root / "CLAUDE.md"
            self.replace(path, "承認規則の改訂 1", "独自の承認手順")
            before = path.read_bytes()
            result = cli(INIT, root, "--diff")
            self.assertEqual(result.returncode, 0)
            self.assertIn("WARN: CLAUDE.md", result.stdout)
            self.assertEqual(cli(INIT, root).returncode, 0)
            self.assertEqual(before, path.read_bytes())

    def test_pending_fields(self):
        original = self.nfr.read_text(encoding="utf-8")
        valid = "部門未確定 | 対象人数 | 契約締結時に再評価する"
        self.check()
        for index, field in enumerate(("未決定の理由", "必要な情報", "見直しの条件")):
            for missing in ("", "-", "未定", "未確認", "tBd", "TODO", "Pending", field + "を書く"):
                with self.subTest(field=field, missing=missing):
                    cells = valid.split(" | ")
                    cells[index] = missing
                    self.nfr.write_text(original.replace(valid, " | ".join(cells), 1), encoding="utf-8")
                    self.check(f"A.1 の「{field}」")

    def test_pending_optional_for_excluded(self):
        self.replace(self.nfr, "未定 | - | 部門未確定 | 対象人数 | 契約締結時に再評価する",
                     "対象外 | - | 契約範囲外 | - |  ")
        self.check()

    def test_six_column_mapping(self):
        self.replace(self.nfr, "理由、現時点の内容 | 必要な情報 | 見直しの条件 |",
                     "理由、現時点の内容 |")
        self.replace(self.nfr, "|---|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|")
        self.replace(self.nfr, "部門未確定 | 対象人数 | 契約締結時に再評価する",
                     "部門未定。対象人数の確定後に見直す")
        before = self.nfr.read_bytes()
        self.check()
        self.assertEqual(cli(INIT, self.root, "--agents-md").returncode, 0)
        self.assertEqual(before, self.nfr.read_bytes())
        self.replace(self.nfr, "対象人数の確定後に見直す", "情報不足")
        self.check("見直しの条件")

    def test_development_profile(self):
        record = self.docs / "development/ds-930.md"
        opt = ("--agents-md", "--development-profile", "ds-930")
        self.assertFalse(record.exists())
        catalog = self.root / "scripts/nfr-catalog.txt"
        before = (catalog.read_bytes(), self.nfr.read_bytes())
        self.assertEqual(cli(INIT, self.root, *opt, "--diff").returncode, 1)
        self.assertFalse(record.exists())
        self.assertEqual(cli(INIT, self.root, *opt).returncode, 0)
        self.assertEqual(before, (catalog.read_bytes(), self.nfr.read_bytes()))
        self.assertIn("第1.0版", record.read_text(encoding="utf-8"))
        self.replace(record, "未決定", "確認中")
        self.assertEqual(cli(INIT, self.root, *opt).returncode, 0)
        self.assertIn("確認中", record.read_text(encoding="utf-8"))
        self.assertEqual(cli(INIT, self.root, *opt, "--diff").returncode, 0)
        self.replace(record, "| E |", "| X |")
        self.assertEqual(cli(INIT, self.root, "--agents-md", "--diff").returncode, 1)
        self.check()

    def test_ds930_structure_preserves_decisions(self):
        opt = ("--agents-md", "--development-profile", "ds-930")
        self.assertEqual(cli(INIT, self.root, *opt).returncode, 0)
        record = self.docs / "development/ds-930.md"
        original = record.read_text(encoding="utf-8")
        rows = [row for row in original.splitlines() if row.startswith(("| 1.", "| 2."))]
        self.assertEqual(len(rows), 16)
        for key in ("2.1", "2.2", "2.3.5", "2.3.6", "2.3.7"):
            self.assertTrue(any(row.startswith(f"| {key} |") for row in rows))
        edited = original.replace(" | - |", " | PR #42 |")
        record.write_text(edited, encoding="utf-8")
        self.assertEqual(cli(INIT, self.root, *opt, "--diff").returncode, 0)
        for old, new in [(rows[0], ""), (rows[-1], rows[-1] + "\n" + rows[-1]),
                         ("第1.0版", "第0.9版"), ("## 判断が必要な差異", "")]:
            with self.subTest(old=old):
                changed = original.replace(old, new)
                record.write_text(changed, encoding="utf-8")
                result = cli(INIT, self.root, *opt, "--diff")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("ds-930.md", result.stdout)
                self.assertEqual(record.read_text(encoding="utf-8"), changed)

    def test_profile_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for opt in (("--development-profile", "unknown"), ("--development-profile",)):
                self.assertEqual(cli(INIT, root, *opt).returncode, 2)
                self.assertFalse(list(root.iterdir()))
            self.assertEqual(cli(INIT, root, "--development-profile=ds-930").returncode, 0)
            self.assertTrue((root / "CLAUDE.md").is_file())
            self.assertTrue((root / "docs/development/ds-930.md").is_file())
            self.assertEqual(cli(INIT, root, "--diff").returncode, 0)

    def test_fresh(self):
        self.check()

    def test_empty_verified(self):
        self.replace(self.trace, "| - | - | - | - | - | - | - | 未着手 |", "| | | | | | | | 検証済 |")
        self.check("空欄")

    def test_duplicate(self):
        with self.trace.open("a", encoding="utf-8") as f:
            f.write("| REQ-001 | - | - | - | - | - | - | - | 見送り |\n")
        self.check("重複")

    def test_deferred_only_in_trace(self):
        self.replace(self.trace, "| 未着手 |", "| 見送り |")
        self.check("見送り")

    def test_missing_catalog(self):
        (self.root / "scripts/nfr-catalog.txt").unlink()
        self.check("nfr-catalog.txt")

    def test_missing_document(self):
        self.nfr.unlink()
        self.check("nfr-grade-mapping.md")

    def test_default_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(cli(INIT, root).returncode, 0)
            self.assertTrue((root / "CLAUDE.md").is_file())
            self.assertEqual(cli(INIT, root, "--diff").returncode, 0)
            self.assertEqual(cli(root / "scripts/check_trace.py", "--template").returncode, 0)
            self.assertEqual(cli(root / "scripts/check_trace.py").returncode, 1)

    def test_catalog(self):
        self.replace(self.nfr, "A.2 | 可用性 | 耐障害性", "A.1 | 可用性 | 継続性")
        self.check("A.2")

    def test_blank_refs(self):
        self.replace(self.nfr, "未定 | - |", "対象 |  |")
        self.check("対応する要件")

    def test_verified(self):
        (self.docs / "architecture.md").write_text("## 認可", encoding="utf-8")
        (self.root / "app.py").touch()
        (self.root / "tests").mkdir()
        (self.root / "tests/test_app.py").touch()
        self.replace(self.trace, "| - | - | - | - | - | - | - | 未着手 |",
                     "| architecture.md: 認可 | app.py | test_app | n/a | n/a | n/a | n/a | 検証済 |")
        self.check()
        (self.docs / "architecture.md").unlink()
        self.check("設計")

    def test_codex_and_repeat(self):
        rules = self.root / "AGENTS.md"
        self.assertNotIn("CLAUDE.md", rules.read_text(encoding="utf-8"))
        self.assertTrue((self.root / ".github/workflows/check-trace.yml").is_file())
        self.assertEqual(cli(INIT, self.root, "--agents-md", "--diff").returncode, 0)
        rules.write_text("独自", encoding="utf-8")
        self.assertEqual(cli(INIT, self.root, "--agents-md").returncode, 0)
        self.assertEqual(rules.read_text(encoding="utf-8"), "独自")
        self.assertEqual(cli(INIT, self.root, "--agents-md", "--diff").returncode, 1)
