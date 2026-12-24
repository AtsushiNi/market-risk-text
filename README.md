# 銀行のデリバティブと市場リスク

市場リスクを扱うシステムの開発者に向けた本を、AI エージェントの分担で1章ずつ書いています。もう一つのねらいは、専門家の良書に匹敵する本を AI で繰り返し作れる工程を確立することです。

**読む：https://atsushini.github.io/market-risk-text/**

## 書き終えた章

| 章 | ページ | 原稿 |
|---|---|---|
| ① 銀行がデリバティブを扱う理由 | [読む](https://atsushini.github.io/market-risk-text/chapters/01/page.html) | [chapter.md](chapters/01/chapter.md) |
| ② 商品と契約、取引の一生 | [読む](https://atsushini.github.io/market-risk-text/chapters/02/page.html) | [chapter.md](chapters/02/chapter.md) |
| ③ 金利カーブと割引 | [読む](https://atsushini.github.io/market-risk-text/chapters/03/page.html) | [chapter.md](chapters/03/chapter.md) |
| ④ オプションとボラティリティ | [読む](https://atsushini.github.io/market-risk-text/chapters/04/page.html) | [chapter.md](chapters/04/chapter.md) |
| ⑤ 感応度、ヘッジ、損益の説明 | [読む](https://atsushini.github.io/market-risk-text/chapters/05/page.html) | [chapter.md](chapters/05/chapter.md) |
| ⑥ VaR と ES | [読む](https://atsushini.github.io/market-risk-text/chapters/06/page.html) | [chapter.md](chapters/06/chapter.md) |
| ⑦ 検証、ストレステスト、限度 | [読む](https://atsushini.github.io/market-risk-text/chapters/07/page.html) | [chapter.md](chapters/07/chapter.md) |
| ⑧ 市場リスクの資本 | [読む](https://atsushini.github.io/market-risk-text/chapters/08/page.html) | [chapter.md](chapters/08/chapter.md) |
| ⑨ バンキング勘定：金利リスクとヘッジ会計 | [読む](https://atsushini.github.io/market-risk-text/chapters/09/page.html) | [chapter.md](chapters/09/chapter.md) |
| ⑩ エクスポージャ、ネッティング、担保 | [読む](https://atsushini.github.io/market-risk-text/chapters/10/page.html) | [chapter.md](chapters/10/chapter.md) |
| ⑪ 中央清算と証拠金 | [読む](https://atsushini.github.io/market-risk-text/chapters/11/page.html) | [chapter.md](chapters/11/chapter.md) |
| ⑫ CVA と xVA | [読む](https://atsushini.github.io/market-risk-text/chapters/12/page.html) | [chapter.md](chapters/12/chapter.md) |
| ⑬ 資本と与信枠 | [読む](https://atsushini.github.io/market-risk-text/chapters/13/page.html) | [chapter.md](chapters/13/chapter.md) |
| ⑭ 内部管理と規制の数字はなぜ違うか、データの集約と報告 | [読む](https://atsushini.github.io/market-risk-text/chapters/14/page.html) | [chapter.md](chapters/14/chapter.md) |

⑤「感応度、ヘッジ、損益の説明」は準備中です。原稿を GitHub の画面で開いても読めますが、図と用語の枠は出ません。読むならページのほうです。

## 目標

読み終えたら、次の3つができることを目指します。

1. リスク部門の要件を読み、必要な計算とデータの理由を説明し、抜けや矛盾を質問できる。
2. 時価、リスク量、資本の数字がなぜ動いたかを説明できる。
3. 専門書や規制の原文を、自力で読み進められる。

計算エンジンを自力で実装できることまでは求めません。

## 全体の構成（5部14章、章の名前は仮）

| 部 | 問い | 章 |
|---|---|---|
| 1 | 何を取引しているのか | ① 銀行がデリバティブを扱う理由　② 商品と契約、取引の一生 |
| 2 | いくらの価値か | ③ 金利カーブと割引　④ オプションとボラティリティ　⑤ 感応度、ヘッジ、損益の説明 |
| 3 | 相場が動いたら | ⑥ VaR と ES　⑦ 検証、ストレステスト、限度　⑧ 市場リスクの資本　⑨ バンキング勘定：金利リスクとヘッジ会計 |
| 4 | 相手が倒れたら | ⑩ エクスポージャ、ネッティング、担保　⑪ 中央清算と証拠金　⑫ CVA と xVA　⑬ 資本と与信枠 |
| 5 | 全体はどうつながるか | ⑭ 内部管理と規制の数字はなぜ違うか、データの集約と報告 |

全章で同じ5つの取引（T1〜T5）を使い、章が進むごとに、同じ取引を別の角度から見ます。

## 1章の作り方

役割を分けたエージェントが、次の順で進めます。詳しくは [docs/method/process.md](docs/method/process.md) にあります。

1. 準備：節の構成と数値例を決め、公開されている資料を集める
2. 調査：言うことを主張ごとに書き出し、資料のページを根拠として付ける
3. 数値例：Python のスクリプトで計算する。本文の数字はすべてスクリプトの出力から取る
4. 執筆
5. 検証：別のモデルが、本文を資料の原文と突き合わせる
6. 読みやすさ：点検役がつまずく所を挙げ、書き直し役が直す
7. 図
8. 忠実度：書き直しで意味が変わっていないかを確かめる
9. ページを作る（[tools/build_page.py](tools/build_page.py)）

## フォルダ

- `chapters/NN/`：章ごとのフォルダ。原稿（chapter.md）、読むページ（page.html）、主張の一覧（claims.md）、資料の一覧（SOURCES.md）、資料のテキスト（sources/）、計算（examples.py と出力）、検証の記録
- `docs/`：本の構成（book-structure.md）、決めたこと（decisions.md）、作り方（method/）、引き継ぎメモ（HANDOFF.md）
- `tools/`：読むページを作る道具
- `pilot/`：作り方を試した見本の章。役目を終えたので、直していません

## 注意

- 取引の条件、市場の値、ボラティリティなどの数値は、説明のための仮想の値です。実在の市場や銀行の値ではありません。
- 内容は学習用です。誤りが残っている可能性があります。実務の判断には、規制や契約の原文を確かめてください。
- `sources/` のテキストは、各章の SOURCES.md に載せた URL の公開資料から抜き出したものです。権利は元の著作者と発行者にあります。
