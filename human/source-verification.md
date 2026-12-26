# 出典の照合記録

[出典一覧](sources.md)と[基本原則](principles.md)を照合するための記録です。AI が 2026-12-26 に調べた外部資料 15 件のうち現行 10 件と除外 5 件を分け、内部の判断記録 0006 を併記します。照合日は所有者の確認日と独立しています。公開範囲を超える原典の全文や、標準への適合は確認していません。

直接根拠は明記した主張、参考資料はその背景、関連規格は書誌上の関係、設計判断は運用の決定を示します。[判断記録 0007](decisions/0007-source-scope.md) に従い、表には主な役割を示し、主張ごとの違いは右端に記録します。新版を採用する際は旧版との差分、原則・プロファイルへの影響、採否と理由を「参照先の変更」に残します。資料が支える範囲と本プロジェクトの判断が異なる場合は右端に記載します。

## 現行の照合対象

| 出典 ID | 役割 | AI の照合範囲 | 照合日 | 対応原則 | 版、公開日 | 該当箇所と限界 |
|---|---|---|---|---|---|---|
| SRC-DS930 | 参考資料 | 関連節本文 | 2026-12-26 | P-05, P-10, P-13, P-14, P-16, P-32, P-35 | 第1.0版（2026-12-17） | 1.4.1、1.6.1・3・6・8、1.7.3、2.2.7、2.3.1～3・6、2.4 D。文書構造、追跡、人の責任、独立検証、権限、依存部品。原則別の対応は出典一覧を参照。 |
| SRC-SLCP | 参考資料 | 公開抜粋 | 2026-12-26 | P-11 | 2013-03-04 発行。本文は有償（電子書籍）。無償の抜粋は第3部のみ | [第3部](https://www.ipa.go.jp/publish/qv6pgp000000107j-att/000062659.pdf) 4.3・4.4 のプロセス区分。V字モデルの指定までは確認していない。 |
| SRC-METI-AI | 参考資料 | 関連節本文 | 2026-12-26 | P-07 | 第1.2版（2026-03-31） | 公平性に関する人間の判断の介在、ガバナンスの継続的な監視・評価。P-07 の採否は導入先が判断。 |
| SRC-AIST-GENAI | 参考資料 | 関連節本文 | 2026-12-26 | P-07 | 第1版（2025-05-26）IPRI-TR-2025-01 / CPSEC-TR-2025001 | [第1版本文](https://www.digiarc.aist.go.jp/publication/aiqm/GenAIQuality-requirements-rev1.0.0.0019.pdf) の実行監視、A1.2.2。出力の不確実性と人の監視。 |
| SRC-QA4AI | 参考資料 | 関連節本文 | 2026-12-26 | P-07 | 2025.04版（2025-04-10） | [2025.04版 PDF](https://raw.githubusercontent.com/qa4ai/Guidelines/refs/heads/main/QA4AI.Guidelines.202504.pdf) の PDF 19・26 ページで運用時の変化、37・127 でデータ品質、314～315 で生成結果の不確実性を確認。 |
| SRC-ISO29119 | 関連規格 | 公式概要 | 2026-12-26 | P-16 | 29119-1 は Edition 2（2022-01） | テストの一般概念。独立性を定めた条項は未確認。P-16 の採用経緯は SRC-VMPORTAL、検証例は DS-930。 |
| SRC-WCAG | 直接根拠 | 関連節本文 | 2026-12-26 | P-24 | W3C 勧告（初版 2023-10-05、採用版 2024-12-12） | 5.2.1 の適合レベル A、AA、AAA。採否や水準を決める手順は 0004。 |
| SRC-OWASP-AGENTIC | 直接根拠 | 関連節本文 | 2026-12-26 | P-30, P-31, P-32 | 2026 年版（2025-12-09 公開） | [ASI01](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/) と [ASI03](https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/) は P-32 の最小権限を支持。P-30・31 の承認手順には参考資料として使用。 |
| SRC-OWASP-LLM | 参考資料 | 関連節本文 | 2026-12-26 | P-33 | 2026 年版 | [LLM06:2026](https://genai.owasp.org/llm2026/llm062026-unbounded-consumption/) の消費上限・停止。2025 年版の番号は LLM10。再試行の運用は独自。 |
| SRC-WB | 参考資料 | 書誌・著者解説 | 2026-12-26 | P-18 | 2021-02-09（ISBN 9781250267597） | 出版社の書誌と[著者の PR/FAQ 解説](https://workingbackwards.com/concepts/working-backwards-pr-faq-process/)を確認。書籍本文と UX 評価手順は未確認。 |
| SRC-BASELINE-0006 | 設計判断 | 内部記録 | 2026-12-26 | P-30, P-31 | 0006（2026-12-26） | 指定した 1 名による最新の変更への承認、AI の自己承認禁止。P-31 のタスク選定は本プロジェクトの解釈。 |

## 参照先の変更

AI 事業者ガイドラインは[第 1.1 版本編](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/pdf/20250328_1.pdf)から[第 1.2 版](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/20260331_report.html)へ変更しました。旧登録 URL は 2026-03-12 の改訂説明資料でした。両版で人の判断と継続的評価を照合し、P-07 の方針は維持しました。出典一覧の確認日は従来の状態の記録であり、新版を所有者が確認した日ではありません。

QA4AI の旧配布 URL は照合時に 404 だったため公式トップと版別 PDF を併用します。AIST は発行元と報告番号、WCAG は日付付き勧告、OWASP は版別ページ、書籍は ISBN に対応する出版社のページを採用しました。

## 現行の出典から除外した資料

以下は照合履歴です。いずれも AI が公式概要と書誌のみを確認し、従来の確認状態・確認日を保存しています。現行原則の根拠には使用しません。

| 旧 ID | 名称 | 発行者 | 旧版情報 | URL | 旧確認状態 | 旧確認日 | AI 照合日 | 旧原則と除外理由 |
|---|---|---|---|---|---|---|---|---|
| SRC-ISO29148 | ISO/IEC/IEEE 29148 Systems and software engineering — Life cycle processes — Requirements engineering | ISO/IEC/IEEE | Edition 2（2018-11）。2024 年に見直しで継続。改訂版（DIS）が作成中 | https://www.iso.org/standard/72089.html | 存在確認 | 2026-12-07 | 2026-12-26 | P-02 の具体的な要求記述法は IPA 資料で説明。 |
| SRC-ISO15288 | ISO/IEC/IEEE 15288 Systems and software engineering — System life cycle processes | ISO/IEC/IEEE | Edition 2（2023-05） | https://www.iso.org/standard/81702.html | 存在確認 | 2026-12-07 | 2026-12-26 | P-11・12。特定のライフサイクルモデルを指定していない。 |
| SRC-ISO25010 | ISO/IEC 25010 Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model | ISO/IEC | Edition 2（2023-11） | https://www.iso.org/standard/78176.html | 存在確認 | 2026-12-07 | 2026-12-26 | P-23 は 0004 の任意採用方針のみを根拠とする。 |
| SRC-ISO9241-11 | ISO 9241-11 Ergonomics of human-system interaction — Part 11: Usability: Definitions and concepts | ISO | Edition 2（2018-03）。2023 年に見直しで継続 | https://www.iso.org/standard/63500.html | 存在確認 | 2026-12-07 | 2026-12-26 | P-18。使用性の概念から人と AI の分担までは導けない。 |
| SRC-ISO9241-210 | ISO 9241-210 Ergonomics of human-system interaction — Part 210: Human-centred design for interactive systems | ISO | Edition 2（2019-07）。2025 年に見直しで継続 | https://www.iso.org/standard/77520.html | 存在確認 | 2026-12-07 | 2026-12-26 | P-18。人間中心設計の概要のみで評価手順の条項は未確認。 |
