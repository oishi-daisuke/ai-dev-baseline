"""本体と配布用の承認処理を、GitHub に接続せずに検証する。"""
import contextlib
import io
import json
import os
import subprocess
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HEAD = "a" * 40
LABEL = "human-approved"


def approval(path):
    block = path.read_text(encoding="utf-8").split("<<'APPROVAL'\n")[1]
    return textwrap.dedent(block.split("\n          APPROVAL")[0])


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.code = approval(ROOT / ".github/workflows/human-gate.yml")
        self.assertEqual(self.code, approval(ROOT / "skills/baseline-kickoff/assets/human-gate.yml"))
        self.event = {"event": "labeled", "label": {"name": LABEL}, "actor": {"login": "Owner"}}
        self.comment = {"user": {"login": "owner"}, "body": f"{LABEL} {HEAD}"}
        self.data = {"events": [[], [self.event]], "labels": [[{"name": LABEL}]],
                     "comments": [[], [self.comment]]}

    def evaluate(self):
        def api(cmd):
            self.assertEqual(cmd[:-1], ["gh", "api", "--paginate", "--slurp"])
            return json.dumps(self.data[cmd[-1].split("/")[-1]])

        with patch.dict(os.environ, OWNER="owner", REPO="org/repo", PR="1", HEAD_SHA=HEAD), \
                patch.object(subprocess, "check_output", api), contextlib.redirect_stdout(io.StringIO()):
            exec(self.code, {})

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
        self.data["events"].append([dict(self.event, actor={"login": "someone"})])
        self.assertRaises(SystemExit, self.evaluate)

    def test_removed(self):
        self.data["labels"] = [[]]
        self.assertRaises(SystemExit, self.evaluate)
