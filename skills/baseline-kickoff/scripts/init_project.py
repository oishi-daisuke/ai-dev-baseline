#!/usr/bin/env python3
"""baseline-kickoff のテンプレートを、プロジェクトに写す。写したものとテンプレートの違いを表示する。

使い方:
  python init_project.py <プロジェクトのパス>            テンプレートを写す。既にあるファイルは上書きしない
  python init_project.py <プロジェクトのパス> --diff     写さずに、テンプレートとの違いを表示する
  --agents-md を付けると、CLAUDE.md の代わりに AGENTS.md として扱う（Codex など）

--diff は、ベースラインを更新したあとに、既存のプロジェクトで直すところを見つけるために使う。
文書は、プロジェクトで中身を埋めるので、全文ではなく、表の見出しの行と節の見出しだけを比べる。
スクリプトとワークフローは、全文を比べる。
"""
import difflib
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# （テンプレート, 置き先, 種類）。種類が doc のものは中身を埋めるので、構造だけを比べる
FILES = [
    ("goals.md", "docs/goals.md", "doc"),
    ("requirements.md", "docs/requirements.md", "doc"),
    ("traceability.md", "docs/traceability.md", "doc"),
    ("verification-levels.md", "docs/verification-levels.md", "doc"),
    ("nfr-grade-mapping.md", "docs/nfr-grade-mapping.md", "doc"),
    ("CLAUDE.md", "CLAUDE.md", "doc"),
    ("check_trace.py", "scripts/check_trace.py", "file"),
    ("check-trace.yml", ".github/workflows/check-trace.yml", "file"),
    ("nfr-catalog.txt", "scripts/nfr-catalog.txt", "file"),
    ("human-gate.yml", ".github/workflows/human-gate.yml", "file"),
]


def targets(agents_md):
    for name, dest, kind in FILES:
        if name == "CLAUDE.md" and agents_md:
            dest = "AGENTS.md"
        yield ASSETS / name, dest, kind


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


def init(root, agents_md):
    copied, skipped = [], []
    for source, dest, kind in targets(agents_md):
        path = root / dest
        if path.exists():
            skipped.append(dest)
            continue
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


def diff(root, agents_md):
    differences = 0
    for source, dest, kind in targets(agents_md):
        path = root / dest
        if not path.exists():
            print(f"NG: {dest} がありません")
            differences += 1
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
        missing = [line for line in structure(source) if line not in structure(path)]
        for line in missing:
            print(f"NG: {dest} に、テンプレートの次の見出しがありません: {line}")
        differences += bool(missing)
    if differences:
        print(f"テンプレートと違うファイルが {differences} 件あります")
        return 1
    print("OK: テンプレートとの構造の違いはありません")
    return 0


def main():
    # Windows の端末の既定の文字コードでは、日本語や記号を表示できないことがある
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print(f"NG: プロジェクトのフォルダがありません: {root}")
        return 2
    agents_md = "--agents-md" in sys.argv
    if "--diff" in sys.argv:
        return diff(root, agents_md)
    return init(root, agents_md)


if __name__ == "__main__":
    sys.exit(main())
