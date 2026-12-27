"""本体と配布用の承認処理を、GitHub に接続せずに検証する。"""
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import github_approval as gate
import check_human_approval as rules
sys.path.pop(0)

HEAD = "a" * 40
LABEL = "human-approved"
ASSETS = ROOT / "skills/baseline-kickoff/assets"


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.event = {"event": "labeled", "label": {"name": LABEL}, "created_at": "2026-12-22T10:00:00Z",
                      "actor": {"login": "Owner", "type": "User"}}
        self.comment = {"user": {"login": "owner", "type": "User"}, "body": f"{LABEL} {HEAD}",
                        "updated_at": "2026-12-22T09:59:00Z"}
        self.data = {"events": [[], [self.event]], "labels": [[{"name": LABEL}]],
                     "comments": [[], [self.comment]]}

    def evaluate(self):
        def api(path, pages):
            self.assertTrue(pages)
            return [item for page in self.data[path.split("/")[-1]] for item in page]

        with patch.object(gate, "api", api):
            if not gate.approved(1, "owner", HEAD):
                raise SystemExit(1)

    def test_templates(self):
        for path in ("github_approval.py", "check_human_approval.py"):
            self.assertEqual((ROOT / "scripts" / path).read_text(encoding="utf-8"),
                             (ASSETS / path).read_text(encoding="utf-8"))
        main = (ROOT / ".github/workflows/human-gate.yml").read_text(encoding="utf-8")
        self.assertEqual(main.replace(".py baseline", ".py project"),
                         (ASSETS / "human-gate.yml").read_text(encoding="utf-8"))

    def test_edited_after_label(self):
        self.comment["updated_at"] = "2026-12-23T00:00:00Z"
        self.assertRaises(SystemExit, self.evaluate)

    def test_bot(self):
        self.comment["user"]["type"] = "Bot"
        self.assertRaises(SystemExit, self.evaluate)

    def test_policy(self):
        org = {"type": "Organization"}
        config = {"owner": "@owner", "mode": "audit"}
        self.assertRaises(ValueError, gate.policy, config, org)
        for user in ("", "x,y", "a b"):
            self.assertRaises(ValueError, gate.policy, dict(config, owner=user), org)
        self.assertEqual(gate.policy(dict(config, owner="Member"), org), ("member", "audit"))
        self.assertRaises(ValueError, gate.policy, dict(config, owner="x", mode="off"), org)

    def test_api_limits_and_rename(self):
        pr = {"number": 7, "changed_files": 3001}
        self.assertRaises(ValueError, gate.changes, pr)
        pr["changed_files"] = 1
        with patch.object(gate, "api", return_value=[]) as api:
            self.assertRaises(ValueError, gate.changes, pr)
            api.return_value = [{"status": "renamed", "filename": "other", "previous_filename": rules.TRACE}]
            self.assertEqual(gate.changes(pr), [(rules.TRACE, "D"), ("other", "A")])

    @patch("sys.stdout", new_callable=io.StringIO)
    def test_audit_only_new(self, output):
        pr = {"number": 7, "base": {"sha": HEAD}, "head": {"sha": HEAD}}
        with patch.object(gate, "api", return_value={"owner": {"type": "User", "login": "owner"}}), \
                patch.object(gate, "changes", return_value=[("docs/verification-levels.md", "M")]) as paths, \
                patch.object(gate, "approved", return_value=False), \
                patch.object(gate, "policy", return_value=("owner", "audit")), patch.object(Path, "read_text", return_value="{}"):
            gate.evaluate(pr, False)
            self.assertIn("::warning::監査対象 docs/verification-levels.md", output.getvalue())
            paths.return_value = [("docs/goals.md", "M")]
            self.assertRaises(ValueError, gate.evaluate, pr, False)
            paths.return_value = [(rules.POLICY, "D")]
            self.assertRaises(ValueError, gate.evaluate, pr, False)

    @patch("sys.stdout", new_callable=io.StringIO)
    def test_pr_documents(self, output):
        import base64

        pr = {"number": 1, "base": {"sha": "b" * 40}, "head": {"sha": HEAD}, "changed_files": 1}
        source = (ASSETS / "requirements.md").read_text(encoding="utf-8")

        def api(path, **kwargs):
            if not path:
                return {"owner": {"type": "User", "login": "owner"}}
            if path.startswith("pulls/"):
                return [{"filename": rules.REQ, "status": "modified"}]
            if path.startswith("compare/"):
                return {"merge_base_commit": {"sha": "c" * 40}}
            self.assertIn(path, ["contents/docs/requirements.md?ref=" + x for x in ("c" * 40, HEAD)])
            text = source.replace("| 候補 |", replacement) if path.endswith(HEAD) else source
            raw = text.encode()
            return {"path": rules.REQ, "type": "file", "encoding": "base64", "size": len(raw),
                    "content": base64.b64encode(raw).decode()}

        replacement = "| 承認 |"
        with patch.object(gate, "api", api), patch.object(gate, "approved", return_value=False) as approve, \
                patch.object(Path, "read_text", return_value='{"mode":"enforce","owner":"@owner"}'):
            self.assertRaises(ValueError, gate.evaluate, pr, False)
            approve.return_value = True
            gate.evaluate(pr, False)
            approve.assert_called_with(1, "owner", HEAD)
            self.assertIn(rules.REQ, output.getvalue())

            replacement = "| 見送り |"
            approve.return_value = False
            self.assertRaises(ValueError, gate.evaluate, pr, False)
            with patch.object(gate, "policy", return_value=("owner", "audit")):
                gate.evaluate(pr, False)
                self.assertIn("::warning::監査対象 docs/requirements.md", output.getvalue())
                replacement = "| 承認 |"
                self.assertRaises(ValueError, gate.evaluate, pr, False)

    def test_status(self):
        pr = {"number": 1, "base": {"sha": HEAD}, "head": {"sha": HEAD}, "state": "open", "changed_files": 1}
        for error in (True, False):
            states = []

            def api(path, **fields):
                if path.startswith("statuses/"):
                    states.append(fields["state"])
                return pr

            with patch.dict(os.environ, GITHUB_SERVER_URL="https://example.org", GITHUB_REPOSITORY="a/b",
                            GITHUB_RUN_ID="1"), patch.object(gate, "api", api), \
                    patch.object(gate, "evaluate", side_effect=ValueError if error else None):
                if error:
                    self.assertRaises(ValueError, gate.run, 1, True)
                else:
                    gate.run(1, True)
                self.assertEqual(states, ["pending", "failure" if error else "success"])

    def test_current(self):
        self.evaluate()

    def test_old_commit(self):
        self.comment["body"] = LABEL + " " + "b" * 40
        self.assertRaises(SystemExit, self.evaluate)

    def test_no_comment(self):
        self.data["comments"] = [[]]
        self.assertRaises(SystemExit, self.evaluate)

    def test_wrong_author(self):
        self.comment["user"]["login"] = "someone"
        self.assertRaises(SystemExit, self.evaluate)

    def test_relabel(self):
        self.data["events"].append([dict(self.event, actor={"login": "someone", "type": "User"})])
        self.assertRaises(SystemExit, self.evaluate)

    def test_removed(self):
        self.data["labels"] = [[]]
        self.assertRaises(SystemExit, self.evaluate)
# Verify human-gate on a protected test file.
