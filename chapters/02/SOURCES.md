# ②の資料一覧

取得日：2026-12-16（①から写したものは 2026-12-14）。執筆と検証で使うのは、この一覧の資料だけ。途中で Web から足さない。
`sources/` のテキストは原本から機械的に抜き出したもの。PDF のページは `===== page N =====` の N で示す。HTML の資料はページがないので、条や項（Section、Paragraph）で示す。原本は `sources/raw/`（Git には入れない）。

## この章の規制と規則の時点
- 日本の法令：金融商品取引法は e-Gov の 2026-11-30 施行分（2026-12-16 に取得）
- 清算機関と取引所の規則：2026-12-16 に JPX のサイトにあった版。国債先物の制度要綱は 2026-04-13 現在、証拠金の概要は 2023-11-06 現在
- 国際的な指針：バーゼル銀行監督委員会の為替決済の指針（2013年）、CPMI-IOSCO の報告データ項目の指針（2018年）。後者には後の改訂版があるが、集めていない。本文では「2018年の指針では」と書く

## 一覧

| ID | 資料 | ファイル | 主に使うところ | 注意 |
|---|---|---|---|---|
| C1 | 2002 ISDA Master Agreement と Schedule（Bank of America と LKQ Corporation、2011年。SEC 提出の Exhibit 10.1）[SEC](https://www.sec.gov/Archives/edgar/data/1065696/000119312511118050/dex101.htm) | isda2002_lkq.txt | 前文（基本契約、Schedule、確認書が1つの契約になる）、Section 2（支払い、同じ日の同じ通貨の支払いの差し引き）、Section 5（債務不履行の事由、終了の事由）、Section 6（期限前の終了と清算）、Schedule の Part 1〜5（当事者ごとの選択） | 1件の実物。Schedule の選択は当事者ごとに違うので、「普通はこう」と一般化しない。ISDA の書式には著作権があるので、本文では短い言い換えにとどめ、長い引用はしない |
| C2 | ISDA Credit Support Annex（1994年 NY 法、双方向の形式）と Paragraph 13（Exelon Generation と Commonwealth Edison、2007年。SEC 提出の Exhibit 99.1 から CSA の部分を切り出した）[SEC](https://www.sec.gov/Archives/edgar/data/0000022606/000095013407015804/c16992exv99w1.htm) | csa_comed2007_csa.txt | Paragraph 3（渡す担保の額の計算）、Paragraph 5（争いの解決）、Paragraph 12（Exposure、Threshold、Minimum Transfer Amount などの定義）、Paragraph 13（当事者ごとの数値） | 電力会社どうしの1件。値は個別の交渉による |
| C3 | CSA の Paragraph 13（Par Pacific Holdings、2025年。SEC 提出）[SEC](https://www.sec.gov/Archives/edgar/data/821483/000143774925030476/ex_865661.htm) | csa_parpacific2025.txt | 片方だけが担保を渡す形（Threshold が一方は無限大、他方はゼロ）、Valuation Agent の計算は中値の見積もりであること | 商品（原油など）の取引に付いた特殊な例。片方向の例として使うだけ |
| C4 | 金利スワップの確認書（Bank of Nova Scotia と Apria Healthcare、2005年。SEC 提出の Exhibit 10.1）[SEC](https://www.sec.gov/Archives/edgar/data/0000882289/000088228905000047/q2q2005exh10-1.htm) | irs_confirm_apria2005.txt | 確認書が基本契約の一部になること、確認書に書く項目（Trade Date、Effective Date、Termination Date、Fixed Rate Payer、Floating Rate Option、Day Count Fraction、Business Day Convention、Calculation Agent） | ドルの LIBOR の時代の例。変動金利の指標は今の円の取引と違う |
| C5 | 同じ Exhibit 99.1 の確認書と 2002 Master Agreement の冒頭 | comed2007_confirm_excerpt.txt | 確認書と基本契約が「1つの契約」になる文言 | C2 と同じ提出書類 |
| C6 | 通貨オプションの確認書のひな形（ISDA の 2005 Barrier Option Supplement の Exhibit I。ニューヨーク連銀の外国為替委員会のサイトに置かれたもの）[PDF](https://www.newyorkfed.org/medialibrary/microsites/fxc/files/2006/fxc050506b.pdf) | nyfed_fxc2006.txt | 通貨オプションの確認書の項目（Buyer、Seller、Put Currency、Call Currency、Strike Price、Expiration Date、Expiration Time、Settlement Date、Premium、Premium Payment Date） | バリア・オプション用のひな形。バリアの項目は使わず、普通のオプションと共通の項目だけを使う |
| L1 | 金融商品取引法 2条20〜23項（e-Gov、2026-11-30 施行分） | fiea_art2.txt | デリバティブ取引の定義：市場デリバティブ取引（取引所）と店頭デリバティブ取引、先渡し・差金決済・オプション・スワップの型 | 法律上の定義。銀行が行う業務の根拠は①の銀行法（①の1.2節） |
| X1 | 大阪取引所「国債証券先物取引制度要綱」（2026-04-13 現在）[PDF](https://www.jpx.co.jp/derivatives/rules/outline/tvdivq0000003mke-att/nlsgeu000000v926.pdf) | jpx_jgbf_youkou.txt | 標準化された条件（取引対象の標準物、限月、取引単位、呼値、最終取引日、受渡し） | |
| X2 | 大阪取引所・日本証券クリアリング機構「先物・オプション取引に係る証拠金及び決済制度の概要」（2023-11-06 現在）[PDF](https://www.jpx.co.jp/jscc/seisan/sakimono/shokokin_seido/cimhll0000000g03-att/cimhll0000001846.pdf) | jscc_margin_gaiyou.txt | 清算機関が相手方になること、毎日の値洗いと差金の受け払い、証拠金 | 概要の資料。細かい計算方法は ⑪ |
| X3 | 日本証券クリアリング機構「金利スワップ取引清算業務に関する業務方法書」[PDF](https://www.jpx.co.jp/jscc/kisoku/cimhll00000001ow-att/01_irsgyoumuhouhousyo.pdf) | jscc_irs_gyoumu.txt | 店頭の金利スワップを清算機関が引き受ける仕組み、用語の定義 | 清算の詳しい仕組みは ⑪。②では「店頭の取引も清算機関を通すことがある」ことにだけ使う |
| X4 | 同「業務方法書の取扱い」[PDF](https://www.jpx.co.jp/jscc/kisoku/cimhll00000001ow-att/02_irsgyoumuhouhoushotoriatukai.pdf) | jscc_irs_toriatsukai.txt | 清算の対象になる円の金利スワップの条件（変動金利の指標 JPY-TONA-OIS Compound など、支払日、営業日の決め方）。LIBOR から TONA への一括の切り替え | 清算の対象の条件で、清算しない取引の条件を定めたものではない |
| T1 | バーゼル銀行監督委員会「外国為替取引の決済に係るリスク管理のための監督上の指針」（2013年2月、BCBS 241）[BIS](https://www.bis.org/publ/bcbs241.htm) | bcbs241.txt | 為替の決済で、片方の通貨を払ったのに相手から受け取れないリスク（元本のリスク）、同時決済（PvP）、決済までの流れ | |
| T2 | CPMI-IOSCO「店頭デリバティブの重要データ項目（UTI と UPI を除く）の調和：技術指針」（2018年4月）[BIS](https://www.bis.org/cpmi/publ/d175.htm) | cpmi_d175.txt | 取引の報告に使う項目（日付、当事者、支払い、時価と担保、価格と数量）。期限前の終了の種類（合意による終了、ノベーション、反対取引、オプションの行使、圧縮など）。前の取引の識別子（Prior UTI） | 国際的な指針で、どの国が何を報告させるかは定めていない |
| T3 | 金融庁「店頭デリバティブ取引等の規制に関する内閣府令等の一部を改正する内閣府令等」の公表（2022-08-05）[FSA](https://www.fsa.go.jp/news/r4/shouken/20220805/20220805.html) | fsa_tr_20220805.txt | 日本の取引情報の報告制度を、国際的な項目（T2 など）に合わせて改めたこと、施行の時期 | 公表のページだけ。内閣府令の本文と報告の様式は集めていない |
| S1 | BIS 3年ごとの中央銀行サーベイ 2025年4月：金利デリバティブ（①から写した） | bis_rpfx25_ir.txt | 商品ごとの取引高、定義 | 取引高（1日平均）で、残高ではない |
| S2 | 同：外国為替（①から写した） | bis_rpfx25_fx.txt | 為替スワップ、通貨スワップ、先渡し（outright forward）の定義と取引高。為替スワップは短い期間が中心 | スポットも含む |
| S3 | 日本銀行 同サーベイの日本分の用語の解説（①から写した） | boj_exderi.txt | 想定元本、商品の区分 | |
| S4 | BIS 店頭デリバティブ統計 2025年6月末（①から写した） | bis_otc_hy2512.txt | 商品ごとの残高、清算機関を相手とする比率 | |
| O1 | バーゼル銀行監督委員会「デリバティブのリスク管理指針」（1994-07、①から写した） | bcbsc211.txt | 店頭の契約は個別の必要に合わせて作る、取引の確認、法務のリスク（契約の文書） | 1994年の指針 |

## 日本と国際基準の違いについて分かったこと
- 契約の書式（ISDA）は国際的な業界団体のもので、日本の銀行も海外との取引で使う。日本の国内の顧客との契約の書式は、この章の資料では確かめていない（「分からないこと」に書く）。
- 取引の報告：日本でも、店頭デリバティブの取引情報の報告制度があり、2022年の改正で国際的な項目（T2）に合わせた（T3）。項目の細かい中身は、日本の様式では確かめていない。
- 清算：円の金利スワップは、日本証券クリアリング機構が清算する仕組みがある（X3、X4）。どの取引に清算を義務づけるかは ⑪ で扱う。

## 公開資料では分からないこと（本文でも「分からない」と書く）
- 日本の銀行が国内の企業と結ぶデリバティブの基本契約の中身（ISDA の書式を使うか、銀行ごとの書式か）
- 個々の銀行が、取引の記録にどの項目を持ち、どのシステムで管理しているか
- 1つの取引が満期までに、平均して何回、記録の変更（条件の変更、一部の解約など）を受けるか
- 個々の銀行と顧客のあいだの CSA の数値（閾値、最低の受け渡し額）。C2、C3 は米国の事業会社どうしなどの個別の例
