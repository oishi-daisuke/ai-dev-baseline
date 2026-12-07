# 出典の一覧

原則（[principles.md](principles.md)）が根拠にする文書です。ID は原則から参照します。

- **確認の状態:**
  - **本文確認:** 原典の本文を読み、原則の要旨と食い違わないことを確かめた
  - **存在確認:** 公式のページや信頼できる紹介で、文書の存在、名称、版を確かめた。本文は読んでいない
  - **未確認:** 作成者の知識だけで書いた。名称、版、URL を人が確かめる必要がある
- **確認日:** 確認の状態を最後に確かめた日
- 本文は転載しません。名称、版、URL、要旨だけを書きます。

`scripts/check_baseline.py` は、「未確認」の出典を警告として表示します。

## 日本の公的な文書

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-IPA-RM | AI時代の要求管理ハンドブック ～経営・現場・開発がともに描く、問いから実現への道筋～ | IPA デジタル＆AIシステムズ・デザインセンター | Ver.1.0.0（2026-11-05）、Ver.1.0.1（2026-12-04） | https://www.ipa.go.jp/digital/kaihatsu/youkyu-kanri.html | 本文確認 | 2026-12-05 |
| SRC-IPA-NFR | 非機能要求グレード2018 | IPA | 2018年4月（公式ページは 2023年8月時点のアーカイブ） | https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ent03-b.html | 本文確認 | 2026-12-07 |
| SRC-IPA-UREQ | ユーザのための要件定義ガイド 第2版 要件定義を成功に導く128の勘どころ | IPA | 第2版（2019-12-20 公開。第2版2刷 2021-12-13） | https://www.ipa.go.jp/archive/publish/tn20191220.html | 本文確認 | 2026-12-07 |
| SRC-SLCP | 共通フレーム2013（SLCP-JCF2013） | IPA | 2013-03-04 発行。本文は有償（電子書籍）。無償の抜粋は第3部のみ | https://www.ipa.go.jp/publish/secbooks20130304.html | 存在確認 | 2026-12-07 |
| SRC-METI-AI | AI事業者ガイドライン | 総務省、経済産業省 | 第1.1版（2025-03-28） | https://www.soumu.go.jp/main_content/001059300.pdf | 存在確認 | 2026-12-05 |
| SRC-AIST-GENAI | 生成AI品質マネジメントガイドライン | 産業技術総合研究所 | 第1版（2025-05-26） | - | 存在確認 | 2026-12-05 |
| SRC-QA4AI | AIプロダクト品質保証ガイドライン | QA4AI コンソーシアム | - | https://www.qa4ai.jp/download | 存在確認 | 2026-12-05 |

## 国際規格

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-ISO29148 | ISO/IEC/IEEE 29148 Systems and software engineering — Life cycle processes — Requirements engineering | ISO/IEC/IEEE | Edition 2（2018-11）。2024 年に見直しで継続。改訂版（DIS）が作成中 | https://www.iso.org/standard/72089.html | 存在確認 | 2026-12-07 |
| SRC-ISO15288 | ISO/IEC/IEEE 15288 Systems and software engineering — System life cycle processes | ISO/IEC/IEEE | Edition 2（2023-05） | https://www.iso.org/standard/81702.html | 存在確認 | 2026-12-07 |
| SRC-ISO25010 | ISO/IEC 25010 Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model | ISO/IEC | Edition 2（2023-11） | https://www.iso.org/standard/78176.html | 存在確認 | 2026-12-07 |
| SRC-ISO29119 | ISO/IEC/IEEE 29119 Software and systems engineering — Software testing（Part 1: General concepts ほか） | ISO/IEC/IEEE | 29119-1 は Edition 2（2022-01） | https://www.iso.org/standard/81291.html | 存在確認 | 2026-12-07 |
| SRC-ISO9241-11 | ISO 9241-11 Ergonomics of human-system interaction — Part 11: Usability: Definitions and concepts | ISO | Edition 2（2018-03）。2023 年に見直しで継続 | https://www.iso.org/standard/63500.html | 存在確認 | 2026-12-07 |
| SRC-ISO9241-210 | ISO 9241-210 Ergonomics of human-system interaction — Part 210: Human-centred design for interactive systems | ISO | Edition 2（2019-07）。2025 年に見直しで継続 | https://www.iso.org/standard/77520.html | 存在確認 | 2026-12-07 |
| SRC-WCAG | Web Content Accessibility Guidelines（WCAG）2.2 | W3C | W3C 勧告（初版 2023-10-05、現行 2024-12-12） | https://www.w3.org/TR/WCAG22/ | 存在確認 | 2026-12-07 |

## セキュリティと AI のリスク

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-OWASP-AGENTIC | OWASP Top 10 for Agentic Applications | OWASP GenAI Security Project | 2026 年版（2025-12-09 公開） | https://genai.owasp.org/resource/2025-12-09/owasp-top-10-for-agentic-applications-for-2026 | 存在確認 | 2026-12-05 |
| SRC-OWASP-LLM | OWASP Top 10 for LLM Applications | OWASP GenAI Security Project | 2026 年版 | https://genai.owasp.org/ | 存在確認 | 2026-12-05 |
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

## 書籍

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-WB | Working Backwards: Insights, Stories, and Secrets from Inside Amazon（Colin Bryar、Bill Carr 著）。PR/FAQ の手法 | St. Martin's Press | 2021-02-09（ISBN 9781250267597） | https://search.worldcat.org/title/1200036967 | 存在確認 | 2026-12-07 |

## 確認の記録

本文確認の根拠と、誰が確かめたかの記録です。

- **SRC-IPA-NFR（2026-12-07）:** 所有者の依頼で、AI（Claude）が原典を読んで照合し、所有者が「本文確認」にすることを決めた。原典は、公式ページの「非機能要求グレード本体（日本語版）、利用ガイド［活用編］一括ダウンロード」（ZIP）に含まれる、項目一覧、樹系図、利用ガイド［解説編］（いずれも 2018年4月）。確かめたこと:
  - 大項目は 6 つ、中項目は A.1〜F.5 の 35 件で、番号、順序、名前が `skills/baseline-kickoff/assets/nfr-grade-mapping.md` と一致する（区切りの文字 2 件を、この確認に合わせて直した）
  - 使用性（ユーザビリティ）は、システム基盤の性質ではないとして対象外にしている（利用ガイド［解説編］の表 1.3.3.1 と 5.2.1）
  - 原典の使用条件で、改変や公衆送信が禁じられているので、このリポジトリには中項目の名前と、該当する箇所の番号だけを書く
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

