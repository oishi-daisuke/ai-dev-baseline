"""既定ブランチのコードだけを実行する GitHub Actions 用アダプター。"""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from check_human_approval import classify, policy, POLICY

LABEL = "human-approved"


def api(path, pages=False, **fields):
    cmd = ["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + ("/" + path if path else "")]
    if pages:
        cmd += ["--paginate", "--slurp"]
    for key, value in fields.items():
        cmd += ["-f", f"{key}={value}"]
    data = json.loads(subprocess.check_output(cmd, timeout=90))
    return [item for page in data for item in page] if pages else data


def approved(number, owner, head):
    def records(name):
        return api(f"issues/{number}/{name}", pages=True)

    events = [e for e in records("events") if e["event"] in ("labeled", "unlabeled")
              and e["label"]["name"] == LABEL]
    if not events or not any(item["name"] == LABEL for item in records("labels")):
        return False
    event = events[-1]
    actor = event.get("actor") or {}
    if (event["event"] != "labeled" or actor.get("type") != "User"
            or actor.get("login", "").casefold() != owner):
        return False
    return any((c.get("user") or {}).get("type") == "User"
               and c["user"]["login"].casefold() == owner
               and (c.get("body") or "").strip() == f"{LABEL} {head}"
               and c["updated_at"] <= event["created_at"] for c in records("comments"))


def changes(pr):
    count = pr["changed_files"]
    if not 0 <= count <= 3000:
        raise ValueError("変更件数が API の取得範囲外です。PR を分割してください")
    files = api(f"pulls/{pr['number']}/files?per_page=100", pages=True)
    if len(files) != count or len({f["filename"] for f in files}) != count:
        raise ValueError("変更ファイル一覧が不完全です")
    paths = []
    for item in files:
        status = item["status"]
        if status == "renamed":
            paths.append((item["previous_filename"], "D"))
            status = "added"
        paths.append((item["filename"], {"added": "A", "modified": "M", "removed": "D"}[status]))
    return paths


def evaluate(pr, baseline):
    repo = api("")["owner"]
    owner, mode = policy(json.loads(Path(POLICY).read_text(encoding="utf-8")), repo)
    head = pr["head"]["sha"]
    base = pr["base"]["sha"]
    ancestor = None

    def read(path, before):
        nonlocal ancestor
        if before and ancestor is None:
            ancestor = api(f"compare/{base}...{head}?per_page=1")["merge_base_commit"]["sha"]
        ref = ancestor if before else head
        doc = api(f"contents/{path}?ref={ref}")
        if doc["type"] != "file" or doc["encoding"] != "base64" or doc["path"] != path:
            raise ValueError("比較対象の本文を取得できません")
        raw = base64.b64decode(doc["content"].replace("\n", ""), validate=True)
        if len(raw) != doc["size"]:
            raise ValueError("比較対象の本文が不完全です")
        return raw.decode("utf-8-sig")

    paths = changes(pr)
    for path, kind in paths:
        if path == POLICY:
            if kind == "D":
                raise ValueError("承認設定の削除はできません")
            policy(json.loads(read(POLICY, False)), repo)
    mandatory, added = classify(paths, read, baseline)
    if added and mode == "audit":
        print("::warning::監査対象 " + ", ".join(added))
    required = mandatory + (added if mode == "enforce" else [])
    if required:
        print("承認対象", json.dumps(required, ensure_ascii=True))
        if not approved(pr["number"], owner, head):
            raise ValueError(f"{owner} のコメント「{LABEL} {head}」と、その後のラベル付与が必要です")


def run(number, baseline):
    endpoint = f"pulls/{int(number)}"
    pr = api(endpoint)
    if pr["state"] != "open":
        return
    head = pr["head"]["sha"]

    def status(state):
        api(f"statuses/{head}", state=state, context="gate",
            description=f"Human approval for PR #{number}: {state}",
            target_url=os.environ["GITHUB_SERVER_URL"] + "/" + os.environ["GITHUB_REPOSITORY"]
            + "/actions/runs/" + os.environ["GITHUB_RUN_ID"])

    status("pending")
    try:
        evaluate(pr, baseline)
        latest = api(endpoint)
        if (latest["state"] != "open" or latest["changed_files"] != pr["changed_files"]
                or any(latest[k]["sha"] != pr[k]["sha"] for k in ("head", "base"))):
            raise ValueError("検査中に PR が更新されました。再実行してください")
    except Exception:
        status("failure")
        raise
    status("success")


if __name__ == "__main__":
    if sys.argv[1:] not in (["baseline"], ["project"]):
        raise SystemExit("baseline または project を指定してください")
    run(os.environ["PR"], sys.argv[1] == "baseline")
