#!/usr/bin/env python3
"""目的、要件、トレーサビリティ表、非機能の対応表の対応を検査する。

UX の列が「人の評価待ち」の要件は、不合格にはせず、INFO として一覧で表示する。
目的ごとの取り込み状況を、Markdown の表で表示する（PR に貼れる）。

使い方: python scripts/check_trace.py [リポジトリのルート] [--template]
--template を付けると、テンプレートの例の行とプレースホルダを違反にしない。
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
TEMPLATE = "--template" in sys.argv
ROOT = Path(ARGS[0]) if ARGS else Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

GOAL_STATES = ("案", "承認", "見直し中")
REQ_STATES = ("候補", "承認", "見送り")
PRIORITIES = ("必須", "重要", "任意")
TRACE_STATES = ("未着手", "実装中", "検証済", "見送り")
NFR_KINDS = ("対象", "一部", "対象外", "未定")
CATALOG = ROOT / "scripts/nfr-catalog.txt"
PROFILE = ROOT / "scripts/nfr-profile.json"
UX_PENDING = "人の評価待ち"
LEGACY_VIEWS = ("使用性（UX）", "アクセシビリティ")
LEGACY_HEADER = "| 観点 | 区分 | 対応する要件、文書 | 理由、現時点の内容 |"
OUTSIDE_HEADER = "| 要件 | 出所 | 標準の対象外とする理由 |"
FREE_HEADER = "| 番号 | 大項目 | 中項目 | 区分 | 対応する要件、文書 | 理由、現時点の内容 |"
NFR_HEADER = FREE_HEADER + " 必要な情報 | 見直しの条件 |"
PENDING_FIELDS = ("未決定の理由", "必要な情報", "見直しの条件")
PENDING_HINTS = tuple(field + "を書く" for field in PENDING_FIELDS)
PLACEHOLDERS = ("仮の値と見直しの条件を書く", "未決定の理由・必要な情報・見直し条件を書く")


OLD_CATALOG = "a7e4c2183e232a828883aeb51b6b58a9213aab5d6d61f133bb58cac0633dee63"
CURRENT_CATALOG = "647cccd2467470b0a68092b4064a71eb3d18baf071b8f2598ee8938132840825"
LICENSE_HASHES = {
    "ai-dev-baseline-MIT.txt": "2cb6671669b4cd4c7a34db6883419205474a71a81d8976da929d2fc5b8756db2",
    "ipa-nfr-2018/LICENSE.md": "08fa23571c7de757abb5818cd47fda11a95fde6fcb85bf19f8ed60d7f24a0c9f",
    "ipa-nfr-2018/NOTICE.md": "ae3df608382c29803aae3c8cb803772c27dde69000e70e9bdc712282f75a992c"
}


def filled(value):
    # 配布先でも単独で動くように、両検査で同じ定型語を完全一致で判定する。
    return value.strip().casefold() not in {
        "", "-", "未定", "未決定", "未確認", "確認中", "保留", "未記入", "検討中",
        "未承認", "承認待ち", "未実施", "todo", "tbd", "pending", "n/a",
    } and "（例）" not in value


def check_licenses(errors, required):
    for name, expected in LICENSE_HASHES.items():
        path = ROOT / "licenses" / name
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
            if hashlib.sha256("\n".join(lines).encode()).hexdigest() == expected:
                continue
        except (OSError, UnicodeError):
            pass
        message = f"licenses/{name} がないか配布元と異なります"
        if required:
            errors.append(message)
        else:
            print("WARN: " + message)


def catalog(errors, legacy, mapping_lines):
    if not CATALOG.is_file():
        errors.append("scripts/nfr-catalog.txt がありません")
        return []
    entries = CATALOG.read_text(encoding="utf-8").splitlines()
    digest = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    required = PROFILE.exists() and digest == CURRENT_CATALOG
    text = "\n".join(mapping_lines)
    license_file = ROOT / "licenses/ipa-nfr-2018/LICENSE.md"
    try:
        credit = next(line for line in license_file.read_text(encoding="utf-8").splitlines()
                      if line.startswith("(c) "))
    except (OSError, UnicodeError, StopIteration):
        credit = None
    for label, token in (
        ("著作権表示", credit),
        ("使用条件", "[使用条件](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ent03-b-1.html)"),
        ("配布条件の参照", "licenses/ipa-nfr-2018/ の LICENSE.md と NOTICE.md"),
    ):
        if not token or token not in text:
            message = f"非機能対応表の{label}を確認してください"
            if required:
                errors.append(message)
            else:
                print("WARN: 旧版の" + message)
    if not PROFILE.exists() and legacy:
        if digest not in (OLD_CATALOG, CURRENT_CATALOG):
            errors.append("未知の nfr-catalog.txt です")
        check_licenses(errors, False)
        print("INFO: 旧形式の IPA 対応表を検査します（プロファイル定義なし）")
        count = 35
    else:
        try:
            data = json.loads(PROFILE.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            errors.append("scripts/nfr-profile.json がないか読み取れません")
            return entries
        if (not isinstance(data, dict) or data.get("id") != "ipa-nfr-2018"
                or data.get("edition") != "2018" or data.get("source_id") != "SRC-IPA-NFR"
                or data.get("template") != "nfr-grade-mapping.md"
                or data.get("catalog") != CATALOG.name
                or not all(data.get(k) for k in ("publisher", "name", "source_url", "terms_url"))):
            errors.append("scripts/nfr-profile.json の識別子、版、出典またはファイル名が不正です")
            return entries
        if required and f'[使用条件]({data["terms_url"]})' not in text:
            errors.append("非機能対応表とプロファイルの使用条件 URL が一致しません")
        count = data.get("item_count")
        previous = "revision" not in data and digest == OLD_CATALOG
        if (digest != data.get("catalog_sha256") or
                not (previous or (data.get("revision") == 1 and digest == CURRENT_CATALOG))):
            errors.append("scripts/nfr-catalog.txt が配布時の定義と一致しません")
        check_licenses(errors, not previous)
    if (not entries or len(entries) != count or len({line.split("|")[0] for line in entries}) != count
            or any(len(line.split("|")) != 3 for line in entries)):
        errors.append("scripts/nfr-catalog.txt の項目数、形式または番号に誤りがあります")
    return entries


def table(path, header):
    """見出しの行が一致する表の行（セルのリスト）を返す。"""
    lines = [line.strip() for line in path.read_text(encoding="utf-8").split("\n")]
    if lines.count(header) != 1:
        return None
    start = lines.index(header) + 2
    rows = []
    for line in lines[start:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line[1:-1].split("|")])
    return rows


def items(cell):
    return [item.strip() for item in cell.split(",") if item.strip()]


def project_file(name, base=ROOT):
    path = base / name
    return (not Path(name).is_absolute() and path.resolve().is_relative_to(ROOT.resolve())
            and path.is_file())


def check():
    errors = []

    def need(path, header):
        rows = table(path, header) if path.exists() else None
        if rows is None:
            errors.append(f"{path.relative_to(ROOT)} に、次の見出しの表が 1 つではありません: {header}")
            return []
        width = header.count("|") - 1
        for row in rows:
            if len(row) != width:
                errors.append(f"{path.relative_to(ROOT)} の表の列の数が違います: {row}")
        return [row for row in rows if len(row) == width]

    goals = need(DOCS / "goals.md", "| ID | 目的 | 成功基準 | 測り方 | 状態 |")
    requirements = need(DOCS / "requirements.md", "| ID | 要件 | 目的 | 優先度 | 状態 | 出所 |")
    trace = need(DOCS / "traceability.md", "| 要件 | 設計 | 実装 | 単体 | 結合 | 総合 | 受入 | UX | 状態 |")
    mapping = DOCS / "nfr-grade-mapping.md"
    lines = mapping.read_text(encoding="utf-8").splitlines() if mapping.is_file() else []
    headers = {line.strip() for line in lines}
    structured = NFR_HEADER in headers
    if structured and FREE_HEADER in headers:
        errors.append("非機能対応表の 6 列と 8 列の表が混在しています")
    nfr = need(mapping, NFR_HEADER if structured else FREE_HEADER)
    if not structured and FREE_HEADER in headers:
        print("INFO: 旧形式の自由記述です。未定の 3 項目は人が個別に確認してください")
    legacy = LEGACY_HEADER in headers
    extra = need(mapping, LEGACY_HEADER) if legacy else []
    outside = need(mapping, OUTSIDE_HEADER) if not legacy or OUTSIDE_HEADER in headers else []
    if legacy:
        print("INFO: 旧形式の追加観点を保持して検査します")
    if not legacy and "プロファイル `ipa-nfr-2018`" not in "\n".join(lines):
        errors.append("非機能対応表にプロファイル ipa-nfr-2018 の記載がありません")
    unrelated = need(DOCS / "nfr-grade-mapping.md", "| 要件 | 理由 |")

    # 目的
    goal_ids = []
    for goal_id, title, criterion, measure, state in goals:
        if not re.fullmatch(r"GOAL-\d{2,}", goal_id) or goal_id in goal_ids:
            errors.append(f"目的の ID が不正か重複しています: {goal_id}")
        goal_ids.append(goal_id)
        if state not in GOAL_STATES:
            errors.append(f"{goal_id} の状態が決めた値ではありません: {state}")
        if not title or not criterion or not measure:
            errors.append(f"{goal_id} に、目的、成功基準、測り方のいずれかがありません")

    # 要件
    req_ids, used_goals = [], set()
    for req_id, text, goal_refs, priority, state, origin in requirements:
        if not re.fullmatch(r"REQ-\d{3,}", req_id) or req_id in req_ids:
            errors.append(f"要件の ID が不正か重複しています: {req_id}")
        if not text:
            errors.append(f"{req_id} の要件が空欄です")
        req_ids.append(req_id)
        refs = items(goal_refs)
        if not refs:
            errors.append(f"{req_id} が、どの目的にもたどれません")
        for ref in refs:
            if ref not in goal_ids:
                errors.append(f"{req_id} の目的がありません: {ref}")
            used_goals.add(ref)
        if priority not in PRIORITIES:
            errors.append(f"{req_id} の優先度が決めた値ではありません: {priority}")
        if state not in REQ_STATES:
            errors.append(f"{req_id} の状態が決めた値ではありません: {state}")
        if not origin or origin == "-":
            errors.append(f"{req_id} に出所がありません")
    errors += [f"どの要件にもつながらない目的があります: {g}" for g in goal_ids if g not in used_goals]

    # トレーサビリティ
    test_names = {p.stem for p in ROOT.glob("tests/**/test_*.py") if p.is_file()}
    traced, ux_pending = {}, []
    for req_id, design, implementation, *tests, ux, state in trace:
        if req_id in traced:
            errors.append(f"traceability.md の要件が重複しています: {req_id}")
            continue
        if any(not items(cell) for cell in (design, implementation, *tests, ux)):
            errors.append(f"traceability.md の {req_id} に空欄があります。未作成は - と書いてください")
        if design != "-":
            path, _, heading = design.partition(":")
            if not heading.strip() or not (project_file(path.strip(), DOCS) or project_file(path.strip())):
                errors.append(f"{req_id} の設計文書がないか見出しが未指定です: {design}")
        traced[req_id] = state
        if state not in TRACE_STATES:
            errors.append(f"traceability.md の {req_id} の状態が決めた値ではありません: {state}")
        if implementation != "-":
            for path in items(implementation):
                if not project_file(path):
                    errors.append(f"traceability.md の {req_id} の実装がありません: {path}")
        names = [name for cell in tests for name in items(cell)]
        for name in names:
            if name not in ("-", "n/a") and name not in test_names:
                errors.append(f"traceability.md の {req_id} のテストのファイルがありません: {name}")
        if state == "検証済" and "-" in [design, implementation, *names]:
            errors.append(f"traceability.md の {req_id} は検証済なのに、設計、実装、テストのいずれかが未作成（-）があります")
        # UX は人が評価する。評価の記録ができるまで、検証済にしない
        if ux == UX_PENDING:
            if state != "見送り":
                ux_pending.append(req_id)
        elif ux not in ("-", "n/a"):
            for path in items(ux):
                if not project_file(path):
                    errors.append(f"traceability.md の {req_id} の UX 評価の記録がありません: {path}")
        if state == "検証済" and ux in ("-", UX_PENDING):
            errors.append(f"traceability.md の {req_id} は検証済なのに、UX の列が「{ux}」です。人の評価の記録のパスか n/a を書いてください")
    errors += [f"traceability.md にない要件: {r}" for r in req_ids if r not in traced]
    errors += [f"requirements.md にない要件（traceability.md）: {r}" for r in traced if r not in req_ids]
    req_state = {row[0]: row[4] for row in requirements}
    for req_id, state in traced.items():
        if state in ("実装中", "検証済") and req_state.get(req_id, "承認") != "承認":
            errors.append(f"traceability.md の {req_id} は「{state}」ですが、requirements.md で承認されていません（{req_state[req_id]}）")
        if state == "見送り" and req_state.get(req_id) != "見送り":
            errors.append(f"{req_id} は traceability.md だけが見送りです")
        if req_state.get(req_id) == "見送り" and state != "見送り":
            errors.append(f"{req_id} は requirements.md で見送りですが、traceability.md では「{state}」です")

    # 非機能
    expected = catalog(errors, legacy, lines)
    actual = ["|".join(row[:3]) for row in nfr]
    for entry in expected:
        if actual.count(entry) != 1:
            errors.append(f"非機能の中項目が欠落、変更、または重複しています: {entry}")
    for entry in sorted(set(actual) - set(expected)):
        errors.append(f"未定義の中項目です: {entry}")
    related = set()
    views = [row[0] for row in extra]
    if legacy and sorted(views) != sorted(LEGACY_VIEWS):
        errors.append(f"グレードにない観点の表の行が、決めた観点ではありません: {views}（決めた観点: {', '.join(LEGACY_VIEWS)}）")
    for number, _, _, kind, refs, reason, *details in nfr + [[view, "", "", *rest] for view, *rest in extra]:
        if kind not in NFR_KINDS:
            errors.append(f"{number} の区分が決めた値ではありません: {kind}")
        if kind == "未定" and details:
            for field, value, hint in zip(PENDING_FIELDS, (reason, *details), PENDING_HINTS):
                if TEMPLATE and value == hint:
                    continue
                if not filled(value) or value in PENDING_HINTS or value in PLACEHOLDERS:
                    errors.append(f"{number} の「{field}」を記入してください")
        else:
            if not reason or reason == "-":
                errors.append(f"{number} に理由がありません")
            if not TEMPLATE and any(v in PLACEHOLDERS + PENDING_HINTS for v in (reason, *details)):
                errors.append(f"{number} がテンプレートのままです")
            # 旧 6 列と追加観点の自由記述は従来の判定を維持する。
            if kind == "未定" and not re.search(r"見直[さしすせそ]", reason):
                errors.append(f"{number} は未定なので、未決定の理由、必要な情報と見直しの条件を書いてください")
        if kind in ("対象", "一部") and (not items(refs) or "-" in items(refs)):
            errors.append(f"{number} は「{kind}」なのに、対応する要件、文書がありません")
        for ref in items(refs):
            if ref == "-":
                continue
            if ref.startswith("REQ-"):
                if ref not in req_ids:
                    errors.append(f"{number} の要件がありません: {ref}")
                elif kind in ("対象外", "未定"):
                    errors.append(f"{number} は「{kind}」なので、要件を書けません: {ref}")
                else:
                    related.add(ref)
            elif not project_file(ref) and not project_file(ref, DOCS):
                errors.append(f"{number} の参照先がありません: {ref}")
    outside_ids = set()
    for req_id, source, reason in outside:
        if req_id not in req_ids or req_id in outside_ids or req_id in related:
            errors.append(f"標準の対象外の要件が未定義または重複しています: {req_id}")
        if source in ("", "-") or reason in ("", "-"):
            errors.append(f"{req_id} の標準の対象外とする出所または理由がありません")
        outside_ids.add(req_id)
    related.update(outside_ids)
    excluded = {row[0] for row in unrelated}
    if len(excluded) != len(unrelated):
        errors.append("非機能に関係しない要件に重複があります")
    for req_id, reason in unrelated:
        if req_id not in req_ids:
            errors.append(f"非機能に関係しない要件が、requirements.md にありません: {req_id}")
        if not reason or reason == "-":
            errors.append(f"非機能に関係しない要件の理由がありません: {req_id}")
    errors += [f"非機能の対応表と、関係しない要件の表の両方にあります: {r}" for r in sorted(related & excluded)]
    errors += [f"非機能に関係するかどうかが決まっていません: {r}" for r in req_ids if r not in related | excluded]

    # テンプレートの例の行
    if not TEMPLATE:
        for name in ("goals.md", "requirements.md", "nfr-grade-mapping.md"):
            if (DOCS / name).is_file() and "（例）" in (DOCS / name).read_text(encoding="utf-8"):
                errors.append(f"{name} に、テンプレートの例（（例））が残っています")
    summary = goal_summary(goals, requirements, traced, ux_pending)
    return errors, ux_pending, summary


def goal_summary(goals, requirements, traced, ux_pending):
    """目的ごとに、要件の承認と、実装、検証の進み具合を数える。"""
    lines = [
        "| 目的 | 要件 | 承認 | 未着手 | 実装中 | 検証済 | 見送り | 人の UX 評価待ち |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for goal_id, *_ in goals:
        mine = [row for row in requirements if goal_id in items(row[2])]
        states = [traced.get(row[0]) for row in mine]
        pending = [row[0] for row in mine if row[0] in ux_pending]
        lines.append(
            f"| {goal_id} | {len(mine)} | {sum(row[4] == '承認' for row in mine)} | "
            f"{states.count('未着手')} | {states.count('実装中')} | {states.count('検証済')} | "
            f"{states.count('見送り')} | {', '.join(pending) or '-'} |"
        )
    return lines


def main():
    # Windows の端末の既定の文字コードでは、日本語や記号を表示できないことがある
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        errors, ux_pending, summary = check()
    except (OSError, UnicodeError) as exc:
        print(f"NG: 入力ファイルを読み取れません: {exc}")
        return 1
    for error in errors:
        print(f"NG: {error}")
    print("目的ごとの取り込み状況:")
    print("\n".join(summary))
    if ux_pending:
        print(f"INFO: 人の UX 評価が残っている要件（{len(ux_pending)} 件）: {', '.join(ux_pending)}")
    if errors:
        return 1
    print("OK: 目的、要件、トレーサビリティ、非機能の対応の検査に合格しました。標準への適合や試験の合否は判定していません")
    return 0


if __name__ == "__main__":
    sys.exit(main())
