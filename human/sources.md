# 出典の一覧

原則（[principles.md](principles.md)）が根拠にする文書です。ID は原則から参照します。[照合記録](source-verification.md) に AI が調べた範囲、各資料の役割、採用版の変更履歴を示します。AI の照合では所有者の確認状態・確認日を更新しません。[判断記録 0007](decisions/0007-source-scope.md) に従い、採用版を固定します。新版は関連箇所の差分と原則・プロファイルへの影響を確認し、所有者の判断と理由を記録してから採用します。従来の確認日は新版の本文確認を示しません。

- **確認の状態:**
  - **本文確認:** 原典の本文を読み、原則の要旨と食い違わないことを確かめた
  - **存在確認:** 公式のページや信頼できる紹介で、文書の存在、名称、版を確かめた。所有者による本文確認は未完了
  - **未確認:** 作成者の知識だけで書いた。名称、版、URL を人が確かめる必要がある
- **確認日:** 確認の状態を最後に確かめた日
- 本文は転載しません。再配布に必要な使用条件と許諾された IPA 項目情報は例外です。名称、版、URL、要旨だけを書きます。

`scripts/check_baseline.py` は、「未確認」の出典を警告として表示します。

## 日本の公的な文書

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-DS930 | AI駆動開発実践ガイドブック（DS-930） | デジタル庁 | 第1.0版（2026-12-17） | https://www.digital.go.jp/assets/contents/node/basic_page/field_ref_resources/e2a06143-ed29-4f1d-9c31-0f06fca67afc/d6556305/20261217_resources_standard_guidelines_guideline_01.pdf | 存在確認 | 2026-12-18 |
| SRC-IPA-RM | AI時代の要求管理ハンドブック ～経営・現場・開発がともに描く、問いから実現への道筋～ | IPA デジタル＆AIシステムズ・デザインセンター | Ver.1.0.0（2026-11-05）、Ver.1.0.1（2026-12-04） | https://www.ipa.go.jp/digital/kaihatsu/youkyu-kanri.html | 本文確認 | 2026-12-05 |
| SRC-IPA-NFR | 非機能要求グレード2018 | IPA | 2018年4月（公式ページは 2023年8月時点のアーカイブ） | https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ent03-b.html | 本文確認 | 2026-12-07 |
| SRC-IPA-UREQ | ユーザのための要件定義ガイド 第2版 要件定義を成功に導く128の勘どころ | IPA | 第2版（2019-12-20 公開。第2版2刷 2021-12-13） | https://www.ipa.go.jp/archive/publish/tn20191220.html | 本文確認 | 2026-12-07 |
| SRC-SLCP | 共通フレーム2013（SLCP-JCF2013） | IPA | 2013-03-04 発行。本文は有償（電子書籍）。無償の抜粋は第3部のみ | https://www.ipa.go.jp/publish/secbooks20130304.html | 存在確認 | 2026-12-07 |
| SRC-METI-AI | AI事業者ガイドライン | 総務省、経済産業省 | 第1.2版（2026-03-31） | https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/pdf/20260331_1.pdf | 存在確認 | 2026-12-05 |
| SRC-AIST-GENAI | 生成AI品質マネジメントガイドライン | 産業技術総合研究所 | 第1版（2025-05-26）IPRI-TR-2025-01 / CPSEC-TR-2025001 | https://qai.pj.aist.go.jp/guidelines/generative-ai/index.html | 存在確認 | 2026-12-05 |
| SRC-QA4AI | AIプロダクト品質保証ガイドライン | QA4AI コンソーシアム | 2025.04版（2025-04-10） | https://www.qa4ai.jp/ | 存在確認 | 2026-12-05 |

## 国際規格

29119-1 は関連規格としてのみ掲載します。他の 5 規格は[過去の出典と照合記録](source-verification.md)に保存しています。

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-ISO29119 | ISO/IEC/IEEE 29119-1 Software and systems engineering — Software testing — Part 1: General concepts | ISO/IEC/IEEE | 29119-1 は Edition 2（2022-01） | https://www.iso.org/standard/81291.html | 存在確認 | 2026-12-07 |
| SRC-WCAG | Web Content Accessibility Guidelines（WCAG）2.2 | W3C | W3C 勧告（初版 2023-10-05、採用版 2024-12-12） | https://www.w3.org/TR/2024/REC-WCAG22-20241212/ | 存在確認 | 2026-12-07 |

## セキュリティと AI のリスク

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-OWASP-AGENTIC | OWASP Top 10 for Agentic Applications | OWASP GenAI Security Project | 2026 年版（2025-12-09 公開） | https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ | 存在確認 | 2026-12-05 |
| SRC-OWASP-LLM | OWASP Top 10 for LLM Applications | OWASP GenAI Security Project | 2026 年版 | https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/ | 存在確認 | 2026-12-05 |
| SRC-NIST-SSDF | NIST SP 800-218 Secure Software Development Framework (SSDF) Version 1.1、SP 800-218A（生成 AI と汎用基盤モデル向けのコミュニティプロファイル） | NIST | 800-218 は 2022-02、800-218A は 2024-07 | https://doi.org/10.6028/NIST.SP.800-218 | 本文確認 | 2026-12-07 |
| SRC-NIST-AIRMF | NIST AI 100-1 AI Risk Management Framework (AI RMF 1.0)、NIST AI 600-1（生成 AI プロファイル） | NIST | AI 100-1 は 2023-01、AI 600-1 は 2024-07 | https://doi.org/10.6028/NIST.AI.100-1 | 本文確認 | 2026-12-07 |
| SRC-METI-SBOM | ソフトウェア管理に向けたSBOM（Software Bill of Materials）の導入に関する手引 | 経済産業省 | ver 2.0（2024-08-29） | https://www.meti.go.jp/press/2024/08/20240829001/20240829001.html | 本文確認 | 2026-12-07 |
| SRC-NTIA-SBOM | The Minimum Elements For a Software Bill of Materials (SBOM) | NTIA（米国商務省） | 2021-07-12 | https://www.ntia.gov/report/2021/minimum-elements-software-bill-materials-sbom | 本文確認 | 2026-12-07 |
| SRC-EU-CRA | Regulation (EU) 2024/2847 on horizontal cybersecurity requirements for products with digital elements（Cyber Resilience Act） | 欧州連合 | 2024-10-23 採択、2024-11-20 官報掲載。主な義務は 2027-12-11 から適用 | https://eur-lex.europa.eu/eli/reg/2024/2847/oj | 本文確認 | 2026-12-07 |

## 実践の記録

公的な文書ではありませんが、原則を決めるときに使った実践の記録です。

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-VMPORTAL | vm-portal のレビューで見つかった点（Issue #66〜#75） | このベースラインの所有者 | 2026-12-05（`main` の `0f17c16` を対象） | https://github.com/oishi-daisuke/vm-portal | 本文確認 | 2026-12-05 |

## プロジェクトの設計判断

以下は所有者が決めた管理方針です。外部標準の規定や適合性の証明には使用しません。

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-BASELINE-0004 | 要求の決定権と標準別プロファイル | 本プロジェクトの所有者 | 0004（2026-12-17） | [判断記録](decisions/0004-standards-profiles.md) | 本文確認 | 2026-12-22 |
| SRC-BASELINE-0006 | 人による承認と変更判定 | 本プロジェクトの所有者 | 0006（2026-12-26） | [判断記録](decisions/0006-human-approval.md) | 存在確認 | 2026-12-26 |

0006 は方針承認と記録本文の確認を区別し、初回登録は存在確認に留めています。

所有者は 2026-12-22 に判断記録 0004 の 8 項目をすべて A 案で承認しました。確認範囲は責任分担、要求の衝突時の判断、標準別管理、標準外の要求、独自の管理方法、条件付きで適用する要求、検査の限界、既存プロジェクトの移行です。判断記録 0005 の本文や外部資料の確認状態は変更していません。

## 書籍

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-WB | Working Backwards: Insights, Stories, and Secrets from Inside Amazon（Colin Bryar、Bill Carr 著）。PR/FAQ の手法 | St. Martin's Press | 2021-02-09（ISBN 9781250267597） | https://us.macmillan.com/books/9781250267597/workingbackwards/ | 存在確認 | 2026-12-07 |

## DS-930 の照合範囲

AI が第1.0版と原則を照合した箇所を示します。所有者による原典の確認が済むまで、出典一覧の「存在確認」を維持します。

| 原則 | 節 | 参照した考え方 |
|---|---|---|
| P-05、P-10 | 1.6.3、1.7.3、2.4 D | 文書の構造化と要件からテストまでの追跡 |
| P-13、P-14 | 1.4.1、1.6.3、2.2.7 | 人が負う責任、期待結果の確認、機械判定との分担 |
| P-16 | 1.6.3、2.2.7 | 実装から独立した検証とテストの有効性 |
| P-32 | 1.6.1、2.3.1～3 | 情報と操作の最小権限、外部連携の制御 |
| P-35 | 1.6.6、1.6.8、2.3.6 | 脆弱性とライセンスの確認、依存部品の管理 |

[判断記録 0005](decisions/0005-development-profiles.md) に、参考資料としての引用と開発手順の採用を区別する理由を記載しています。

## 確認の記録

本文確認の根拠と、誰が確かめたかの記録です。

- **SRC-IPA-NFR（2026-12-07）:** 所有者の依頼で、AI（Claude）が原典を読んで照合し、所有者が「本文確認」にすることを決めた。原典は、公式ページの「非機能要求グレード本体（日本語版）、利用ガイド［活用編］一括ダウンロード」（ZIP）に含まれる、項目一覧、樹系図、利用ガイド［解説編］（いずれも 2018年4月）。確かめたこと:
  - 当時の照合では大項目 6 件と中項目 35 件を確認した。表記の再照合結果は下記を参照。
  - 使用性（ユーザビリティ）は、システム基盤の性質ではないとして対象外にしている（利用ガイド［解説編］の表 1.3.3.1 と 5.2.1）
  - 当時の改変・公衆送信に関する記録は PDF 資料に関するもの。Excel 資料には別の条件がある。
- **SRC-IPA-NFR（2026-12-22、AI による再照合）** [配布 ZIP](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ps6vr700000077he-att/000028843.zip) の 06_活用シート.xls「非機能要求グレード活用シート」A3:C240 の結合セルを展開し、番号の先頭 2 階層で 238 行を集約。E.10 の「Web 対策」を「Web対策」に修正し、番号・大項目名・中項目名の全 35 件がカタログと対応表で一致。人の確認状態は変更していない。
  - SHA-256 は ZIP が 3631af89ea489fb509c74993e683fb2f2ac8b675e842da46e5e7f356d3056435、Excel が c2c37dd672e7b275e42647c9afba9ff2d02d1b24c6b2e89982e823da2da0b8f6。
  - [Excel 使用条件](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ent03-b-1.html) 第 2 項に基づき使用条件を同梱し、第 7 項の窓口を変更。詳細は [第三者の権利](../THIRD_PARTY_NOTICES.md) を参照。
- **残りの 15 件（2026-12-07）:** 所有者の依頼で、AI（Claude）が公式の発行元から原典を取得して照合し、所有者が反映を決めた。原典のファイルはリポジトリに入れていない。
  - **本文確認（6 件）:** 本文を読み、原則の要旨と食い違わないことを確かめた。
    - SRC-IPA-UREQ: 3.4 用語定義（要求を文書化し、合意したものを要件とする。表 3.4 で検証と妥当性確認を分ける）、5.1.1(2)（文章のあいまいさを排除する）
    - SRC-NIST-SSDF: PO.5.2 と PS.1.1（最小権限。対象は開発の環境とコードの保管）、PS.3.2（各リリースの全部品の来歴を、SBOM などで収集、保管、共有する。部品の更新のたびに更新する）、PW.4.4（部品の既知の脆弱性を、ツールで自動的に検出する）。**ライセンスの確認は SSDF にない**ため、P-35 の出典に SRC-METI-SBOM を加えた
    - SRC-NIST-AIRMF: MAP 2.3（データの収集と選択）、MAP 3.5（人による監督）、MEASURE 2.4 と MANAGE 4.1（運用後の監視）。不確実性は TEVV の測り方として扱われている
    - SRC-NTIA-SBOM: 最小要素の 3 区分（Data Fields、Automation Support、Practices and Processes）。機械で読める形式（SPDX、CycloneDX、SWID）と、生成の頻度（新しいビルドやリリースのたび）を含む
    - SRC-METI-SBOM: 6.1（SBOM に基づく脆弱性管理とライセンス管理）、形式（SPDX、CycloneDX、SWID）、SBOM の情報の定期的な更新
    - SRC-EU-CRA: 附属書 I 第 II 部 (1)（製造者は、少なくとも最上位の依存関係を含む SBOM を、一般的で機械で読める形式で作成する）。SBOM の公開は義務ではない（附属書 II の 9 は、公開する場合の記載）。この規則は原則として 2027-12-11 から適用
  - **存在確認（9 件）:** 公式のページで名称と版を確かめた。本文は読んでいない（ISO は有償で、プレビューには利用規約への同意が必要。共通フレーム2013 は有償の書籍で、無償の抜粋（第3部）だけを読んだ。WCAG と Working Backwards は、原則が依存する内容が名称と版だけのため）。ISO/IEC 25010:2023 の概要には、品質モデルが 9 つの特性からなると書かれている
  - **見つかった食い違い:** WCAG の名称に「日本では JIS X 8341-3 が対応する」と書いていたが、JIS X 8341-3 がどの版の WCAG に対応するかは確かめていないので、名称から外した

