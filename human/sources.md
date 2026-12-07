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
| SRC-IPA-UREQ | ユーザのための要件定義ガイド 第2版 | IPA | 2019 | - | 未確認 | 2026-12-05 |
| SRC-SLCP | 共通フレーム2013（SLCP-JCF2013） | IPA | 2013 | - | 未確認 | 2026-12-05 |
| SRC-METI-AI | AI事業者ガイドライン | 総務省、経済産業省 | 第1.1版（2025-03-28） | https://www.soumu.go.jp/main_content/001059300.pdf | 存在確認 | 2026-12-05 |
| SRC-AIST-GENAI | 生成AI品質マネジメントガイドライン | 産業技術総合研究所 | 第1版（2025-05-26） | - | 存在確認 | 2026-12-05 |
| SRC-QA4AI | AIプロダクト品質保証ガイドライン | QA4AI コンソーシアム | - | https://www.qa4ai.jp/download | 存在確認 | 2026-12-05 |

## 国際規格

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-ISO29148 | ISO/IEC/IEEE 29148 Systems and software engineering — Life cycle processes — Requirements engineering | ISO/IEC/IEEE | 2018 | - | 未確認 | 2026-12-05 |
| SRC-ISO15288 | ISO/IEC/IEEE 15288 Systems and software engineering — System life cycle processes | ISO/IEC/IEEE | 2023 | - | 未確認 | 2026-12-05 |
| SRC-ISO25010 | ISO/IEC 25010 Product quality model（SQuaRE） | ISO/IEC | 2023 | - | 未確認 | 2026-12-05 |
| SRC-ISO29119 | ISO/IEC/IEEE 29119 Software testing | ISO/IEC/IEEE | - | - | 未確認 | 2026-12-05 |
| SRC-ISO9241-11 | ISO 9241-11 Ergonomics of human-system interaction — Part 11: Usability: Definitions and concepts | ISO | 2018 | - | 未確認 | 2026-12-05 |
| SRC-ISO9241-210 | ISO 9241-210 Ergonomics of human-system interaction — Part 210: Human-centred design for interactive systems | ISO | 2019 | - | 未確認 | 2026-12-05 |
| SRC-WCAG | Web Content Accessibility Guidelines（WCAG）2.2。日本では JIS X 8341-3 が対応する | W3C | 2.2 | https://www.w3.org/TR/WCAG22/ | 未確認 | 2026-12-05 |

## セキュリティと AI のリスク

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-OWASP-AGENTIC | OWASP Top 10 for Agentic Applications | OWASP GenAI Security Project | 2026 年版（2025-12-09 公開） | https://genai.owasp.org/resource/2025-12-09/owasp-top-10-for-agentic-applications-for-2026 | 存在確認 | 2026-12-05 |
| SRC-OWASP-LLM | OWASP Top 10 for LLM Applications | OWASP GenAI Security Project | 2026 年版 | https://genai.owasp.org/ | 存在確認 | 2026-12-05 |
| SRC-NIST-SSDF | NIST SP 800-218 Secure Software Development Framework、SP 800-218A（生成 AI 向けの拡張） | NIST | - | - | 未確認 | 2026-12-05 |
| SRC-NIST-AIRMF | NIST AI RMF 1.0、NIST AI 600-1（生成 AI プロファイル） | NIST | - | - | 未確認 | 2026-12-05 |
| SRC-METI-SBOM | ソフトウェア管理に向けたSBOM（Software Bill of Materials）の導入に関する手引 | 経済産業省 | ver 2.0 | - | 未確認 | 2026-12-07 |
| SRC-NTIA-SBOM | The Minimum Elements For a Software Bill of Materials (SBOM) | NTIA（米国商務省） | 2021 | - | 未確認 | 2026-12-07 |
| SRC-EU-CRA | Cyber Resilience Act（Regulation (EU) 2024/2847） | 欧州連合 | 2024 | - | 未確認 | 2026-12-07 |

## 実践の記録

公的な文書ではありませんが、原則を決めるときに使った実践の記録です。

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-VMPORTAL | vm-portal のレビューで見つかった点（Issue #66〜#75） | このベースラインの所有者 | 2026-12-05（`main` の `0f17c16` を対象） | https://github.com/oishi-daisuke/vm-portal | 本文確認 | 2026-12-05 |

## 書籍

| ID | 名称 | 発行者 | 版、公開日 | URL | 確認の状態 | 確認日 |
|---|---|---|---|---|---|---|
| SRC-WB | Working Backwards（Colin Bryar、Bill Carr 著）。PR/FAQ の手法 | St. Martin's Press | 2021 | - | 未確認 | 2026-12-05 |

## 確認の記録

本文確認の根拠と、誰が確かめたかの記録です。

- **SRC-IPA-NFR（2026-12-07）:** 所有者の依頼で、AI（Claude）が原典を読んで照合し、所有者が「本文確認」にすることを決めた。原典は、公式ページの「非機能要求グレード本体（日本語版）、利用ガイド［活用編］一括ダウンロード」（ZIP）に含まれる、項目一覧、樹系図、利用ガイド［解説編］（いずれも 2018年4月）。確かめたこと:
  - 大項目は 6 つ、中項目は A.1〜F.5 の 35 件で、番号、順序、名前が `skills/baseline-kickoff/assets/nfr-grade-mapping.md` と一致する（区切りの文字 2 件を、この確認に合わせて直した）
  - 使用性（ユーザビリティ）は、システム基盤の性質ではないとして対象外にしている（利用ガイド［解説編］の表 1.3.3.1 と 5.2.1）
  - 原典の使用条件で、改変や公衆送信が禁じられているので、このリポジトリには中項目の名前と、該当する箇所の番号だけを書く
