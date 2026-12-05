# ai-dev-baseline

AI（Claude Code、Codex など）でシステムを開発するときの、要求管理と品質保証のベースラインです。新しいプロジェクトを始めるときに、AI がこのリポジトリのスキルを使って、文書の骨組み、検査、開発ループの守りを用意します。

日本のエンタープライズやインフラの現場で使われてきた考え方（V字モデル、トレーサビリティ、IPA 非機能要求グレード）を土台にし、IPA の「AI時代の要求管理ハンドブック」などの AI 時代の考え方で運用を組み立てます。従来の様式をなぞるのは、それに慣れた技術者や組織に理解してもらうためです。

**状態: 下書き。** 出典のうち「未確認」のものは、人が原典を確かめるまで確定ではありません（[出典の一覧](human/sources.md)）。

## 2 つの領域

| 領域 | 場所 | 誰が書くか | 誰が読むか |
|---|---|---|---|
| 人間の領域 | [`human/`](human/) | 人が書き、レビューし、保守する。AI は変更を提案できるが、人の承認なしに変えない | 人と AI |
| AI の領域 | [`skills/`](skills/) | AI が使う指示とテンプレート。人の領域の原則から導き、変更は PR でレビューする | AI |

人の領域が「何が正しいか」を決め、AI の領域は「それをどう実行するか」を書きます。AI の領域のすべての規則は、人の領域の原則（`P-xx`）を参照し、原則は出典（`SRC-xx`）を参照します。この対応は [`scripts/check_baseline.py`](scripts/check_baseline.py) が検査します。

```text
出典（SRC-xx） ← 原則（P-xx） ← スキルの規則
human/sources.md   human/principles.md   skills/*/SKILL.md、references/
```

人の領域の変更は、CI の [human-gate](.github/workflows/human-gate.yml) が、所有者の承認ラベル（`human-approved`）がない PR を不合格にします。

## 人が読む順番

1. [基本方針](human/principles.md): このベースラインが採る原則と、その根拠
2. [出典の一覧](human/sources.md): 原則の出典、版、確認の状態
3. [判断の記録](human/decisions/): 構成や採否を決めた理由
4. [レビューの観点](human/review-checklist.md): AI の領域の変更や、新しいプロジェクトをレビューするとき

## スキル

| スキル | 使う場面 |
|---|---|
| [baseline-kickoff](skills/baseline-kickoff/SKILL.md) | 新しいプロジェクトを始め、文書の骨組み、検査、開発ループの規則を用意する |
| [baseline-requirements](skills/baseline-requirements/SKILL.md) | 目的、要求、要件を書き、変更を管理する |
| [baseline-verification](skills/baseline-verification/SKILL.md) | V字モデルの対応、トレーサビリティ、テストの証跡 |
| [baseline-nfr](skills/baseline-nfr/SKILL.md) | 非機能要求グレードとの対応づけ、未定の項目の仮説 |
| [baseline-ai-guardrails](skills/baseline-ai-guardrails/SKILL.md) | AI の開発ループの守り（人の承認、指示の信頼、実行の上限、正直な報告） |

### 導入

- Claude Code: プラグインとして入れる（`/plugin marketplace add <このリポジトリ>`）。または `skills/` の各フォルダを `~/.claude/skills/` か、プロジェクトの `.claude/skills/` に置く。
- Codex: `skills/` の各フォルダを `~/.codex/skills/` に置く。

スキルは `human/` の原則を ID で参照します。原則の本文を読ませたいときは、このリポジトリごと置いてください。

## 検査

```bash
python scripts/check_baseline.py
```

## ライセンス

未定です。出典の文書は各発行者の著作物で、このリポジトリには名称、版、URL、要旨だけを書き、本文を転載しません。
