#!/usr/bin/env python3
"""目的、要件、トレーサビリティ表、非機能の対応表の対応を検査する。

UX の列が「人の評価待ち」の要件は、不合格にはせず、INFO として一覧で表示する。
目的ごとの取り込み状況を、Markdown の表で表示する（PR に貼れる）。

使い方: python scripts/check_trace.py [リポジトリのルート] [--template]
--template を付けると、テンプレートの例の行とプレースホルダを違反にしない。
"""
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
EXTRA_VIEWS = ("使用性（UX）", "アクセシビリティ")
UX_PENDING = "人の評価待ち"
PLACEHOLDER = "仮の値と見直しの条件を書く"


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
    nfr = need(DOCS / "nfr-grade-mapping.md", "| 番号 | 大項目 | 中項目 | 区分 | 対応する要件、文書 | 理由、現時点の内容 |")
    extra = need(DOCS / "nfr-grade-mapping.md", "| 観点 | 区分 | 対応する要件、文書 | 理由、現時点の内容 |")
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
    expected = CATALOG.read_text(encoding="utf-8").splitlines() if CATALOG.is_file() else []
    if len(expected) != 35 or len({line.split("|")[0] for line in expected}) != 35:
        errors.append("scripts/nfr-catalog.txt に異なる35項目が必要です")
    actual = ["|".join(row[:3]) for row in nfr]
    for entry in expected:
        if actual.count(entry) != 1:
            errors.append(f"非機能の中項目が欠落、変更、または重複しています: {entry}")
    for entry in sorted(set(actual) - set(expected)):
        errors.append(f"未定義の中項目です: {entry}")
    related = set()
    views = [row[0] for row in extra]
    if sorted(views) != sorted(EXTRA_VIEWS):
        errors.append(f"グレードにない観点の表の行が、決めた観点ではありません: {views}（決めた観点: {', '.join(EXTRA_VIEWS)}）")
    for number, _, _, kind, refs, reason in nfr + [[view, "", "", *rest] for view, *rest in extra]:
        if kind not in NFR_KINDS:
            errors.append(f"{number} の区分が決めた値ではありません: {kind}")
        if not reason or reason == "-":
            errors.append(f"{number} に理由がありません")
        if reason == PLACEHOLDER and not TEMPLATE:
            errors.append(f"{number} がテンプレートのままです")
        if kind == "未定" and not re.search(r"見直[さしすせそ]", reason):
            errors.append(f"{number} は未定なので、仮の値と見直しの条件を書いてください")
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
    excluded = {row[0] for row in unrelated}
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
    errors, ux_pending, summary = check()
    for error in errors:
        print(f"NG: {error}")
    print("目的ごとの取り込み状況:")
    print("\n".join(summary))
    if ux_pending:
        print(f"INFO: 人の UX 評価が残っている要件（{len(ux_pending)} 件）: {', '.join(ux_pending)}")
    if errors:
        return 1
    print("OK: 目的、要件、トレーサビリティ、非機能の対応の検査に合格しました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
