#!/usr/bin/env python3
"""スキル → 原則 → 出典の参照と、2 つの領域の分け方を検査する。

使い方: python scripts/check_baseline.py
不合格の理由は NG、人が確かめるべき点は WARN で表示する。NG があれば終了コード 1。
"""
import re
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


def check():
    errors, warnings = [], []

    # 出典
    sources = {}
    for row in rows_under(SOURCES, SOURCE_HEADER):
        if row is None:
            errors.append("sources.md に、列の数が違う行があります")
            continue
        source_id, name, _, _, url, state, checked = row
        if not re.fullmatch(r"SRC-[A-Z0-9-]+", source_id) or source_id in sources:
            errors.append(f"出典の ID が不正か重複しています: {source_id}")
        if state not in CHECK_STATES:
            errors.append(f"{source_id} の確認の状態が決めた値ではありません: {state}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", checked):
            errors.append(f"{source_id} の確認日が YYYY-MM-DD ではありません: {checked}")
        if state == "本文確認" and url == "-":
            errors.append(f"{source_id} は本文確認なのに、URL がありません")
        if state == "未確認":
            warnings.append(f"{source_id}（{name}）は未確認です。人が原典で名称、版、該当箇所を確かめてください")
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
        if kind == "要旨" and refs and all(sources.get(ref) == "未確認" for ref in refs):
            warnings.append(f"{principle_id} は要旨ですが、出典がすべて未確認です")
        if kind == "独自" and principle_id not in notes:
            errors.append(f"{principle_id} は独自なのに、補足に理由がありません")
        principles[principle_id] = kind
    errors += [f"どの原則からも使われていない出典: {s}" for s in sources if s not in used_sources]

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
    required = ("check_trace.py", "nfr-catalog.txt", "human-gate.yml", "check-trace.yml",
                "goals.md", "requirements.md", "traceability.md", "verification-levels.md",
                "nfr-grade-mapping.md", "CLAUDE.md")
    missing = [name for name in required if not (kickoff / name).is_file()]
    if missing:
        errors.append(f"配布ファイルがありません: {missing}")
    else:
        errors += check_template(kickoff)
    return errors, warnings


def check_template(assets):
    """テンプレートを docs/ の形に並べ、check_trace.py を --template で実行する。"""
    import shutil
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        docs.mkdir()
        (Path(tmp) / "scripts").mkdir()
        shutil.copy(assets / "nfr-catalog.txt", Path(tmp) / "scripts")
        for name in ("goals.md", "requirements.md", "traceability.md", "nfr-grade-mapping.md", "verification-levels.md"):
            shutil.copy(assets / name, docs / name)
        result = subprocess.run(
            [sys.executable, str(assets / "check_trace.py"), tmp, "--template"],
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
