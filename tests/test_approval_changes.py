"""判断済みの記録と候補を、新旧の実際のテンプレートで比較する。"""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
K = ROOT / "skills/baseline-kickoff"
A = K / "assets"
sys.path.insert(0, str(ROOT / "scripts"))
from check_human_approval import classify, NFR, DS, REQ, TRACE, POLICY
sys.path.pop(0)


def compare(path, old, new):
    kind = "A" if old is None else "D" if new is None else "M"
    return classify([(path, kind)], lambda _, before: old if before else new)


class Changes(unittest.TestCase):
    def setUp(self):
        self.req = (A / "requirements.md").read_text(encoding="utf-8")
        self.trace = (A / "traceability.md").read_text(encoding="utf-8")
        self.nfr = (A / "profiles/nfr/ipa-nfr-2018/nfr-grade-mapping.md").read_text(encoding="utf-8")
        self.ds = (A / "profiles/development/ds-930.md").read_text(encoding="utf-8")

    def test_requirements(self):
        self.assertEqual(compare(REQ, self.req, self.req.replace("必須", "重要")), ([], []))
        approved = self.req.replace("| 候補 |", "| 承認 |")
        for change in (self.req, None, approved.replace("必須", "重要")):
            self.assertEqual(compare(REQ, approved, change), ([REQ], []))
        self.assertEqual(compare(REQ, self.req, approved), ([REQ], []))

    def test_deferred_changes(self):
        deferred = self.req.replace("| 候補 |", "| 見送り |")
        for other in (None, self.req, deferred.replace("必須", "重要")):
            self.assertEqual(compare(REQ, other, deferred), ([], [REQ]))
            self.assertEqual(compare(REQ, deferred, other), ([], [REQ]))
        self.assertEqual(compare(REQ, deferred, deferred), ([], []))

    def test_approved_takes_priority(self):
        approved = self.req.replace("| 候補 |", "| 承認 |")
        deferred = self.req.replace("| 候補 |", "| 見送り |")
        for old, new in ((approved, deferred), (deferred, approved)):
            self.assertEqual(compare(REQ, old, new), ([REQ], []))
        row = next(r for r in deferred.splitlines() if r.startswith("| REQ-"))
        first = next(r for r in approved.splitlines() if r.startswith("| REQ-"))
        mixed = approved.replace(first, first + "\n" + row.replace("REQ-001", "REQ-002"))
        self.assertEqual(compare(REQ, mixed, mixed.replace("必須", "重要")), ([REQ], []))

    def test_guardrails_scope(self):
        for suffix in ("SKILL.md", "references/audit.md", "references/sub/file.md"):
            path = "skills/baseline-ai-guardrails/" + suffix
            for kind in "AMD":
                self.assertEqual(classify([(path, kind)], None, True), ([path], []))
                self.assertEqual(classify([(path, kind)], None), ([], []))
        self.assertEqual(classify([("skills/baseline-requirements/SKILL.md", "M")], None, True), ([], []))

    def test_trace(self):
        working = self.trace.replace("| 未着手 |", "| 実装中 |")
        self.assertEqual(compare(TRACE, self.trace, working), ([], []))
        for value in ("検証済", "見送り", "n/a | 実装中", "docs/ux/a.md | 実装中"):
            changed = working.replace("- | 実装中 |", value + " |" if "|" in value else "- | " + value + " |")
            self.assertEqual(compare(TRACE, working, changed), ([], [TRACE]))
            self.assertEqual(compare(TRACE, changed, working), ([], [TRACE]))

    def test_nfr(self):
        old = self.nfr.replace(" | 必要な情報 | 見直しの条件 |", " |")
        old = old.replace("|---" * 8 + "|", "|---" * 6 + "|")
        old = old.replace(" | 必要な情報を書く | 見直しの条件を書く |", " |")
        for original in (self.nfr, old):
            draft = original.replace("未決定の理由を書く", "調査中")
            self.assertEqual(compare(NFR, original, draft), ([], []))
            for state in ("対象外", "対象", "一部"):
                decision = draft.replace("| 未定 |", f"| {state} |", 1)
                for new in (draft, decision.replace("調査中", "変更"), None):
                    self.assertEqual(compare(NFR, decision, new), ([], [NFR]))

    def test_ds(self):
        old = self.ds.replace(" 採否 | 理由 | 判断者 | 判断日 | 対象版 | 要件 ID | 確認結果 | 証跡への参照 |",
                              " 採否と理由 | 判断者・日付 | 結果・証跡への参照 |")
        old = old.replace("|---" * 10 + "|", "|---" * 5 + "|")
        old = old.replace("未決定 | - | - | - | - | - | - | - |", "未決定 | - | - |")
        for original in (self.ds, old):
            self.assertEqual(compare(DS, None, original), ([], []))
            decision = original.replace("未決定 |", "採用 |", 1)
            for new in (original, decision.replace("採用 |", "対象外 |"), None):
                self.assertEqual(compare(DS, decision, new), ([], [DS]))
            scope = original.replace("| - | - | - | - |", "| API | 規程 | 担当 | PR |", 1)
            self.assertEqual(compare(DS, original, scope), ([], [DS]))

    def test_ds_draft_and_evidence(self):
        draft = self.ds.replace("未決定 | - |", "未決定 | 規程を調査 |", 1)
        self.assertEqual(compare(DS, self.ds, draft), ([], []))
        for new in (self.ds.replace("（例）", ""),
                    self.ds.replace("残す | - |", "残す | PR #22 |", 1)):
            self.assertEqual(compare(DS, self.ds, new), ([], [DS]))
        self.assertEqual(compare(DS, self.ds, None), ([], [DS]))

    def test_invalid(self):
        for path, text in ((REQ, self.req), (TRACE, self.trace), (DS, self.ds), (NFR, self.nfr)):
            self.assertRaises(ValueError, compare, path, text, text.replace("|---|", "|bad|", 1))
        self.assertRaises(ValueError, compare, REQ, self.req, self.req + self.req)
        self.assertRaises(ValueError, classify, [("foo", "?")], None)

    def test_protected(self):
        for path in ("tests/security/test_x.py", "scripts/github_approval.py", POLICY):
            self.assertEqual(classify([(path, "D")], None), ([path], []))
        self.assertEqual(classify([("tests/security/test_x.py", "A")], None), ([], []))
        path = "skills/baseline-kickoff/assets/CLAUDE.md"
        self.assertEqual(classify([(path, "M")], None, True), ([path], []))

    def test_migration(self):
        for existing in (True, False):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                workflow = root / ".github/workflows/human-gate.yml"
                if existing:
                    workflow.parent.mkdir(parents=True)
                    workflow.write_bytes(b"original")
                cmd = [sys.executable, str(K / "scripts/init_project.py"), tmp]
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE)
                before = {f: f.read_bytes() for f in root.rglob("*") if f.is_file()}
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE)
                self.assertEqual(before, {f: f.read_bytes() for f in root.rglob("*") if f.is_file()})
                self.assertEqual(json.loads((root / POLICY).read_text())["mode"], "audit" if existing else "enforce")
                if existing:
                    self.assertEqual(workflow.read_bytes(), b"original")
