# ai-dev-baseline

AI（Claude Code、Codex など）でシステムを開発するときの、要求管理と品質保証のベースラインです。新しいプロジェクトを始めるときに、AI がこのリポジトリのスキルを使って、文書の骨組み、検査、開発ループの守りを用意します。

日本のエンタープライズやインフラの現場で使われてきた考え方（V字モデル、トレーサビリティ、IPA 非機能要求グレード）を土台にし、IPA の「AI時代の要求管理ハンドブック」などの AI 時代の考え方で運用を組み立てます。従来の様式をなぞるのは、それに慣れた技術者や組織に理解してもらうためです。

**公開準備中（初期公開予定 v0.1.0）**　「本文確認」には、所有者自身が原典を読んだ場合と、AI が原典を照合し、所有者がその結果を確認して採用を決めた場合があります。「存在確認」は資料の存在や書誌情報の確認に留まります。[出典一覧](human/sources.md)で所有者の確認状態を、[照合記録](human/source-verification.md)で AI の調査範囲を確認できます。特定の標準への適合は保証しません。

[まず試す](#まず試す) ・ [スキルの導入](#導入) ・ [既存プロジェクトの更新](#導入先の更新) ・ [変更履歴](CHANGELOG.md) ・ [貢献方法](CONTRIBUTING.md) ・ [セキュリティ報告](SECURITY.md)

## まず試す

Git と Python 3.12 を用意します。検証対象は Windows と Ubuntu です。macOS と他の Python バージョンは初回公開の保証範囲外です。初期化と文書検査には Python の標準ライブラリだけを使い、AI ツールや GitHub への接続は不要です。

リポジトリの読み取り権限がある環境で、作業用フォルダから以下を実行します。取得済みならリポジトリのルートで `mkdir` から始めます。例では隣に新しい空のフォルダを作ります。

```bash
git clone https://github.com/oishi-daisuke/ai-dev-baseline.git
cd ai-dev-baseline
mkdir ../baseline-demo
python skills/baseline-kickoff/scripts/init_project.py ../baseline-demo
python ../baseline-demo/scripts/check_trace.py --template
```

Codex 用に生成する場合は、初期化コマンドの末尾に `--agents-md` を付けます。成功すると `../baseline-demo` に `CLAUDE.md`（Codex は `AGENTS.md`）、`docs/requirements.md`、`docs/nfr-grade-mapping.md`、検査用の `scripts/`、`.github/`、`licenses/` ができ、最後の検査が終了コード 0 で終わります。既定では IPA のみを使います。

[スキルを導入](#導入)したら、生成先を AI ツールで開き、例えば次のように依頼します。

> baseline-requirements を使い、目的と成功基準を私に確認してから、要件の候補と受け入れ条件を提案してください。承認と見送りは私が判断します。

`--template` はひな形の確認用です。通常の CI では例や仮の記入欄が残っていると不合格になります。生成先で目的・要件・追跡表・非機能要求を記入し、`python scripts/check_trace.py` で指摘された文書を確認してください。承認が必要な変更は[導入・運用手順](skills/baseline-kickoff/assets/human-approval.md)に従います。

## 2 つの領域

| 領域 | 場所 | 誰が書くか | 誰が読むか |
|---|---|---|---|
| 人間の領域 | [`human/`](human/) | 人が書き、レビューし、保守する。AI は変更を提案できるが、人の承認なしに変えない | 人と AI |
| AI の領域 | [`skills/`](skills/) | AI が使う指示とテンプレート。人の領域の原則から導き、変更は PR でレビューする | AI |

人の領域が「何が正しいか」を決め、AI の領域は「それをどう実行するか」を書きます。AI の領域のすべての規則は、人の領域の原則（`P-xx`）を参照し、原則は出典（`SRC-xx`）を参照します。[`scripts/check_baseline.py`](scripts/check_baseline.py) は参照 ID の存在や使用状況、文書構造、出典情報、配布物の整合性を検査します。各規則が参照する原則の意味と合うか、原典の解釈や要求が妥当かは[人がレビューします](human/review-checklist.md)。

```text
出典（SRC-xx） ← 原則（P-xx） ← スキルの規則
human/sources.md   human/principles.md   skills/*/SKILL.md、references/
```

## 保護対象の変更を承認する手順

[human-gate](.github/workflows/human-gate.yml) は既定ブランチの設定と [変更判定](scripts/check_human_approval.py) を使用します。本体では human/、AGENTS.md・CLAUDE.md、baseline-ai-guardrails の SKILL.md と references/、.github/、検査、テスト、配布用 assets/ と scripts/、ライセンスを保護します。

[承認設定](.github/human-approval.json) の指定者 1 名が PR の最新コミットを確認し、会話欄に `human-approved <最新コミットの40桁のSHA>` の 1 行だけを投稿します（山括弧を除く）。その後、指定者が human-approved ラベルを付けます。追加コミット後は新しい SHA でコメントし、ラベルを付け直してください。取り消しはラベルを外します。AI は承認を代行しません。

新規導入は強制、従来の配布先への追加保護は監査から開始します。配布先の要件表では「承認」に関わる変更を常時保護し、「見送り」の確定・更新・撤回・削除を追加保護します。組織では指定者の設定が必要です。判定結果を確認できない場合はマージを止めます。マージを制限するには GitHub 側で head の `gate` と本体の `check`（配布先は `trace`）を必須にしてください。[導入・移行と GitHub 設定](skills/baseline-kickoff/assets/human-approval.md) と [判断記録 0006](human/decisions/0006-human-approval.md) を参照してください。

## 人が読む順番

1. [基本方針](human/principles.md): このベースラインが採る原則と、その根拠
2. [出典の一覧](human/sources.md): 原則の出典、版、確認の状態と [AI の照合記録](human/source-verification.md)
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

- Claude Code: プラグインとして入れる（`/plugin marketplace add oishi-daisuke/ai-dev-baseline` の後に `/plugin install ai-dev-baseline@ai-dev-baseline`。[Claude Code の導入手順](https://code.claude.com/docs/en/plugins/install)を参照）。または `skills/` の各フォルダを `~/.claude/skills/` か、プロジェクトの `.claude/skills/` に置く。
- Codex: `skills/` の各フォルダを `~/.codex/skills/` に置く。

スキルは `human/` の原則を ID で参照します。原則の本文を読ませたいときは、このリポジトリごと置いてください。

### 非機能要求のプロファイル

既定は [IPA 非機能要求グレード2018](skills/baseline-kickoff/assets/profiles/nfr/ipa-nfr-2018/profile.json) です。初回公開で選べる非機能要求はこの 1 種類です。既存のフォルダを指定します。Codex の場合は各コマンドに `--agents-md` を付けます。

```bash
python skills/baseline-kickoff/scripts/init_project.py ./project --nfr-profile ipa-nfr-2018
python skills/baseline-kickoff/scripts/init_project.py ./project --nfr-profile ipa-nfr-2018 --development-profile ds-930 --diff
```

1 行目は通常の初期化と同じです。2 行目は DS-930 を併用した場合の差分を表示します。追加する場合は `--diff` を外します。DS-930 の有無は IPA の項目に影響しません。

このプロファイルには、IPA「[非機能要求グレード2018](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ent03-b.html)」の大項目 6 分類の名称と、中項目 35 件の番号・名称を収録しています。原典の Excel・PDF ファイル、各項目の詳細な定義、要求レベル、解説資料は同梱していません。要求水準を決める際は、リンク先の原典を参照してください。

対応表の「対象・一部・対象外・未定」は、本プロジェクトで検討状況を記録するための区分です。IPA 由来の項目情報に適用する使用条件は[第三者の権利と再配布](THIRD_PARTY_NOTICES.md)にまとめています。

- `scripts/nfr-profile.json` に出典・版・件数とカタログの照合値を記録します。定義と `scripts/nfr-catalog.txt` は一緒に管理します。
- `docs/nfr-grade-mapping.md` で 35 件を確認します。対応する中項目がない非機能要件には出所と理由を記入します。UX やアクセシビリティを一律に追加しません。判断の妥当性は人が確認します。
- 改訂 1 は E.10 を「Web対策」に統一しました。旧版はそのまま利用できます。初期化を再実行すると不足している表示ファイルを追加します。既存ファイルは更新しません。
- 移行時は --diff で確認し、定義・カタログと対応表の E.10 を一緒に更新してください。記入内容を維持し、新しい検査スクリプトと人間レビュー用ワークフローの差分も反映してください。再配布前に licenses/ の内容を確認してください。改訂 1 の対応表では著作権表示、使用条件リンク、同梱条件への案内も検査します。改訂前は欠落を警告します。

#### 未定項目の記録（P-22）

新しい対応表は 8 列です。「未定」は末尾の 3 列をそれぞれ記入します。

| 理由、現時点の内容 | 必要な情報 | 見直しの条件 |
|---|---|---|
| 利用規模が未確定 | 営業部の想定同時利用者数 | 契約締結時に再評価する |

通常の検査では空欄、`-`、`未定`、`TODO`、`TBD`、`pending` などの単独の未記入語と記入用の定型文を検出します。特定の動詞は要求しません。記述が判断に十分かは人が確認します。ほかの区分も理由は必須で、末尾 2 列は空欄か `-` にできます。

旧 6 列の表は従来の自由記述の検査を継続します。初期化で既存の表や検査スクリプトは書き換わりません。移行する場合は先に検査スクリプトを更新し、[新しい対応表](skills/baseline-kickoff/assets/profiles/nfr/ipa-nfr-2018/nfr-grade-mapping.md)に合わせて見出し・区切り行・全 35 行に 2 列を追加してください。未定の記録を 3 欄に分け、`python scripts/check_trace.py` で確認します。IPA の項目番号やカタログはこの列追加では変わりません。

#### 旧形式からの更新

1. 先に `--diff` を実行します。差分ありは終了コード 1 です。通常実行は不足ファイルだけを追加し、既存の文書・スクリプト・CI・DS-930 記録を上書きしません。
2. 旧形式のままでも従来の検査を利用できます。新しい検査に切り替える場合は、定義、カタログ、`scripts/check_trace.py`、承認ワークフローと AI 向け規則を一緒にレビューします。新しい検査は旧形式の追加 2 行も読み取ります。
3. 新形式に移す場合は[新しい対応表](skills/baseline-kickoff/assets/profiles/nfr/ipa-nfr-2018/nfr-grade-mapping.md)のプロファイル表記と標準外の表を追加します。既存の評価記録と要件 ID を維持し、追加 2 行の参照先と判断理由を移してから旧表を外します。旧検査は新形式に未対応です。最後に導入先で `python scripts/check_trace.py` を実行してください。

### 任意の開発手順として DS-930 を使う

デジタル庁の[AI駆動開発実践ガイドブック（DS-930）](https://www.digital.go.jp/press/f6c7d91a-85ac-48ce-b5d8-c6dbb2495c79)第1.0版を参照する場合は、対象のプロジェクトで採用を決めてから、既存のフォルダを指定します。

```bash
python skills/baseline-kickoff/scripts/init_project.py ./project --development-profile ds-930
```

Codex では `--agents-md` を追加します。通常の初期化に加え、[適用記録](skills/baseline-kickoff/assets/profiles/development/ds-930.md)を `docs/development/ds-930.md` に配置します。既存ファイルは上書きしません。未指定なら追加しません。IPA の非機能要求の項目は変わりません。

開発開始時やリリース前などに原典 2.4 の該当リストを開き、判断と証跡を記録します。導入前の確認や記録ファイルの削除を検出するには上のコマンドに `--diff` を追加します。導入済みのファイルは通常の `--diff` でも認識します。出典、見出し、工程別の節と確認対象、確認欄 A～E の欠落や重複を検出します。既存の記録には不足欄だけを手で補い、判断・証跡を残してください。[判断記録 0005](human/decisions/0005-development-profiles.md) に、原則の参照先と開発手順の採用を分ける理由を記載しています。判断の妥当性や DS-930 への適合は自動判定しません。

#### DS-930 の段階別検査

採用済みのプロジェクトに対して、必要な段階を選んで実行します。各コマンドは読み取り専用です。

```bash
python skills/baseline-kickoff/scripts/init_project.py ./project --ds930-check initial
python skills/baseline-kickoff/scripts/init_project.py ./project --ds930-check development
python skills/baseline-kickoff/scripts/init_project.py ./project --ds930-check release
```

構造の不備やファイルの欠落は全段階で終了コード 1 です。initial は構造のみ、development は記入漏れを警告（終了コード 0）、release は記入漏れをエラー（終了コード 1）にします。既存の初期化、`--diff`、通常の CI には追加検査を自動適用しません。

適用範囲の 4 欄を埋め、責任者・決定日は `品質担当・2026-12-22` と記録します。A～E の新しい 10 列では採否（採用／対象外）、理由、判断者、判断日（YYYY-MM-DD）を分けます。採用時は対象版、確認結果、証跡への参照が必須です。要件がある場合は `docs/requirements.md` の ID をカンマで区切り、なければ `-` とします。

証跡欄には外部記録の参照（例 `PR #42`）または `個別記録` を記入します。後者は適用記録の「原典と確認結果の対応」に原典の目印（例 `1.0・2.4 B・テスト`）、対象版と任意の要件（例 `v1.2・REQ-001`）、結果、判断者・日付、証跡の参照を残します。リスト記号と対象版が一致し、採用行で指定した要件 ID をすべて含む記録が必要です。複数の記録に分けても構いません。公開可能な参照だけを使い、機密情報や生ログは組織内で管理します。

旧 5 列は上書きせず、従来の `採用：理由`、`担当・2026-12-22`、`確認済み・PR #42` を読み取ります。対象版の照合は新形式で行います。移行時は履歴を残し、A～E の表全体を置き換えて各欄に分けてください。

記入した要件 ID は要件表と照合します。工程別の実施状況、個別設問の網羅性、参照先の実在、承認や適合の妥当性は人が確認します。旧記録は上書きしません。新しい検査を使う際は履歴を残して記入形式を合わせてください。原典の改訂時は版ごとに記録を分け、責任者が再評価して移行を決めます。

## 検査

```bash
python scripts/check_baseline.py
python -m unittest discover -s tests -v
```

Python 3.12 で検査します。テストは一時ディレクトリにプロジェクトを作成し、通常モードでの文書検査と所有者の承認判定を確認します。GitHub への接続は不要です。

### 導入先の更新

更新前に [CHANGELOG](CHANGELOG.md) を確認します。`--diff` は AI 指示、要件表、承認手順の「承認規則の改訂」を確認します。番号がない場合や配布版と異なる場合は WARN を表示します。警告だけなら終了コードは 0 です。番号の一致は本文や設定の一致を保証しません。該当箇所を人が比較し、独自の規則を残して必要な変更を反映してから番号を更新してください。

既存プロジェクトでは、先に `python skills/baseline-kickoff/scripts/init_project.py <対象フォルダ> --diff` を実行します。Codex では `--agents-md` も付けます。差分を確認し、同じコマンドから `--diff` を外して不足ファイルを追加します。既存ファイルは上書きしないため、検査スクリプトと承認ワークフローの変更は個別に反映してください。

文書検査用の `check-trace.yml` と非機能項目の一覧 `scripts/nfr-catalog.txt` を含めて更新します。文書検査が確認するのは参照先と記載内容の整合性です。単体テストの実行と合否の確認にはプロジェクト固有の CI が必要です。

## ライセンス

独自部分には [MIT ライセンス](LICENSE) を適用します。独自のひな形に記入して作成したプロジェクト文書では MIT 表示を省略できます。ひな形自体、スクリプト、第三者の資料は省略の対象外です。

IPA 由来の項目を含む場合は [第三者の権利と再配布](THIRD_PARTY_NOTICES.md) と [IPA の使用条件](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ent03-b-1.html) を確認してください。
