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
        self.replace(self.nfr, "仮の値と見直しの条件を書く", "初期値は50人。利用者確定後に見直す")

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
