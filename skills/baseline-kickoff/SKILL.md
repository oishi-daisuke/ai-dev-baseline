---
name: baseline-kickoff
description: 新しいシステム開発プロジェクトやアプリケーションを始めるときに、要求管理と品質保証の骨組み（目的と成功基準、要件の表、V字モデルのトレーサビリティ表、IPA 非機能要求グレードの対応表、検査スクリプト、AI の開発ループの規則と CI）を用意する。新規リポジトリの立ち上げ、「プロジェクトを始めたい」「要件定義から始めたい」「エンタープライズ向けにきちんと作りたい」「V字モデルやトレーサビリティを入れたい」「Claude Code や Codex で開発する土台を作りたい」と言われたら、明示されていなくても使う。既存のプロジェクトにこの骨組みを後から入れるときにも使う。
---

# baseline-kickoff

新しいプロジェクトに、要求管理と品質保証の骨組みを用意する。従来の様式（V字モデル、トレーサビリティ、非機能要求グレード）を使い、AI 時代の運用（継続的な更新、機械での検査、人の承認）で回す。

括弧内の `P-xx` は、このリポジトリの `human/principles.md` の原則。規則の理由はそこにある。手元にこのリポジトリがあれば、迷ったときに原則と出典を読む。

## 進め方

### 1. 人に聞く（AI が決めない）

次は人が決めることなので、推測で埋めず、聞く（P-01、P-13、P-14）。答えが出ないものは「未定」として残し、5 の仮説に回す。

- このシステムで、誰の、どんな課題を解くのか。成功をどう測るのか
- 採用する標準と版、判断する責任者（P-08、P-25）。守るべき法令、契約、社内規則（P-06）。製品の出し先（EU など）や契約で、SBOM が求められるか（P-37）
- 例外なしに守ること（不変条件）。例: 他の利用者のデータを見せない、変更をすべて記録する
- 人の承認なしに変えてはいけないもの（権限の定義、セキュリティのテストなど）（P-30）
- AI を組み込むか。組み込むなら、AI に任せる判断と、人に確認させる条件（P-07）
- UX 評価が必要な場合は誰が評価するか（実際の利用者か、その代わりか）。PR/FAQ を書くか（任意。展開の仕方で決める）（P-18）

### 2. 文書の骨組みを置く

`scripts/init_project.py` で、`assets/` のテンプレートをプロジェクトに写す。手で写さない。写し忘れと、写すときの書き換えを防ぐため（P-36）。既にあるファイルは上書きされない。Codex を使うなら `--agents-md` を付ける。

```
python <このスキルのフォルダ>/scripts/init_project.py <プロジェクトのパス>
```

写したあと、テンプレートの例の行は消し、1 で聞いた内容で埋める。写される先は次のとおり。

| テンプレート | 置き先 | 内容 |
|---|---|---|
| `assets/goals.md` | `docs/goals.md` | 目的と成功基準（P-01） |
| `assets/requirements.md` | `docs/requirements.md` | 要件の表（P-02、P-04、P-05） |
| `assets/traceability.md` | `docs/traceability.md` | V字モデルの対応表（P-10、P-11） |
| `assets/verification-levels.md` | `docs/verification-levels.md` | 工程とテストの種類の対応（P-11、P-12） |
| `assets/profiles/nfr/ipa-nfr-2018/nfr-grade-mapping.md` | `docs/nfr-grade-mapping.md` | IPA 非機能要求グレード2018 の対応表（P-20、P-21、P-25） |
| `assets/CLAUDE.md` | `CLAUDE.md`（Codex なら `AGENTS.md`） | AI の開発ループの規則 |
| `assets/check_trace.py` | `scripts/check_trace.py` | 文書の対応の検査（P-36） |
| `assets/profiles/nfr/ipa-nfr-2018/nfr-catalog.txt` | `scripts/nfr-catalog.txt` | 非機能の中項目の照合用一覧（P-20、P-36） |
| `assets/check-trace.yml` | `.github/workflows/check-trace.yml` | PR で文書の対応を検査する CI（P-36） |
| `assets/check_human_approval.py`、`assets/github_approval.py` | `scripts/` | 判断の比較と GitHub 連携（P-30） |
| `assets/human-approval*.json`、`assets/human-approval.md` | `.github/human-approval.json`、`docs/human-approval.md` | 承認者 1 名と運用手順。既存では追加保護を監査し、強制への移行は人が決める（P-30） |
| `assets/human-gate.yml` | `.github/workflows/human-gate.yml` | 人の承認が必要な変更を止める CI（P-30） |

要件の書き方は `baseline-requirements`、検証とトレーサビリティは `baseline-verification`、非機能は `baseline-nfr`、AI の開発ループは `baseline-ai-guardrails` のスキルに従う。

非機能要求は既定で `--nfr-profile ipa-nfr-2018` を使い、`assets/profiles/nfr/ipa-nfr-2018/profile.json` を `scripts/nfr-profile.json` に配置する。指定された標準が未対応なら代替せずに伝える。既存の対応表は上書きしない。旧形式の追加観点は根拠を確認し、必要なら標準の対象外の要件として記録する（P-20、P-24、P-25）。 旧版の E.10 は保持する。再配布前に licenses/ の MIT 表示と IPA の使用条件・変更表示を確認し、不足分は初期化の再実行で補う。

### 任意の開発手順（P-08、P-09、P-26）

DS-930 を採用した場合は初期化後、開発中、リリース前にそれぞれ `--ds930-check initial`、`--ds930-check development`、`--ds930-check release` を使える。未確認の事実や証跡を補作しない。記入状況と人が判断する範囲を区別して報告する（P-08、P-26）。

導入先がデジタル庁の AI駆動開発実践ガイドブック第1.0版を選んだ場合だけ、初期化と更新確認に `--development-profile ds-930` を追加する。IPA の非機能項目は変えない。配置した `docs/development/ds-930.md` を開き、対象工程と優先関係の根拠を記入し、1.3～2.3 の確認表と原典 2.4 の各リストを確認する機会と判断者を整理する。設定例の適用や採否は人に委ねる。

### 3. 検査を動かす

既存のプロジェクトにベースラインの更新を取り込むときは、`init_project.py <プロジェクトのパス> --diff` で、テンプレートとの違い（足りない表や列、スクリプトの差分）を表示し、直す（P-36）。承認規則の改訂に警告が出たら、対象文書と変更履歴を人に示し、独自の保護を残して反映する範囲を確認する。改訂番号だけを更新しない（P-30）。

`python scripts/check_trace.py` を実行し、合格させる。生成した CI が動くことを確認する。既存の CI がある場合は不足する検査を統合する（P-36）。単体テストは別に設定する（P-15）。

### 4. 人の承認を待つ

次は AI が作った案のまま確定させない。PR に「人の承認が必要」と書いて、所有者の確認を待つ（P-13、P-14）。

- `docs/goals.md` の目的と成功基準
- `docs/requirements.md` の要件と、その状態（承認は人だけが行う）
- 不変条件と、人の承認が必要なものの一覧（`CLAUDE.md`）
- 非機能の「対象外」と「未定」の判断

### 5. 未定のものを仮説にする

1 で決まらなかったことは、未決定の理由、必要な情報、見直しの条件を書いて残す（P-03、P-22）。空欄や「TBD」だけにしない。

## 報告

立ち上げの PR には、次を書く（P-34）。

- 作ったファイルと、テンプレートから変えた点
- 人が決めたことと、AI が仮に置いたことの区別
- 人の承認を待っている項目
- 実行した検査と、実行していない検査
