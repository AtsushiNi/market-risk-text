# ③の資料一覧

取得日：2026-12-20（②から写したものは 2026-12-16）。執筆と検証で使うのは、この一覧の資料だけ。途中で Web から足さない。
`sources/` のテキストは原本から機械的に抜き出したもの。PDF のページは `===== page N =====` の N で示す。HTML の資料はページがないので、見出しで示す。原本は `sources/raw/`（Git には入れない）。

## この章の資料の時点
- 金利の指標の定義：2026-12-20 に日本銀行、ニューヨーク連銀のサイトにあった版
- LIBOR の公表停止：2021-03-05 の英国 FCA の発表と、同日の ISDA の声明。金融庁の LIBOR のページは 2026-12-20 に取得（パネルの LIBOR は 2023年6月末ですべて公表を停止した、と書かれている）
- ユーロ円 TIBOR の公表停止：2024-03-06 の金融庁の公表
- 規制（バーゼル）は、この章では使わない

## 一覧

| ID | 資料 | ファイル | 主に使うところ | 注意 |
|---|---|---|---|---|
| R1 | 日本銀行「『コール市場関連統計』の解説」[PDF](https://www.boj.or.jp/statistics/outline/exp/exmenu_m.pdf) | boj_excall.txt | 無担保コール O/N 物の定義（当日約定、当日受渡し、翌営業日が期日）、加重平均の計算（レートごとの出来高で加重） | TONA という呼び名は、この資料には出てこない。R2、J1 で確かめる |
| R2 | 日本銀行「教えて！にちぎん：無担保コールレート（オーバーナイト物）とは何ですか？」[HTML](https://www.boj.or.jp/about/education/oshiete/seisaku/b32.htm) | boj_b32.txt | 無担保コール O/N 物の定義、金融市場調節の操作目標だったこと | 一般向けの解説 |
| R3 | ニューヨーク連銀「Additional Information about Reference Rates」[HTML](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates) | nyfed_refrates.txt | SOFR の定義（国債を担保にした翌日物の資金の借入の費用）、もとにする取引（三者間レポなど）、計算方法 | 2026-04-06 更新の版 |
| L1 | 英国 FCA「Announcements on the end of LIBOR」（2021-03-05）[PDF](https://www.fca.org.uk/publication/documents/future-cessation-loss-representativeness-libor-benchmarks.pdf) | fca_libor_20210305.txt | 通貨と期間ごとの、公表停止または代表性を失う日。円は2021年末、ドルの主な期間は2023年6月末 | |
| L2 | ISDA「Statement on UK FCA LIBOR Announcement」（2021-03-05）[PDF](https://www.isda.org/a/PPZTE/ISDA-Statement-on-UK-FCA-LIBOR-Announcement.pdf) | isda_statement_fca.txt | FCA の発表が契約上の停止の事由に当たり、後継金利に足す調整幅（スプレッド調整）がこの日に固まったこと | |
| L3 | ISDA「Understanding IBOR Benchmarks」ファクトシート [PDF](https://www.isda.org/a/YZQTE/Understanding-Benchmarks-Factsheet.pdf) | isda_benchmarks_factsheet.txt | LIBOR の仕組み（パネル行の呈示）、なぜ改革が要ったか、後継の翌日物金利（RFR）を期間で複利にして調整幅を足すこと | 業界団体の一般向けの解説 |
| L4 | 日本証券クリアリング機構「Conversion of JPY LIBOR IRS」（2021-10-08、英語）[PDF](https://www.jpx.co.jp/jscc/en/information/news/i1h00a000000bdgr-att/conversion_of_libor_irs_20211008_en.pdf) | jscc_libor_conv_en.txt | 清算している円 LIBOR のスワップを TONA の取引に一括で切り替える方法。円 LIBOR のスプレッド調整の値（6か月 0.05809%、3か月 0.00835%、1か月 −0.02923%） | 清算機関の切り替えの方法で、相対の取引の切り替えを定めたものではない |
| L5 | 金融庁「LIBOR の恒久的な公表停止に備えた対応について」[HTML](https://www.fsa.go.jp/policy/libor/libor.html) | fsa_libor.txt | 公表停止までの経緯の一覧 | |
| L6 | 金融庁「日本貿易会 説明資料」（2020-12-22）[PDF](https://www.fsa.go.jp/policy/libor/nihonbouekikai20201222.pdf) | fsa_boekikai20201222.txt | LIBOR、TIBOR、TONA の違い（運営機関、市場）、移行とフォールバック、後継金利の候補の順位（ターム物 RFR、O/N RFR 複利（後決め）など） | 2020年時点の説明。その後の結果は L1、L5 で補う |
| L7 | 金融庁「ユーロ円 TIBOR の恒久的な公表停止の決定について」（2024-03-06）[HTML](https://www.fsa.go.jp/news/r5/sonota/20240306/20240306.html) | fsa_euroyen_20240306.txt | ユーロ円 TIBOR が2024年12月末で公表を停止すること | 日本円 TIBOR の扱いは、この資料には書かれていない |
| J1 | 日本円金利指標に関する検討委員会「日本円金利指標の適切な選択と利用等に関する市中協議」取りまとめ報告書（2019-11）[PDF](https://www.boj.or.jp/paym/market/jpy_cmte/cmt191129b.pdf) | boj_cmt191129b.txt | 後継金利の5つの選択肢（ターム物 RFR（前決め）、O/N RFR 複利（前決め）、O/N RFR 複利（後決め）、TIBOR など）、前決めと後決めの違い（金利がいつ分かるか、事務の負担）、TIBOR 改革とリスク・フリー・レートの選定（2016年12月に TONA）。注38：日本証券クリアリング機構は、割引の金利と担保の利息（PAI）に TONA を使っている | 2019年時点。その後の移行の結果は、この資料では分からない |
| J2 | 日本証券クリアリング機構「金利スワップ取引清算業務に関する業務方法書の取扱い」（②の X4 から写した） | jscc_irs_toriatsukai.txt | 清算する円のスワップの変動金利の決め方（JPY-TONA-OIS Compound）、日数の数え方、営業日の決め方 | 清算の対象の条件で、清算しない取引の条件を定めたものではない |
| B1 | Borio、McCauley、McGuire、Sushko「Covered interest parity lost: understanding the cross-currency basis」BIS Quarterly Review 2016年9月 [PDF](https://www.bis.org/publications/covered-interest-parity-lost-understanding-cross-currency-basis_1.pdf) | bis_qt1609e.txt | 通貨間のベーシスの定義（ある通貨を為替スワップで借りる金利と、直接借りる金利の差）、2007年以降のドルに対する円のベーシスがマイナスであること、理由（ドルのヘッジの需要、銀行の資産規模の制約）、Box A の式 | 2016年の論文。今の値は分からない。Box A の式は画像だったので、テキストに出ていない部分がある |
| C1 | Hagan、West「Interpolation Methods for Curve Construction」Applied Mathematical Finance 13(2)、2006 [PDF](https://bank.uni-hohenheim.de/uploads/media/Hagan_and_West__2006__-_Interpolation_Methods_for_Curve_Construction.pdf) | haganwest.txt | 割引の係数、ゼロレート、フォワードレートの関係。ブートストラップ（短い期間から順に割引の係数を決める）。補間の方法（ゼロレートの線形、割引の係数の対数の線形など）と、それぞれのフォワードレートの形の問題 | 大学の Web サイトに置かれた写し。2006年の論文で、OIS と LIBOR を分ける前の時代の書き方 |
| P1 | 日本銀行「『FSB レポ統計の日本分集計結果』の解説」[HTML](https://www.boj.or.jp/statistics/outline/exp/exrepo.htm) | boj_exrepo.txt | レポ取引の定義と種類（現金担保付の債券貸借、売り戻し条件付の売買など） | |
| P2 | 日本銀行「本邦レポ市場のトレンドと近年の特徴点」日銀レビュー 2025-J-7（2025-08）[PDF](https://www.boj.or.jp/research/wps_rev/rev_2025/data/rev25j07.pdf) | boj_rev25j07.txt | レポ市場の役割（資金の調達と債券の調達）、GC と SC の区別、取引残高の推移 | |
| G1 | 財務省「10年利付国債（第379回）の入札結果」（2025-09-02）[HTML](https://www.mof.go.jp/jgbs/auction/calendar/nyusatsu/resul20250902.htm) | mof_resul20250902.txt | 表面利率 1.5%、償還 2035-06-20、平均価格 99円05銭、平均利回り 1.612% | 実在の値。利回りの計算の慣行（単利）を確かめる例に使う。慣行そのものは、この資料には書かれていない |

## 取れなかった資料
- Hull、White「LIBOR vs. OIS: The Derivatives Discounting Dilemma」（2013）：著者のサイトのファイルが見つからなかった。
- LCH.Clearnet が2010年に OIS で割り引くよう変えた発表：サイトに届かなかった。
そのため、「2008年の危機の前は LIBOR のカーブで割り引くのが普通で、その後、担保の付いた取引は翌日物の金利（OIS）で割り引くように変わった」という経緯は、この章の資料では確かめられない。本文では K（資料で確認していない）として扱う。日本証券クリアリング機構が TONA で割り引いていることは J1 の注38で確かめられる。

## 日本と国際基準の違いについて分かったこと
- 円の翌日物の金利（TONA）は無担保の取引の金利、ドルの SOFR は国債を担保にした取引（レポ）の金利で、性格が違う（R1、R3）。
- 円は LIBOR の後に、TIBOR（日本円 TIBOR）が残った。ユーロ円 TIBOR は2024年末に停止した（L6、L7）。日本円 TIBOR の今後は、この章の資料では分からない。
- 日本の利付国債の利回りは単利で示す慣行がある、と言われる。この章の資料では、慣行そのものは確かめていない。G1 の数値で、単利の式が合うかを計算で確かめる。

## 公開資料では分からないこと（本文でも「分からない」と書く）
- 個々の銀行が、どの市場の値（どの期間のどの商品の金利）からカーブを作り、どの補間の方法を使っているか
- 担保の契約がない取引（多くの事業会社との取引）を、どの金利で割り引いているか。⑫の FVA の論点にもつながる
- 円の金利スワップのうち、TONA、TIBOR、TORF をもとにするものが、今それぞれどれだけあるか
- 今の円とドルのベーシスの大きさ（B1 は2016年までの値）
