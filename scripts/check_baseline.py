#!/usr/bin/env python3
"""スキル → 原則 → 出典の参照と、2 つの領域の分け方を検査する。

使い方: python scripts/check_baseline.py
不合格の理由は NG、人が確かめるべき点は WARN で表示する。NG があれば終了コード 1。
"""
import re
from datetime import date
from urllib.parse import urlsplit
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "human" / "sources.md"
PRINCIPLES = ROOT / "human" / "principles.md"
SKILLS = ROOT / "skills"
SOURCE_HEADER = "| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |"
PRINCIPLE_HEADER = "| ID | 原則 | 種別 | 出典 |"
CHECK_STATES = ("本文確認", "存在確認", "未確認")
KINDS = ("要旨", "解釈", "独自")
# AI の領域に置いてはいけない、人の領域のファイル名
HUMAN_ONLY = ("principles.md", "sources.md", "review-checklist.md")


def rows_under(path, header):
    """同じ見出しの表をすべて読み、行のセルを返す。"""
    rows, inside = [], False
    width = header.count("|") - 1
    for line in path.read_text(encoding="utf-8").split("\n"):
        line = line.strip()
        if line == header:
            inside = True
            continue
        if inside and re.fullmatch(r"\|[-:|\s]+\|", line):
            continue
        if inside and line.startswith("|"):
            cells = [cell.strip() for cell in line[1:-1].split("|")]
            rows.append(cells if len(cells) == width else None)
        else:
            inside = False
    return rows


VERIFICATION = ROOT / "human/source-verification.md"
VERIFICATION_HEADER = "| 出典 ID | 役割 | AI の照合範囲 | 照合日 | 対応原則 | 版、公開日 | 該当箇所と限界 |"
ARCHIVE_HEADER = "| 旧 ID | 名称 | 発行者 | 旧版情報 | URL | 旧確認状態 | 旧確認日 | AI 照合日 | 旧原則と除外理由 |"
ROLES = {"直接根拠", "参考資料", "関連規格", "設計判断"}
SCOPES = {"関連節本文", "公開抜粋", "書誌・著者解説", "公式概要", "内部記録"}
# 初回照合した外部 15 件と判断記録。確認状態が後日変わっても記録を維持する。
REVIEWED = {"SRC-" + key for key in (
    "DS930", "SLCP", "METI-AI", "AIST-GENAI", "QA4AI", "ISO29148", "ISO15288", "ISO25010",
    "ISO29119", "ISO9241-11", "ISO9241-210", "WCAG", "OWASP-AGENTIC", "OWASP-LLM", "WB",
    "BASELINE-0006")}


def valid_date(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def valid_link(url):
    local = re.fullmatch(r"\[判断記録\]\((decisions/[\w-]+\.md)\)", url)
    if local:
        return (SOURCES.parent / local[1]).is_file()
    try:
        parsed = urlsplit(url)
        return parsed.scheme == "https" and bool(parsed.hostname) and not re.search(r"\s", url)
    except ValueError:
        return False


def check_verification(path, editions, citations):
    if not path.is_file():
        return ["出典の照合記録がありません"]
    errors = []
    seen = set()
    for header in (VERIFICATION_HEADER, ARCHIVE_HEADER):
        if path.read_text(encoding="utf-8").splitlines().count(header) != 1:
            errors.append(f"照合記録の見出しが不足または重複しています: {header}")
        for row in rows_under(path, header):
            if not row or any(cell in ("", "-") for cell in row):
                errors.append("照合記録の列数または記入内容に不足があります")
                continue
            key = row[0]
            if key in seen or not re.fullmatch(r"SRC-[A-Z0-9-]+", key):
                errors.append(f"照合記録の ID が不正か重複しています: {key}")
            seen.add(key)
            if header == ARCHIVE_HEADER:
                if key in editions or key in citations:
                    errors.append(f"除外済みの出典が現行の原則または出典一覧にあります: {key}")
                if (row[5] not in CHECK_STATES or not valid_link(row[4])
                        or not valid_date(row[6]) or not valid_date(row[7])):
                    errors.append(f"除外履歴の確認情報が不正です: {key}")
                continue
            _, role, scope, day, refs, edition, _ = row
            if key not in editions or editions[key] != edition:
                errors.append(f"照合記録と出典一覧の ID または版が一致しません: {key}")
            if role not in ROLES or scope not in SCOPES or not valid_date(day):
                errors.append(f"役割・照合範囲・照合日を確認してください: {key}")
            if role == "直接根拠" and scope not in {"関連節本文", "公開抜粋"}:
                errors.append(f"直接根拠には該当箇所の本文が必要です: {key}")
            if (role == "設計判断") != (scope == "内部記録"):
                errors.append(f"内部記録と設計判断の分類が一致しません: {key}")
            ids = [ref.strip() for ref in refs.split(",")]
            if len(set(ids)) != len(ids) or set(ids) != citations.get(key, set()):
                errors.append(f"照合記録と基本原則の対応が一致しません: {key}")
    errors.extend(f"照合記録に不足があります: {key}" for key in sorted(REVIEWED - seen))
    return errors


def check_source_policy(folder):
    policy = "decisions/0007-source-scope.md"
    errors = []
    if not (folder / policy).is_file():
        errors.append("出典の判断記録 0007 がありません")
    for name in ("principles.md", "sources.md", "source-verification.md"):
        path = folder / name
        if not path.is_file() or f"]({policy})" not in path.read_text(encoding="utf-8"):
            errors.append(f"{name} に判断記録 0007 へのリンクがありません")
    return errors


def check():
    errors, warnings = [], []

    # 出典
    sources, editions, citations = {}, {}, {}
    for row in rows_under(SOURCES, SOURCE_HEADER):
        if row is None:
            errors.append("sources.md に、列の数が違う行があります")
            continue
        source_id, name, _, edition, url, state, checked = row
        if not re.fullmatch(r"SRC-[A-Z0-9-]+", source_id) or source_id in sources:
            errors.append(f"出典の ID が不正か重複しています: {source_id}")
        if state not in CHECK_STATES:
            errors.append(f"{source_id} の確認の状態が決めた値ではありません: {state}")
        if not valid_date(checked):
            errors.append(f"{source_id} の確認日が YYYY-MM-DD ではありません: {checked}")
        if state == "本文確認" and url == "-":
            errors.append(f"{source_id} は本文確認なのに、URL がありません")
        if state == "未確認":
            warnings.append(f"{source_id}（{name}）は未確認です。人が原典で名称、版、該当箇所を確かめてください")
        if source_id in REVIEWED and (edition in ("", "-") or not valid_link(url)):
            errors.append(f"照合対象の版または URL が不正です: {source_id}")
        editions[source_id] = edition
        sources[source_id] = state

    # 原則
    text = PRINCIPLES.read_text(encoding="utf-8")
    notes = text.split("## 補足", 1)[1] if "## 補足" in text else ""
    principles, used_sources = {}, set()
    for row in rows_under(PRINCIPLES, PRINCIPLE_HEADER):
        if row is None:
            errors.append("principles.md に、列の数が違う行があります")
            continue
        principle_id, body, kind, cited = row
        if not re.fullmatch(r"P-\d{2}", principle_id) or principle_id in principles:
            errors.append(f"原則の ID が不正か重複しています: {principle_id}")
        if kind not in KINDS:
            errors.append(f"{principle_id} の種別が決めた値ではありません: {kind}")
        refs = [item.strip().split(" ")[0] for item in cited.split(",") if item.strip()]
        if not refs:
            errors.append(f"{principle_id} に出典がありません")
        for ref in refs:
            if ref not in sources:
                errors.append(f"{principle_id} の出典が sources.md にありません: {ref}")
            used_sources.add(ref)
            citations.setdefault(ref, set()).add(principle_id)
        if kind == "要旨" and refs and all(sources.get(ref) == "未確認" for ref in refs):
            warnings.append(f"{principle_id} は要旨ですが、出典がすべて未確認です")
        if kind == "独自" and principle_id not in notes:
            errors.append(f"{principle_id} は独自なのに、補足に理由がありません")
        principles[principle_id] = kind
    errors += [f"どの原則からも使われていない出典: {s}" for s in sources if s not in used_sources]

    errors += check_verification(VERIFICATION, editions, citations)
    errors += check_source_policy(SOURCES.parent)
    if "SRC-BASELINE-0007" in sources:
        errors.append("0007 は出典 ID に登録せず説明から参照してください")

    # スキル
    referenced = set()
    skill_dirs = sorted(path for path in SKILLS.iterdir() if path.is_dir())
    if not skill_dirs:
        errors.append("skills/ にスキルがありません")
    for skill in skill_dirs:
        manifest = skill / "SKILL.md"
        if not manifest.exists():
            errors.append(f"{skill.name} に SKILL.md がありません")
            continue
        head = re.match(r"---\n(.*?)\n---\n", manifest.read_text(encoding="utf-8"), re.S)
        fields = dict(re.findall(r"^(\w+):\s*(.+)$", head[1], re.M)) if head else {}
        if fields.get("name") != skill.name:
            errors.append(f"{skill.name}/SKILL.md の name がフォルダ名と違います: {fields.get('name')}")
        if not fields.get("description"):
            errors.append(f"{skill.name}/SKILL.md に description がありません")
        files = [path for path in skill.rglob("*") if path.is_file()]
        for path in files:
            relative = path.relative_to(ROOT).as_posix()
            if path.name in HUMAN_ONLY:
                errors.append(f"人の領域のファイルが、AI の領域にあります: {relative}")
            if path.suffix != ".md":
                continue
            ids = set(re.findall(r"\bP-\d{2}\b", path.read_text(encoding="utf-8")))
            errors += [f"{relative} が、存在しない原則を参照しています: {i}" for i in sorted(ids - set(principles))]
            referenced |= ids
        if not re.search(r"\bP-\d{2}\b", manifest.read_text(encoding="utf-8")):
            errors.append(f"{skill.name}/SKILL.md が、どの原則も参照していません")
    errors += [f"どのスキルからも使われていない原則: {p}" for p in principles if p not in referenced]

    # テンプレートが、それ自身の検査に合格すること
    kickoff = SKILLS / "baseline-kickoff" / "assets"
    initializer = kickoff.parent / "scripts/init_project.py"
    profiles = kickoff / "profiles/nfr"
    for directory in sorted(profiles.glob("*")):
        if not directory.is_dir():
            continue
        try:
            data = json.loads((directory / "profile.json").read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            errors.append(f"プロファイルを読めません: {exc}")
            continue
        if (not isinstance(data, dict) or data.get("id") != directory.name
                or data.get("source_id") not in sources
                or data.get("item_count") != 35 or data.get("catalog_sha256") != "647cccd2467470b0a68092b4064a71eb3d18baf071b8f2598ee8938132840825"):
            errors.append(f"原典照合済みの IPA 定義と一致しません: {directory.name}")
            continue
        if data.get("revision") != 1:
            errors.append("IPA プロファイルの改訂番号が不正です")
        if (ROOT / "LICENSE").read_text(encoding="utf-8") != (
                directory.parents[2] / "ai-dev-baseline-MIT.txt").read_text(encoding="utf-8"):
            errors.append("配布用 MIT と LICENSE が一致しません")
        errors += check_template(initializer, directory.name)
    if not (profiles / "ipa-nfr-2018/profile.json").is_file():
        errors.append("IPA の非機能要求プロファイルがありません")
    return errors, warnings


def check_template(initializer, profile):
    """実際の配布経路でプロファイルを配置し、例の整合性を確認する。"""
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [sys.executable, str(initializer), tmp, "--nfr-profile", profile],
            capture_output=True, text=True, encoding="utf-8",
        )
        if result.returncode != 0:
            return [f"配布に失敗しました: {result.stdout}{result.stderr}"]
        result = subprocess.run(
            [sys.executable, str(Path(tmp) / "scripts/check_trace.py"), tmp, "--template"],
            capture_output=True, text=True, encoding="utf-8",
        )
        if result.returncode != 0:
            return [f"テンプレートが check_trace.py に合格しません: {(result.stdout + result.stderr).strip()}"]
    return []


def main():
    # Windows の端末の既定の文字コードでは、日本語や記号を表示できないことがある
    sys.stdout.reconfigure(encoding="utf-8")
    errors, warnings = check()
    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"NG: {error}")
    if errors:
        return 1
    print(f"OK: 出典、原則、スキルの参照と、領域の分け方の検査に合格しました（警告 {len(warnings)} 件）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
