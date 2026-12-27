#!/usr/bin/env python3
"""baseline-kickoff のテンプレートを、プロジェクトに写す。写したものとテンプレートの違いを表示する。

使い方:
  python init_project.py <プロジェクトのパス>            テンプレートを写す。既にあるファイルは上書きしない
  python init_project.py <プロジェクトのパス> --diff     写さずに、テンプレートとの違いを表示する
  --agents-md を付けると、CLAUDE.md の代わりに AGENTS.md として扱う（Codex など）

--diff は、ベースラインを更新したあとに、既存のプロジェクトで直すところを見つけるために使う。
文書は、プロジェクトで中身を埋めるので、全文ではなく、表や節の見出しを中心に比べる。承認規則の改訂違いは警告のみ。
スクリプトとワークフローは、全文を比べる。
"""
import argparse
from collections import Counter
from datetime import date
import difflib
import re
import hashlib
import json
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# （テンプレート, 置き先, 種類）。種類が doc のものは中身を埋めるので、構造だけを比べる
FILES = [
    ("human-approval.md", "docs/human-approval.md", "doc"),
    ("check_human_approval.py", "scripts/check_human_approval.py", "file"),
    ("github_approval.py", "scripts/github_approval.py", "file"),
    ("human-approval.json", ".github/human-approval.json", "file"),
    ("goals.md", "docs/goals.md", "doc"),
    ("requirements.md", "docs/requirements.md", "doc"),
    ("traceability.md", "docs/traceability.md", "doc"),
    ("verification-levels.md", "docs/verification-levels.md", "doc"),
    ("CLAUDE.md", "CLAUDE.md", "doc"),
    ("check_trace.py", "scripts/check_trace.py", "file"),
    ("check-trace.yml", ".github/workflows/check-trace.yml", "file"),
    ("human-gate.yml", ".github/workflows/human-gate.yml", "file"),
]


DEFAULT_NFR = "ipa-nfr-2018"
NFR_PROFILES = {DEFAULT_NFR: ASSETS / "profiles/nfr" / DEFAULT_NFR}


def nfr_files(profile):
    directory = NFR_PROFILES[profile]
    manifest = directory / "profile.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("id") != profile
            or data.get("catalog") != "nfr-catalog.txt"
            or data.get("template") != "nfr-grade-mapping.md"):
        raise ValueError(f"配布元のプロファイル定義が不正です: {manifest}")
    return [(manifest, "scripts/nfr-profile.json", "file"),
            (directory / data["catalog"], "scripts/nfr-catalog.txt", "file"),
            (directory / data["template"], "docs/nfr-grade-mapping.md", "doc"),
            (ASSETS / "ai-dev-baseline-MIT.txt", "licenses/ai-dev-baseline-MIT.txt", "file"),
            (directory / "LICENSE.md", f"licenses/{profile}/LICENSE.md", "file"),
            (directory / "NOTICE.md", f"licenses/{profile}/NOTICE.md", "file")]


DEVELOPMENT_PROFILES = {
    "ds-930": ("profiles/development/ds-930.md", "docs/development/ds-930.md"),
}


def targets(agents_md, profile=None, nfr=DEFAULT_NFR):
    for name, dest, kind in FILES:
        if name == "CLAUDE.md" and agents_md:
            dest = "AGENTS.md"
        yield ASSETS / name, dest, kind
    yield from nfr_files(nfr)
    if profile:
        source, dest = DEVELOPMENT_PROFILES[profile]
        yield ASSETS / source, dest, "doc"


def is_separator(line):
    """表の見出しの下の区切りの行（|---|---| の形）か。"""
    return line.startswith("|") and "-" in line and set(line) <= set("|-: ")


def structure(path):
    """表の見出しの行（次の行が区切りの行）と、節の見出しを返す。"""
    lines = [line.strip() for line in path.read_text(encoding="utf-8").split("\n")]
    found = []
    for i, line in enumerate(lines):
        if line.startswith("#"):
            # 1 行目の見出しは、プロジェクト名などに書き換えるので比べない
            if i > 0:
                found.append(line)
        elif line.startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            found.append(line)
    return found


def init(root, agents_md, profile=None, nfr=DEFAULT_NFR, legacy=False):
    copied, skipped = [], []
    existing = any((root / name).exists() for name in (
        ".github/workflows/human-gate.yml", "docs/requirements.md", "scripts/check_trace.py"))
    for source, dest, kind in targets(agents_md, profile, nfr):
        path = root / dest
        if path.exists():
            skipped.append(dest)
            continue
        if existing and dest == ".github/human-approval.json":
            source = ASSETS / "human-approval-audit.json"
            print("INFO: 既存プロジェクトの追加保護は audit で開始します")
        if legacy and dest == "scripts/nfr-profile.json":
            source = source.with_name("legacy-profile.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        if agents_md and kind == "doc":
            text = source.read_text(encoding="utf-8").replace("CLAUDE.md", "AGENTS.md")
            path.write_text(text, encoding="utf-8")
        else:
            shutil.copyfile(source, path)
        copied.append(dest)
    for dest in copied:
        print(f"写した: {dest}")
    for dest in skipped:
        print(f"SKIP: {dest} は既にあるので、上書きしていません（違いは --diff で確かめる）")
    return 0


OLD_LIST = "| 原典 | 確認する場面 | 採否と理由 | 判断者・日付 | 結果・証跡への参照 |"
NEW_LIST = "| 原典 | 確認する場面 | 採否 | 理由 | 判断者 | 判断日 | 対象版 | 要件 ID | 確認結果 | 証跡への参照 |"


def profile_keys(path):
    """記録済みの判断・証跡を除き、見出しと各表の識別列を比較する。"""
    keys = Counter()
    section = table = ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("出典は"):
            keys[line] += 1
        if line.startswith("#"):
            section = line
            keys[line] += 1
        if not line.startswith("|"):
            table = ""
            continue
        if is_separator(line):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not table:
            table = cells[0]
            keys[NEW_LIST if line == OLD_LIST else line] += 1
        elif table in ("節", "原典"):
            keys[f"{section} / {' | '.join(cells[:2])}"] += 1
    return keys


APPROVAL_DOCS = {"CLAUDE.md", "human-approval.md", "requirements.md"}


def approval_revision(path):
    """先頭の文書情報だけを読み、プロジェクト固有の本文は比較しない。"""
    lines = path.read_text(encoding="utf-8-sig").splitlines()[:6]
    matches = [m[1] for line in lines if (m := re.fullmatch(r"承認規則の改訂 ([0-9]+)", line.strip()))]
    return matches[0] if len(matches) == 1 else None


def diff(root, agents_md, profile=None, nfr=DEFAULT_NFR):
    differences = 0
    if profile is None:
        profile = next((key for key, (_, dest) in DEVELOPMENT_PROFILES.items()
                        if (root / dest).is_file()), None)
    for source, dest, kind in targets(agents_md, profile, nfr):
        path = root / dest
        if not path.exists():
            print(f"NG: {dest} がありません")
            differences += 1
            continue
        if dest == ".github/human-approval.json":
            # 配布元に含まれる検証処理だけを読み込む。
            sys.path.insert(0, str(ASSETS))
            try:
                from check_human_approval import policy
            finally:
                sys.path.pop(0)
            data = json.loads(path.read_text(encoding="utf-8"))
            policy(data, {"type": "User", "login": "owner"})
            print(f"INFO: 承認設定 {data['mode']}（組織は承認者の指定が必要です）")
            continue
        if kind == "file":
            old = path.read_text(encoding="utf-8").splitlines()
            new = source.read_text(encoding="utf-8").splitlines()
            lines = list(difflib.unified_diff(old, new, f"プロジェクト/{dest}", f"テンプレート/{source.name}", lineterm=""))
            if lines:
                print(f"差分: {dest}（プロジェクトで変えた箇所が含まれることがある）")
                print("\n".join(lines))
                differences += 1
            continue
        if source.name in APPROVAL_DOCS:
            expected_revision = approval_revision(source)
            installed = approval_revision(path)
            if not expected_revision or installed != expected_revision:
                print(f"WARN: {dest} 承認規則の改訂（導入先 {installed or '不明'}、"
                      f"配布版 {expected_revision or '不明'}）。配布元の CHANGELOG.md を参照し、"
                      "見送りの扱いと承認手順を人が比較してください")
        if profile and dest == DEVELOPMENT_PROFILES[profile][1]:
            expected, actual = profile_keys(source), profile_keys(path)
            missing = [f"{key}（期待 {count} 件、実際 {actual[key]} 件）"
                       for key, count in expected.items() if actual[key] != count]
        else:
            actual = structure(path)
            missing = [line for line in structure(source) if line not in actual]
            if dest == "docs/nfr-grade-mapping.md":
                body = path.read_text(encoding="utf-8")
                for marker in (r"\(c\) [^。]+", r"\[使用条件\]\([^)]+\)", r"licenses/[^。]+?NOTICE\.md"):
                    token = re.search(marker, source.read_text(encoding="utf-8"))
                    if token and token[0] not in body:
                        missing.append(token[0])
        for line in missing:
            print(f"NG: {dest} に、テンプレートと異なる項目: {line}")
        differences += bool(missing)
    if differences:
        print(f"テンプレートと違うファイルが {differences} 件あります")
        return 1
    print("OK: テンプレートとの構造の違いはありません")
    return 0


def record_rows(lines, prefix, width):
    start = next(i for i, line in enumerate(lines) if line.startswith(prefix))
    if start + 1 >= len(lines) or not is_separator(lines[start + 1]):
        raise ValueError(f"{prefix} の区切り行を確認してください")
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line[1:-1].split("|")]
        if not line.endswith("|") or len(cells) != width:
            raise ValueError(f"{prefix} の列数を確認してください")
        rows.append(cells)
    return rows


def filled(value):
    # 配布先でも単独で動くように、両検査で同じ定型語を完全一致で判定する。
    return value.strip().casefold() not in {
        "", "-", "未定", "未決定", "未確認", "確認中", "保留", "未記入", "検討中",
        "未承認", "承認待ち", "未実施", "todo", "tbd", "pending", "n/a",
    } and "（例）" not in value


def signed(value):
    match = re.fullmatch(r"(.+?)[・\s]+(\d{4}-\d{2}-\d{2})", value)
    if not match or not filled(match[1]):
        return False
    try:
        date.fromisoformat(match[2])
    except ValueError:
        return False
    return True


def reference(value):
    return filled(value) and value.strip() not in {"確認済み", "確認済", "承認済み", "承認済", "合格", "完了", "済", "未提出"}


def valid_day(day):
    try:
        date.fromisoformat(day)
    except ValueError:
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", day))


def requirement_ids(root):
    path = root / "docs/requirements.md"
    if not path.is_file():
        return set()
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    if not any(line.startswith("| ID | 要件 |") for line in lines):
        return set()
    return {row[0] for row in record_rows(lines, "| ID | 要件 |", 6)}


def check_ds930(root, stage):
    """適用記録だけを読み、通常の初期化や差分検査とは独立して判定する。"""
    source, dest = DEVELOPMENT_PROFILES["ds-930"]
    record = root / dest
    if not record.is_file():
        print(f"NG: {dest} がありません。採用時は --development-profile ds-930 で追加してください")
        return 1
    expected, actual = profile_keys(ASSETS / source), profile_keys(record)
    if any(actual[key] != count for key, count in expected.items()):
        print("NG: DS-930 の構造または版が異なります。--development-profile ds-930 --diff で確認してください")
        return 1
    lines = [line.strip() for line in record.read_text(encoding="utf-8").splitlines()]
    try:
        scopes = record_rows(lines, "| 対象システム・工程 |", 4)
        legacy = OLD_LIST in lines
        if lines.count(OLD_LIST) + lines.count(NEW_LIST) != 1:
            raise ValueError("A～E の新旧の表は併記できません")
        lists = record_rows(lines, "| 原典 |", 5 if legacy else 10)
        details = record_rows(lines, "| 原典の版・節・項目の目印 |", 5)
        differences = record_rows(lines, "| 要件 ID |", 5)
    except ValueError as exc:
        print(f"NG: {exc}")
        return 1
    if not scopes or sorted(row[0] for row in lists) != list("ABCDE"):
        print("NG: 適用範囲の行または A～E の行を確認してください")
        return 1
    if stage == "initial":
        print("OK: DS-930 の構造を確認しました。記入状況は未検査です")
        return 0

    issues = []
    for index, row in enumerate(scopes, 1):
        for field, value in zip(("対象", "適用規程と根拠", "責任者・決定日", "承認記録"), row):
            if field == "責任者・決定日":
                valid = signed(value)
            elif field == "承認記録":
                valid = reference(value)
            else:
                valid = filled(value)
            if not valid:
                issues.append(f"適用範囲 {index} 行目の{field}を確認してください")
    try:
        known = requirement_ids(root)
    except ValueError as exc:
        issues.append(str(exc))
        known = set()

    def check_ids(label, ids):
        for req in ids:
            if not re.fullmatch(r"REQ-\d{3,}", req) or req not in known:
                issues.append(f"{label} の要件 ID が未定義または不正です: {req}")

    local = {}
    for row in details:
        item, target, result, owner, proof = row
        if item.startswith("（例）"):
            continue
        linked = re.findall(r"REQ-[\w-]+", target)
        check_ids("個別記録", linked)
        match = re.search(r"2\.4\s*([A-E])\b", item)
        if match and filled(target) and filled(result) and signed(owner) and reference(proof):
            if proof != "個別記録":
                pair = (match[1], target.split("・")[0].strip())
                local.setdefault(pair, set()).update(linked)
    for row in differences:
        check_ids("差異", [x.strip() for x in row[0].split(",") if x.strip() not in ("", "-")])
    if legacy:
        print("INFO: 旧5列形式です。対象版と証跡の対応は人が確認してください")
    for row in lists:
        key = row[0]
        if legacy:
            _, _, decision, owner, combined = row
            status, _, reason = decision.replace(":", "：", 1).partition("：")
            status = status.strip()
            if not signed(owner):
                issues.append(f"{key} の判断者・日付を確認してください")
            # 旧様式の「確認済み・PR #42」と参照単独の記録も保持する。
            proof = combined.rsplit("・", 1)[-1]
            if status == "採用" and not reference(proof):
                issues.append(f"{key} の結果・証跡への参照を記入してください")
        else:
            _, _, status, reason, owner, day, version, ids, result, proof = row
            if not filled(owner) or not valid_day(day):
                issues.append(f"{key} の判断者・日付を確認してください")
            requested = [] if ids in ("", "-") else [x.strip() for x in ids.split(",")]
            check_ids(key, requested)
            if status == "採用":
                if not filled(version):
                    issues.append(f"{key} の対象版を記入してください")
                if not filled(result):
                    issues.append(f"{key} の確認結果を記入してください")
                linked = local.get((key, version))
                if proof == "個別記録" and linked is not None and not set(requested).issubset(linked):
                    issues.append(f"{key} の要件 ID に対応する個別記録が不足しています")
                if not reference(proof) or (proof == "個別記録" and linked is None):
                    issues.append(f"{key} の対象版に対応する個別記録または外部証跡への参照が必要です")
        if status not in ("採用", "対象外") or not filled(reason):
            issues.append(f"{key} の採否と理由を記入してください")
    blocking = stage == "release" and bool(issues)
    for issue in issues:
        print("NG:" if blocking else "WARN:", issue)
    print("INFO: 記入状況、要件 ID と個別記録への参照を検査。原典の実施、証跡の正当性、適合性は未検証です")
    if not issues:
        print("OK: DS-930 の必須欄は記入済みです")
    return int(blocking)


def main():
    # Windows の端末の既定の文字コードでは、日本語や記号を表示できないことがある
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path)
    parser.add_argument("--agents-md", action="store_true")
    parser.add_argument("--diff", action="store_true")
    parser.add_argument("--nfr-profile", choices=NFR_PROFILES, default=DEFAULT_NFR,
                        help="非機能要求の項目体系（既定は ipa-nfr-2018）")
    parser.add_argument("--development-profile", choices=DEVELOPMENT_PROFILES,
                        help="任意の開発手順。非機能要求の選択には影響しません")
    parser.add_argument("--ds930-check", choices=("initial", "development", "release"),
                        help="DS-930 の構造・記入状況だけを検査する（書き込みなし）")
    args = parser.parse_args()
    if args.ds930_check and args.diff:
        parser.error("--ds930-check と --diff は別々に実行してください")
    root = args.root
    if not root.is_dir():
        print(f"NG: プロジェクトのフォルダがありません: {root}")
        return 2
    action = diff if args.diff else init
    try:
        if args.ds930_check:
            return check_ds930(root, args.ds930_check)
        files = nfr_files(args.nfr_profile)
        for source, _, _ in files:
            if not source.is_file():
                raise ValueError(f"配布ファイルがありません: {source}")
        manifest = root / "scripts/nfr-profile.json"
        if not args.diff:
            current = json.loads(files[0][0].read_text(encoding="utf-8"))
            previous = files[0][0].with_name("legacy-profile.json")
            old = json.loads(previous.read_text(encoding="utf-8"))
            catalog = root / "scripts/nfr-catalog.txt"
            selected = current
            if catalog.exists():
                rows = catalog.read_text(encoding="utf-8").splitlines()
                digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()
                if digest == old["catalog_sha256"]:
                    selected = old
                elif digest != current["catalog_sha256"]:
                    raise ValueError("未知の nfr-catalog.txt です。--diff で確認してください")
            if manifest.exists() and json.loads(manifest.read_text(encoding="utf-8")) != selected:
                raise ValueError("既存の非機能プロファイルが異なります。--diff で確認してください")
            if selected is old:
                if not (root / "docs/nfr-grade-mapping.md").is_file():
                    raise ValueError("旧版の対応表を復元するか、定義とカタログを一緒に更新してください")
                print("INFO: 旧版の IPA カタログを保持します")
        mapping = root / "docs/nfr-grade-mapping.md"
        if mapping.is_file() and "| 観点 |" in mapping.read_text(encoding="utf-8"):
            print("INFO: 旧形式の対応表を保持します。追加の観点は移行前に内容を確認してください")
        if not args.diff:
            return init(root, args.agents_md, args.development_profile, args.nfr_profile, selected is old)
        return action(root, args.agents_md, args.development_profile, args.nfr_profile)
    except (OSError, ValueError) as exc:
        print(f"NG: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
