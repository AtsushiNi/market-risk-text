# ネッティング章：一次資料の一覧

調査日：2026-12-10

**確認の水準**
- 「実在」：検索結果で、URL・発行元・日付まで確認した。本文はまだ通読していない
- 「入手」：無料で読めるか。会員限定・有料なら明記する
- 「答える問い」：この資料から引き出せると見込む「なぜ」。本文を読んで確かめるまでは仮説として扱う

---

## A. 法的な基盤（なぜネッティングが成り立つのか）

| # | 資料 | 実在 | 入手 | 答える問い（仮説） |
|---|---|---|---|---|
| A1 | 金融機関等が行う特定金融取引の一括清算に関する法律（平成10年法律第108号）[法務省・日本法令外国語訳DB](https://www.japaneselawtranslation.go.jp/ja/laws/view/3633) | ✓ | 無料 | 日本では、なぜ倒産手続の中でも一括清算が有効になるのか。対象となる「特定金融取引」と「金融機関等」の範囲はどこまでか。どのサイトの版が最新かは、e-Gov法令検索で照合する必要がある |
| A2 | 日本銀行金融研究所 DP 2013-J-13「デリバティブ取引等の一括清算ネッティングを巡る最近の議論」（山本慶子、2013年）[一覧](https://www.boj.or.jp/research/imes/dps/dps13.htm) | ✓ | 無料 | 一括清算法の法的な論点（双方未履行双務契約、倒産解除条項）。金融危機後に米国で何が問題になったか |
| A3 | UNIDROIT Principles on the Operation of Close-out Netting Provisions（2013年、注釈つき）[PDF](https://www.unidroit.org/wp-content/uploads/2021/06/netting-English.pdf) | ✓ | 無料 | 各国の立法者向けの指針。ネッティングが法的に有効であるために何が必要で、それはなぜか。国による違いがなぜ問題になるか |
| A4 | ISDA Research Notes No.1 2010「The Importance of Close-Out Netting」[PDF](https://www.isda.org/a/USiDE/netting-isdaresearchnotes-1-2010.pdf) | ✓ | 無料 | 業界団体の立場から見た、ネッティングによるエクスポージャ削減効果の規模。ISDAは利害関係者なので、主張には偏りがありうる点に注意 |
| A5 | ISDA「Status of Netting Legislation」[ページ](https://www.isda.org/2020/07/03/status-of-netting-legislation/) | ✓ | 無料 | ネッティング法制がない国・検討中の国はどこか。ページが古く、ISDA自身も網羅的ではないと明記している |
| A6 | ISDAのnetting opinion（国ごとの法律意見書） | ✓（存在のみ） | **会員限定** | 公開資料の限界その1。銀行がネッティングを法的に有効と判断する、実際の根拠資料にはアクセスできない |
| A7 | ISDA Master Agreement（2002年版）の本文、CSA | 未確認 | 有料の可能性が高い | 公開資料の限界その2。契約の条文（期限前終了、Section 6など）は二次資料経由でしか確認できない可能性がある |

## B. 規制（なぜこの計算方法なのか）

| # | 資料 | 実在 | 入手 | 答える問い（仮説） |
|---|---|---|---|---|
| B1 | Basel Framework CRE52（SA-CCR）[BIS](https://www.bis.org/committees/bcbs/basel-framework/standard/cre/52/inforce/2019-12-15/published/2020-06-05) | ✓ | 無料 | ネッティングセットの定義と、法的有効性の要件。再構築コスト（RC）とPFEの分解。担保ありのネッティングセットのEADに上限があるのはなぜか。取引5,000件超ならMPOR（担保差し入れが止まってから決済までのリスク期間）の下限が20営業日になるのはなぜか |
| B2 | Basel Framework CRE51（CCRの概要）。2025年10月に技術的改正が公表され、2028年11月1日に適用される [BIS d600](https://www.bis.org/bcbs/publ/d600.htm) | ✓ | 無料 | **規制が時点によって変わる実例。** 保証やクレジット・デリバティブによるヘッジを、ネッティングセットの中の現金担保とみなすという改正。どの時点の条文で書くかを決める必要がある |
| B3 | BCBS 279「The standardised approach for measuring CCR exposures」（2014年3月、4月改訂）[PDF](https://www.bis.org/publ/bcbs279.pdf) | ✓ | 無料 | SA-CCRは、旧方式（CEM・SM）の何が問題で置き換えられたのか |
| B4 | BCBS Working Paper 26「Foundations of the SA-CCR」（2014年8月、2017年訂正版）[PDF](https://www.bis.org/publ/bcbs_wp26.pdf) | ✓ | 無料 | **設計理由の宝庫。** 係数やネッティングの扱いが、どのようなモデル上の仮定から導かれたか。ただし委員会の公式見解ではなく、著者個人の見解 |
| B5 | BCBS 25（1996年4月）：多者間ネッティングに関する合意の解釈 [PDF](https://www.bis.org/publ/bcbs25.pdf) | ✓ | 無料 | **歴史。** 1994年7月に二者間ネッティングが規制上認められた。1995年の改正で将来分（add-on）の式が `Anet = 0.4·Agross + 0.6·NGR·Agross` になった。**なぜネッティングの効果を将来分には6割しか認めなかったのか** |
| B6 | SA-CCRの市中協議文書（BCBS 254と推定） | 未確認 | — | 最終版との違いと、そこから分かる業界の反発の中身。番号は検索では確認できなかった |
| B7 | 金融庁：SA-CCRを導入した告示改正と、パブリックコメント回答（2017年12月の案、2018年3月の回答）[回答PDF](https://www.fsa.go.jp/news/30/ginkou/20180323/kaitou.pdf) | ✓（SA-CCRの論点を含むかは本文で要確認） | 無料 | 日本での導入時期、旧方式（CEM）との選択制、業界が何を質問し、金融庁がどう答えたか |
| B8 | レバレッジ比率の枠組み（LEV30）[BIS](https://www.bis.org/committees/bcbs/basel-framework/standard/lev/30/inforce/2019-12-15/published/2019-12-15) | ✓ | 無料 | 同じネッティングでも、自己資本比率とレバレッジ比率で扱いが違うのはなぜか（現金の変動証拠金でNGRを下げられない、など） |

## C. 実務・リスク管理（規制の外で何が起きるか）

| # | 資料 | 実在 | 入手 | 答える問い（仮説） |
|---|---|---|---|---|
| C1 | BCBS「Guidelines for counterparty credit risk management」（2024年12月の最終版）[d588](https://www.bis.org/bcbs/publ/d588.htm) | ✓ | 無料 | 与信枠の設定、PFEの計測、相手方の審査（デューデリジェンス）について、監督当局は何を求めているか。**与信枠の章に直結する、数少ない公的資料** |
| C2 | Credit Suisse特別委員会によるArchegos報告書（Paul Weiss、2021年7月）[SEC提出版](https://sec.gov/Archives/edgar/data/1159510/000137036821000064/a210729-ex992.htm) | ✓ | 無料 | ネッティングや担保の契約があっても損失が出たのはなぜか。担保額を取引開始時に固定する方式（静的マージン）、PE限度の超過が放置されたこと、超過を上に報告する仕組みの失敗。**ある銀行の内部の与信枠運用が、公開文書で詳しく分かる貴重な例** |
| C3 | PRAによるCredit Suisseへの最終処分通知 [PDF](https://www.bankofengland.co.uk/-/media/boe/files/prudential-regulation/regulatory-action/final-notice-from-pra-to-credit-suisse.pdf) | ✓ | 無料 | 監督当局はC2の失敗のどこを問題にしたか |
| C4 | ISDA 2015 Universal Resolution Stay Protocol と、FSBの声明 [ISDA](https://www.isda.org/protocol/isda-2015-universal-resolution-stay-protocol/) / [FSB](https://fsb.org/2015/11/fsb-welcomes-extension-of-industry-initiative-to-promote-orderly-cross-border-resolution-of-g-sibs) | ✓ | 無料 | **ネッティングと破綻処理の衝突。** 一括清算の権利を一時的に止める（ステイ）のはなぜか。大手銀行の破綻処理のときに、契約で止める必要があったのはなぜか |

## D. 実際の数値（開示資料）

| # | 資料 | 実在 | 入手 | 答える問い（仮説） |
|---|---|---|---|---|
| D1 | 三菱UFJ銀行 Pillar 3開示（OV1：リスク・アセットの概要）2025年12月末 [PDF](https://www.mufg.jp/dam/ir/report/basel3/2026-3q/pdf/bk2512_10_ja.pdf) | ✓ | 無料 | CCRのリスク・アセットの規模と、そのうちSA-CCRを使っている部分。連結で約2.4兆円（検索結果に表示された値で、未照合） |
| D2 | 同じ開示のCCR1（RC・PFE・EADの内訳）、CCR5（担保の内訳） | 未取得 | 無料のはず | ネッティングや担保の効果を実数値で示せるか。章の数値例を実データに結びつける |

---

## 公開資料の限界（現時点で分かったこと）

1. **法的有効性の実際の判断材料**（ISDAのnetting opinion）は会員限定。本で書けるのは「銀行は法律意見書に頼っている」という仕組みまでで、意見書の中身は書けない。
2. **契約の条文**（ISDA Master Agreement）は有料の可能性が高い。条文の引用は、公開されている解説や判例の中で引用された部分に限られるかもしれない。
3. **与信枠の内部運用**は、C1（監督当局の期待水準）とC2（失敗事例の詳細）で、外側からかなり描ける見込み。一般的な実務として断定せず、「この事例ではこうだった」と書く。

## 章の「なぜ」を引き出せそうな論点（問い集の種）

正式な問い集は、執筆に関わらない別のセッションで作る。ここでは論点の候補を挙げるだけにする。

- 1995年の式で、ネッティング効果を将来分（PFE）には6割しか認めなかったのはなぜか（B5、B4）
- 担保ありのネッティングセットのEADに、担保なしの場合のEADを上限としてかぶせるのはなぜか（B1）
- 取引件数が多いネッティングセットほど、MPORの下限を長くするのはなぜか（B1）
- 同じネッティングでも、自己資本比率とレバレッジ比率で効き方が違うのはなぜか（B8）
- 一括清算が法律で守られていても、破綻処理の場面ではそれを止める仕組みがあるのはなぜか（C4、A2）
- ネッティングや担保の契約があっても、Archegosで損失が出たのはなぜか（C2）
- 保証によるヘッジを「ネッティングセット内の現金担保」とみなす2028年改正は、何の不整合を直すためか（B2）

## 次にやること

ユーザーの関心は論点2・4・5（2026-12-10）。その確認結果は notes/reading-01.md にある。

- [x] B4（WP26）を通読した。FSB Key Attributes 2014と日銀DP 2013-J-13は、該当部分を読んだ
- [x] LEV30の現行版を原文で照合した（2026-12-10）
- [x] CRE52の現行版（2023年版）で、EAD上限とMPORの条文を照合した
- [x] 預金保険法137条の3の条文を確認した（e-Gov API）
- [ ] B5・C2の本文を読む（優先度は下げた）
- [ ] D2（CCR1・CCR5）を取得する
- [ ] B6（SA-CCR市中協議文書）の番号と所在を確認する
- [ ] 一括清算法の現行の条文をe-Govで照合する
- [ ] 別のセッションで、問い集（15〜20問）を作る
