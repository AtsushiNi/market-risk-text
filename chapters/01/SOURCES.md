# ①の資料一覧

取得日：2026-12-14。執筆と検証で使うのは、この一覧の資料だけ。途中で Web から足さない。
`sources/` のテキストは原本から機械的に抜き出したもの。ページは `===== page N =====` の N（PDF のページ）で示す。原本は `sources/raw/`（Git には入れない）。

## この章の規制の時点
- ボルカー・ルール：2026-12-01 時点の米国連邦規則（eCFR）
- バーゼル：Basel Framework の 2023-01-01 適用版（2026-12-14 に取得）
- 日本の法令：e-Gov の 2026-12-14 時点の現行版。監督指針は 2026-12-14 に金融庁のサイトにあった PDF

## 一覧

| ID | 資料 | ファイル | 主に使うところ | 注意 |
|---|---|---|---|---|
| V1 | 米国 12 CFR Part 248（連邦準備制度の Regulation VV、ボルカー・ルール）[eCFR](https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-248) | volcker_ecfr.txt | §248.2 定義、§248.3 禁止と「デスク」などの定義、§248.4(b)(c) マーケットメイクと限度枠、§248.5 ヘッジ、§248.6(b) 外国国債、§248.6(e) 米国外の取引、Appendix A デスクごとの計測 | ファンド関係（§248.10〜16）は省いた。同じ内容の規則を5つの当局が出しているが、確認したのは FRB の版だけ |
| V2 | 金融庁・日本銀行の連名レター（2011-12-28）[PDF](https://www.fsa.go.jp/inter/etc/20120112-1/01.pdf) | fsa_letter_2011.txt | 日本国債の取引、為替スワップによるドル調達、域外適用への懸念 | **案の段階**への意見。最終規則の説明には使わない |
| V3 | 金融庁・日本銀行の連名レター（2018-10-12）[PDF](https://www.fsa.go.jp/inter/etc/20181012/JFSA-BOJjointletterregardingtheVolckerrule.pdf) | fsa_letter_2018.txt | 米国に支店があるだけで、米国外の IT 子会社にまで規則と体制整備の義務が及ぶという指摘 | OCR。2019年の改正前の意見。改正後に解消したかは、この資料からは分からない |
| M1 | BIS グローバル金融システム委員会 CGFS Papers No 52（2014-11）[BIS](https://www.bis.org/publ/cgfs52.htm) | cgfs52.txt | p.8〜14。マーケットメイクの役割、損益の分解（仲介の収益と在庫の損益）、自己勘定取引との違い | 対象は**債券**市場。デリバティブに広げるときは解釈と明記する。2014年の調査 |
| M2 | JPMorgan Chase 2025年 Form 10-K（経営者の分析、財務諸表注記）[MD&A](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/managements-discussion-analysis-2025.pdf) / [注記](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/audited-financial-statements-2025.pdf) | jpm_mda_2025.txt、jpm_fs_2025.txt | 注記 p.42：デリバティブの目的（大半はマーケットメイク）、顧客取引のリスクを別の取引で打ち消すこと。MD&A p.30、注記 p.58〜59：自己勘定収益の中身 | 1社の例。収益の表は「個々の事業の総収益を表さない」と注記がある |
| S1 | BIS 3年ごとの中央銀行サーベイ 2025年4月：金利デリバティブ [PDF](https://www.bis.org/statistics/rpfx25_ir.pdf) | bis_rpfx25_ir.txt | p.10。非金融の顧客との取引は2.3%。バック・トゥ・バック取引と圧縮取引 | 2025-09 公表の速報。取引高（1日平均）で、残高ではない |
| S2 | 同：外国為替 [PDF](https://www.bis.org/statistics/rpfx25_fx.pdf) | bis_rpfx25_fx.txt | 非金融の顧客との取引は5%。企業の金融子会社を通す取引は「その他金融機関」に入りうる | 同上。スポットも含む |
| S3 | 日本銀行 同サーベイの日本分 [概要](https://www.boj.or.jp/statistics/bis/deri/deri2504.htm) | boj_deri2504.txt、boj_deri2504_tableB.txt、boj_exderi.txt（用語） | 金利デリバティブの取引相手の内訳 | 表Bの「うち」の行は、列の並びの都合で商品とずれて見えることがある。**使ってよいのは、各商品の取引相手別の行と「金利関連取引合計」だけ** |
| S4 | BIS 店頭デリバティブ統計 2025年6月末 [BIS](https://www.bis.org/publ/otc_hy2512.htm) | bis_otc_hy2512.txt | 想定元本846兆ドルと時価21.8兆ドルの違い | 3年に1度の広い調査の値を含む |
| S5 | 米国 OCC 四半期報告 2026年第2四半期 [PDF](https://www.occ.gov/publications-and-resources/publications/quarterly-report-on-bank-trading-and-derivatives-activities/files/pub-derivatives-quarterly-qtr2-2026.pdf) | occ_2026q2.txt | 上位4行への集中、トレーディング収益 | 米国の銀行だけ |
| D1 | Basel Framework MAR12（デスクの定義）[BIS](https://www.bis.org/committees/bcbs/basel-framework/81319/chapter.pdf) | mar12.txt | 12.1〜12.4 | 市場リスクの資本計算のための定義。詳しくは⑧ |
| D2 | Basel Framework MAR10（用語）[BIS](https://www.bis.org/committees/bcbs/basel-framework/81318/chapter.pdf) | mar10.txt | 用語の確認 | |
| O1 | バーゼル銀行監督委員会「デリバティブのリスク管理指針」（1994-07）[BIS](https://www.bis.org/publ/bcbsc211.htm) | bcbsc211.txt | 独立したリスク管理、事務の分離、フロントとバックの突き合わせ | 1994年の指針。考え方の出発点として使う |
| O2 | 英国 銀行監督理事会「ベアリングス破綻の調査報告書」（1995-07、HC 673）[GOV.UK](https://www.gov.uk/government/publications/report-into-the-collapse-of-barings-bank) | barings_0673.txt | p.244〜245（分離の欠如）、p.260〜264（教訓）、p.64〜65（88888口座と損失の推移） | OCR なので誤字がある。調査団はシンガポールの資料の多くを見られていない（p.24〜27） |
| O3 | 金融庁「主要行等向けの総合的な監督指針」[PDF](https://www.fsa.go.jp/common/law/guide/city.pdf) | fsa_city.txt | p.139〜142 市場リスク管理（Ⅲ-2-3-3）、p.233〜236 デリバティブの顧客への説明 | 「着眼点」であって、法律の義務そのものではない |
| O4 | 三菱UFJフィナンシャル・グループ 有価証券報告書 2026年3月期 [IR](https://www.mufg.jp/ir/report/security_report/2026/index.html) | mufg_yuho_2026.txt | p.245 フロント・バック・ミドルの体制、p.246 トレーディング業務とバンキング業務のリスク量、p.221 特定取引勘定、p.102・112 特定取引収益 | 1社の例。二つの業務のリスク量は保有期間と信頼水準が違うので、**そのまま大小を比べてはいけない** |
| L1 | 銀行法 10条〜12条ほか（e-Gov、2026-08-12 施行分）| banking_law_excerpt.txt | 10条2項12号・14号など：デリバティブは付随業務 | |
| L2 | 銀行法施行規則（e-Gov、2026-12-11 施行分） | banking_reg_excerpt.txt | 13条の6の3：特定取引勘定。設置の義務は、商品有価証券勘定と売付商品債券勘定の合計が1,000億円以上かつ総資産の10%以上の場合 | |
| L3 | 金融商品取引法 33条（e-Gov、2026-11-30 施行分） | fiea_art33.txt | 銀行は有価証券関連業を原則として行えない | 例外が多い。国債などは例外に入る（33条2項1号が引く2条1項1号が国債証券。ファイルの末尾に抜粋） |

## 日本と国際基準の違いについて分かったこと
- **自己勘定取引の禁止は米国の規則**で、バーゼルの国際基準でも日本の法律でもない。日本にはっきり対応する規則があるかは、集めた資料だけでは「ない」と断定できない。本文では「この章の資料の範囲では見当たらない」とする。
- 日本で近い働きをするのは、別の考え方の仕組み。銀行は有価証券関連業を原則として行えない（L3）。短期の値動きで利益を得る目的の取引（その損失を減らす目的の取引を含む）は、一定の条件に当たる銀行なら別の勘定に分ける（L2）。目的は禁止ではなく区分にある。
- フロント・ミドル・バックの分離は、国際的な指針（O1）と日本の監督指針（O3）で考え方がそろっている。

## 公開資料では分からないこと（本文でも「分からない」と書く）
- 個々の銀行が、顧客に示す価格にいくら上乗せしているか
- デスクごとの実際の限度枠の大きさと、その決め方
- 顧客取引から生まれたリスクを、個々の銀行がどこまで打ち消し、どこまで持ち続けているか
- 邦銀がボルカー・ルールのために実際にどのような社内体制を作ったか
