"""変更前後の本文を比較する。GitHub やネットワークには依存しない。"""
import re

REQ = "docs/requirements.md"
NFR = "docs/nfr-grade-mapping.md"
TRACE = "docs/traceability.md"
DS = "docs/development/ds-930.md"
DOCUMENTS = {REQ, NFR, TRACE, DS}
POLICY = ".github/human-approval.json"
COMMON = (".github/workflows/", ".github/CODEOWNERS", POLICY, "AGENTS.md", "CLAUDE.md",
          "scripts/check_human_approval.py", "scripts/github_approval.py")
BASELINE = ("skills/baseline-ai-guardrails/SKILL.md", "skills/baseline-ai-guardrails/references/",
            "human/", ".github/", "tests/", "scripts/check_baseline.py", "LICENSE",
            "THIRD_PARTY_NOTICES.md", "skills/baseline-kickoff/scripts/",
            "skills/baseline-kickoff/assets/")
PROJECT = ("scripts/check_trace.py", "scripts/nfr-catalog.txt", "scripts/nfr-profile.json",
           "licenses/", "docs/goals.md", "docs/ux/")


def tables(text):
    """対応する Markdown 表だけを受理。列欠落や見出し重複は解析不能。"""
    result = {}
    current = None
    separator = False
    for raw in text.splitlines() + [""]:
        line = raw.strip()
        if not line.startswith("|"):
            if separator:
                raise ValueError("表の区切りがありません")
            current = None
            continue
        if not line.endswith("|"):
            raise ValueError("表の終端がありません")
        cells = tuple(c.strip() for c in line[1:-1].split("|"))
        if current is None:
            current = "要件#外" if cells == ("要件", "出所", "標準の対象外とする理由") else cells[0]
            if not current or current in result:
                raise ValueError("表の見出しが空または重複")
            result[current] = (cells, [])
            separator = True
            continue
        header, rows = result[current]
        if len(cells) != len(header):
            raise ValueError("列数不一致")
        if separator:
            if not all(re.fullmatch(r":?-{3,}:?", x) for x in cells):
                raise ValueError("表の区切りが不正")
            separator = False
        else:
            rows.append(cells)
    return result


def extract(data, name, widths, unique=True):
    header, rows = data.pop(name)
    if len(header) not in widths or not all(header):
        raise ValueError("未対応の表形式")
    if unique and (len({r[0] for r in rows}) != len(rows) or any(not r[0] for r in rows)):
        raise ValueError("識別子が空または重複")
    return header, rows


def snapshot(path, text):
    """判断済みの行と、判断の削除を識別するための構造を返す。"""
    data = tables(text)
    protected = []
    if path in (REQ, TRACE):
        name, width, index = ("ID", 6, 4) if path == REQ else ("要件", 9, 8)
        header, rows = extract(data, name, (width,))
        if header[index] != "状態" or (path == TRACE and header[7] != "UX"):
            raise ValueError("状態列が不明")
        for row in rows:
            state = row[index]
            if not re.fullmatch(r"REQ-\d{3,}", row[0]):
                raise ValueError("要件 ID が不正")
            if path == REQ:
                if state not in ("候補", "承認", "見送り"):
                    raise ValueError("不明な要件状態")
                if state in ("承認", "見送り"):
                    protected.append(row)
            else:
                if state not in ("未着手", "実装中", "検証済", "見送り"):
                    raise ValueError("不明な検証状態")
                if state in ("検証済", "見送り"):
                    protected.append(row)
                elif row[7] not in ("-", "人の評価待ち"):
                    protected.append((row[0], row[7]))
    elif path == NFR:
        header, rows = extract(data, "番号", (6, 8))
        if header[3] != "区分" or len(rows) != 35:
            raise ValueError("IPA の項目数または区分が不正")
        protected.append(header)
        for row in rows:
            if row[3] not in ("未定", "対象", "一部", "対象外"):
                raise ValueError("区分が不正")
            protected.append(row[:3] if row[3] == "未定" else row)
        if "要件" not in data or not ("要件#外" in data or "観点" in data):
            raise ValueError("分類表が不足しています")
        if "観点" in data:
            _, views = extract(data, "観点", (4,))
            if {r[0] for r in views} != {"使用性（UX）", "アクセシビリティ"}:
                raise ValueError("旧観点が不正")
            for r in views:
                if r[1] not in ("未定", "対象", "一部", "対象外"):
                    raise ValueError("旧区分が不正")
                protected.append(r[:1] if r[1] == "未定" else r)
        # 標準外と非機能に関係しない要件は同じ先頭見出しを持つ。
        for label in ("要件", "要件#外"):
            if label in data:
                h, other = extract(data, label, (2, 3))
                protected.extend([h, *other])
    elif path == DS:
        _, scopes = extract(data, "対象システム・工程", (4,), False)
        if not scopes:
            raise ValueError("適用範囲の行がありません")
        protected.extend(r for r in scopes if any(v not in ("", "-", "未決定") for v in r))
        _, steps = extract(data, "節", (4,))
        if not steps:
            raise ValueError("工程の確認表が空です")
        protected.extend(r for r in steps if r[-1] not in ("", "-", "未決定"))
        h, rows = extract(data, "原典", (5, 10))
        if sorted(r[0] for r in rows) != list("ABCDE") or h[2] not in ("採否", "採否と理由"):
            raise ValueError("DS-930 の確認表が不正")
        for r in rows:
            fields = r[3:] if len(r) == 5 else r[4:]
            pending = r[2] in ("未決定", "未定", "-", "") and all(
                v in ("", "-", "未決定") for v in fields)
            if not pending:
                protected.append(r)
        for label in ("原典の版・節・項目の目印", "要件 ID"):
            _, entries = extract(data, label, (5,), False)
            for r in entries:
                if r[0].startswith("（例）") and all(v.startswith("（例）") for v in r):
                    continue
                if any(v not in ("", "-", "未決定") for v in r[3:]) or label != "要件 ID":
                    protected.append(r)
    if data:
        raise ValueError("未対応の表があります")
    return sorted(protected)


def policy(config, repo):
    """個人の所有者または明示された 1 名だけを受け付ける。"""
    if (not isinstance(config, dict) or set(config) != {"owner", "mode"}
            or config["mode"] not in ("audit", "enforce")):
        raise ValueError("承認設定が不正です")
    user = config["owner"]
    if user == "@owner":
        if repo["type"] != "User":
            raise ValueError("組織では承認者の個人ログイン名を1名指定してください")
        user = repo["login"]
    if not isinstance(user, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}", user):
        raise ValueError("承認者は1名です")
    return user.casefold(), config["mode"]


def classify(paths, read, baseline=False):
    """paths はパスと A/M/D の組。read(path, before) は存在する側だけ読む。"""
    mandatory, added = set(), set()
    for path, kind in paths:
        if kind not in ("A", "M", "D"):
            raise ValueError("不明な変更種別")
        if path.startswith(COMMON + (BASELINE if baseline else PROJECT)):
            mandatory.add(path)
        if baseline:
            continue
        if path.startswith("tests/security/") and kind != "A":
            mandatory.add(path)
        if path == "docs/verification-levels.md":
            added.add(path)
        if path not in DOCUMENTS:
            continue
        try:
            old = snapshot(path, read(path, True)) if kind != "A" else []
            new = snapshot(path, read(path, False)) if kind != "D" else []
        except (KeyError, ValueError) as exc:
            raise ValueError(f"{path} の解析不能: {exc}") from exc
        if path == REQ:
            # 承認済み行の保護を優先し、見送りだけの変更は監査移行を許す。
            if [r for r in old if r[4] == "承認"] != [r for r in new if r[4] == "承認"]:
                mandatory.add(path)
            elif old != new:
                added.add(path)
        elif old != new or kind == "D":
            added.add(path)
    return sorted(mandatory), sorted(added)
