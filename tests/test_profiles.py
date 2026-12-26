"""非機能要求と開発手順の組合せ、および既存の対応表を検査する。"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

INIT = Path(__file__).resolve().parents[1] / "skills/baseline-kickoff/scripts/init_project.py"
IPA = ("--nfr-profile", "ipa-nfr-2018")
DS = ("--development-profile", "ds-930")


class Profiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.mapping = self.root / "docs/nfr-grade-mapping.md"
        self.manifest = self.root / "scripts/nfr-profile.json"
        self.checker = self.root / "scripts/check_trace.py"

    def run_cli(self, *args, code=0):
        result = subprocess.run([sys.executable, *args], capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def test_ds930_stages(self):
        def stage(name, code=0):
            return self.run_cli(INIT, self.root, "--ds930-check", name, code=code)

        stage("initial", 1)
        self.assertFalse(list(self.root.iterdir()))
        self.run_cli(INIT, self.root, *DS)
        record = self.root / "docs/development/ds-930.md"
        before = record.read_bytes()
        stage("initial")
        self.assertIn("WARN:", stage("development"))
        self.assertIn("NG:", stage("release", 1))
        self.assertEqual(before, record.read_bytes())
        text = record.read_text(encoding="utf-8")
        complete = text.replace("| - | - | - | - |", "| API | 規程3 | 責任者・2026-12-20 | PR #1 |", 1)
        complete = complete.replace("未決定 | - | - | - | - | - | - | - |",
                                    "対象外 | 対象工程なし | 担当 | 2026-12-21 | - | - | - | - |")
        complete = complete.replace("対象外 | 対象工程なし | 担当 | 2026-12-21 | - | - | - | - |",
                                    "採用 | 契約 | 担当 | 2026-12-21 | v1 | REQ-001 | 確認済み | PR #2 |", 1)
        record.write_text(complete, encoding="utf-8")
        self.assertIn("OK:", stage("release"))
        for old, new in [("PR #1", "pending"), ("PR #2", "-"), ("PR #2", "確認済み"),
                         ("2026-12-21", "2026-02-30"), ("対象工程なし", "TBD"),
                         ("担当 |", "- |"), ("採用 |", "未決定 |"), ("v1 |", "- |"),
                         ("REQ-001 |", "REQ-999 |"), ("確認済み |", "TODO |")]:
            with self.subTest(old=old):
                record.write_text(complete.replace(old, new), encoding="utf-8")
                self.assertIn("WARN:", stage("development"))
                stage("release", 1)
        local = complete.replace("PR #2", "個別記録")
        record.write_text(local, encoding="utf-8")
        stage("release", 1)
        local = local.replace("（例）", "").replace("2.4 B", "2.4 A")
        record.write_text(local, encoding="utf-8")
        stage("release", 1)
        local = local.replace("v1.2・", "v1・")
        record.write_text(local.replace("v1・REQ-001", "v1"), encoding="utf-8")
        self.assertIn("要件 ID", stage("release", 1))
        record.write_text(local, encoding="utf-8")
        stage("release")
        record.write_text(complete.replace("| B |", "| A |"), encoding="utf-8")
        stage("initial", 1)
        stage("development", 1)

    def test_ds930_prior_record(self):
        self.run_cli(INIT, self.root, *DS)
        record = self.root / "docs/development/ds-930.md"
        text = record.read_text(encoding="utf-8")
        old = text.replace("| 原典 | 確認する場面 | 採否 | 理由 | 判断者 | 判断日 | 対象版 | 要件 ID | 確認結果 | 証跡への参照 |", "| 原典 | 確認する場面 | 採否と理由 | 判断者・日付 | 結果・証跡への参照 |")
        old = old.replace("|---" * 10 + "|", "|---" * 5 + "|")
        old = old.replace("| - | - | - | - |", "| API | 規程 | 責任者・2026-12-20 | PR #1 |", 1)
        old = old.replace("未決定 | - | - | - | - | - | - | - |", "採用：契約 | 担当・2026-12-21 | 確認済み・PR #2 |")
        record.write_text(old, encoding="utf-8")
        before = record.read_bytes()
        self.run_cli(INIT, self.root, *DS)
        self.run_cli(INIT, self.root, "--diff")
        self.run_cli(INIT, self.root, "--ds930-check", "initial")
        self.run_cli(INIT, self.root, "--ds930-check", "release")
        self.assertEqual(before, record.read_bytes())
        record.write_text(old.replace("確認済み・PR #2", "確認済み"), encoding="utf-8")
        self.run_cli(INIT, self.root, "--ds930-check", "release", code=1)

    def test_independent(self):
        for flags in [(), IPA, DS, IPA + DS]:
            with self.subTest(flags=flags), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                self.run_cli(INIT, root, *flags)
                self.run_cli(INIT, root, *flags, "--diff")
                self.assertEqual((root / "docs/development/ds-930.md").exists(), "ds-930" in flags)
                files = [(root / f).read_bytes() for f in (
                    "scripts/nfr-profile.json", "scripts/nfr-catalog.txt", "docs/nfr-grade-mapping.md")]
                if not flags:
                    baseline = files
                self.assertEqual(files, baseline)
                self.assertEqual(len(files[1].splitlines()), 35)
                self.assertNotIn("アクセシビリティ", files[2].decode())
                self.run_cli(root / "scripts/check_trace.py", "--template")

    def test_invalid_selection(self):
        self.run_cli(INIT, self.root, "--nfr-profile", "ds-930", code=2)
        self.assertFalse(list(self.root.iterdir()))

    def test_manifest(self):
        self.run_cli(INIT, self.root)
        data = json.loads(self.manifest.read_text(encoding="utf-8"))
        for field, value in [("id", "unknown"), ("item_count", 34), ("edition", "2020")]:
            self.manifest.write_text(json.dumps(dict(data, **{field: value})), encoding="utf-8")
            self.run_cli(self.checker, "--template", code=1)
            self.run_cli(INIT, self.root, *DS, code=2)
            self.assertFalse((self.root / "docs/development/ds-930.md").exists())
        self.manifest.write_text("{", encoding="utf-8")
        self.run_cli(self.checker, "--template", code=1)
        self.manifest.unlink()
        self.run_cli(self.checker, "--template", code=1)

    def test_catalog_changed_together_with_mapping(self):
        self.run_cli(INIT, self.root)
        for path in (self.mapping, self.root / "scripts/nfr-catalog.txt"):
            path.write_text(path.read_text(encoding="utf-8").replace("耐障害性", "変更"), encoding="utf-8")
        self.assertIn("nfr-catalog", self.run_cli(self.checker, "--template", code=1))

    def test_outside(self):
        self.run_cli(INIT, self.root)
        text = self.mapping.read_text(encoding="utf-8")
        text = text[:text.rindex("| REQ-001")]
        row = "| REQ-001 | 契約書第3条 | 操作性の要件 |"
        for source, rc in [(row, 0), (row.replace("契約書第3条", "-"), 1),
                           (row.replace("操作性の要件", "-"), 1), (row + "\n" + row, 1),
                           (row.replace("001", "999"), 1)]:
            self.mapping.write_text(text.replace("## 非機能に", source + "\n\n## 非機能に").replace(
                "|---|---|---|\n\n| REQ", "|---|---|---|\n| REQ"), encoding="utf-8")
            self.run_cli(self.checker, "--template", code=rc)

    def test_mapping_credit(self):
        self.run_cli(INIT, self.root)
        original = self.mapping.read_text(encoding="utf-8")
        for token in ("(c) 2010-2026", "ent03-b-1.html", "NOTICE.md"):
            with self.subTest(token=token):
                self.mapping.write_text(original.replace(token, ""), encoding="utf-8")
                self.run_cli(self.checker, "--template", code=1)
                self.run_cli(INIT, self.root, "--diff", code=1)

    def test_notices(self):
        self.run_cli(INIT, self.root)
        for name in ("ai-dev-baseline-MIT.txt", "ipa-nfr-2018/LICENSE.md", "ipa-nfr-2018/NOTICE.md"):
            path = self.root / "licenses" / name
            original = path.read_bytes()
            path.write_bytes(b"edited")
            self.assertIn(name, self.run_cli(self.checker, "--template", code=1))
            self.run_cli(INIT, self.root)
            self.assertEqual(path.read_bytes(), b"edited")
            path.unlink()
            self.run_cli(self.checker, "--template", code=1)
            self.run_cli(INIT, self.root)
            self.assertEqual(path.read_bytes(), original)
        self.run_cli(self.checker, "--template")

    def test_previous_revision(self):
        self.run_cli(INIT, self.root)
        source = INIT.parents[1] / "assets/profiles/nfr/ipa-nfr-2018/legacy-profile.json"
        self.manifest.write_bytes(source.read_bytes())
        catalog = self.root / "scripts/nfr-catalog.txt"
        for path in (catalog, self.mapping):
            path.write_text(path.read_text(encoding="utf-8").replace("Web対策", "Web 対策"), encoding="utf-8")
        self.mapping.write_text(self.mapping.read_text(encoding="utf-8").replace("(c) 2010-2026", ""),
                                encoding="utf-8")
        self.assertIn("WARN:", self.run_cli(self.checker, "--template"))
        notice = self.root / "licenses/ipa-nfr-2018/NOTICE.md"
        notice.unlink()
        self.run_cli(self.checker, "--template")
        before = [p.read_bytes() for p in (catalog, self.mapping, self.manifest)]
        self.run_cli(INIT, self.root, *DS)
        self.assertEqual(before, [p.read_bytes() for p in (catalog, self.mapping, self.manifest)])
        self.assertTrue(notice.is_file())
        catalog.write_bytes(b"unknown")
        self.run_cli(INIT, self.root, code=2)
        self.run_cli(self.checker, "--template", code=1)

    def test_legacy(self):
        self.run_cli(INIT, self.root, "--agents-md")
        self.manifest.unlink()
        text = self.mapping.read_text(encoding="utf-8")
        legacy = """## グレードにない観点

| 観点 | 区分 | 対応する要件、文書 | 理由、現時点の内容 |
|---|---|---|---|
| 使用性（UX） | 対象 | REQ-001 | 既存の判断 |
| アクセシビリティ | 未定 | - | 仕様確定後に見直す |

## 非機能に関係しない要件

| 要件 | 理由 |
|---|---|
"""
        self.mapping.write_text(text[:text.index("## 標準の対象外")] + legacy, encoding="utf-8")
        before = self.mapping.read_bytes()
        self.run_cli(self.checker, "--template")
        self.run_cli(INIT, self.root, "--agents-md", "--diff", code=1)
        self.assertFalse(self.manifest.exists())
        self.run_cli(INIT, self.root, "--agents-md", *IPA, *DS)
        self.assertEqual(before, self.mapping.read_bytes())
        self.run_cli(self.checker, "--template")
