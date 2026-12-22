# ④ 主張のメモ（claims.md）

区分：F＝資料にある事実（sources/ の原文で確かめた。根拠に原文の短い引用を添える）／I＝資料からの解釈（どの F から組み立てたかを書く）／K＝資料になく、筆者の知識で書くもの（本文で「資料では確認していない」と書く）。
ページは sources/*.txt の `===== page N =====` の N（PDF のページ）。O1 は HTML なので見出しで示す。W1 は式番号も書く。
計算は examples.py で確かめた。「EX n」は examples_output.txt の `==== n. ... ====` の節（EX 0 は③のカーブの作り直し）。
市場の値（為替、金利、ボラティリティ）はすべて仮想で、実際の市場の値ではない。T5 の条件は②の4.1節。
引用の注意：W1 のテキストは抜き出しで単語の間の空白が落ちている所がある（例："ItisastandardintheFXoptionsmarket…"）。引用は空白を補って書いた。W1 の式の中の累積分布の記号 N は、抜き出しで落ちている（例：式(7) が "f(𝜙d+)" と出る）。式の形は O1・Q1・M1 と照らして N(·) と読んだ。

## 冒頭

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 0-01 | この章は、処理順の地図の「市場の金利や為替のデータを集める → 今の価値（時価）を計算する」のうち、オプションの部分を扱う。②の4節で「価格の計算は④」とした T5 の時価を計算する | ②の4.2節「代金90をいくらにすべきかは、④で計算する」、BRIEF.md | 本の設定 |
| 0-02 | 3つの問い：(1) T5 の時価はいくらで、どの数から計算したか。満期の為替の予想なしに、なぜ値段が決まるか (2) 市場で直接見えないボラティリティはどこから持ってくるか。なぜ行使価格や期間ごとに違うか (3) 同じ時価を後から再現するために、何を記録しなければならないか | BRIEF.md「読者が特に知りたいこと」 | 本の設定 |
| 0-03 | 評価日 2026-12-14、今の為替 156.25円、ドルの金利 3.6%（単利）、円の割引の係数（③の TONA のカーブ）は②③と同じ仮想の値。この章では、ドル円のボラティリティ（期間ごとの ATM：1か月 9.0%、3か月 9.4%、6か月 9.7%、1年 10.0%、2年 10.3%、1年の 25デルタのリスク・リバーサル −1.5%、バタフライ 0.30%）と、円の金利のノーマル・ボラティリティ（キャップレット 0.55%、スワップション 0.60%）を仮想の値として足す。実際の今の市場の値ではない | BRIEF.md「この章で足す仮想の市場」。EX 0 で③のカーブの一致を確かめた | 本の設定 |
| 0-04 | 仮想のボラティリティの水準は、資料の表や図の形を見て、ありそうな大きさにした。参考にした資料は時点が違い（W1 の表1.7〜1.10 は 2005年4月のユーロ／ポンド、W1 の表1.11 は 2003〜2005年のドル円、J1 は 2020年、J2 は 2022〜2023年、R1 の図3 は 2011〜2020年の円のスワップション）、今のドル円の値ではない | W1 p.39 表1.7「EUR/GBP implied volatilities … 1-Apr-05」、p.54 表1.11「USD-JPY for a 6-month time horizon from 6 September 2003 to 24 February 2005」、R1 p.6 図3（横軸 11〜20 年） | F（資料の時点）、本の設定 |
| 0-05 | B社とは円の現金担保の CSA があると仮定し、TONA のカーブで割り引く（③の7.1節と同じ仮定）。実際の契約は分からない | ③の7.1節、BRIEF.md | 仮定 |
| 0-06 | この章の単純化：T5 のボラティリティに使う期間は評価日から満期の日まで（361日 ÷ 365 = 0.989041年）。割引とフォワードは受渡日（ちょうど1年後）で②③の値を使う。期間を分けるのは、為替が動いて損得が変わるのは満期の日までで、受け渡し（お金の動き）は受渡日だから | BRIEF.md「単純化」。W1 p.27「The constant volatility used in the model … corresponds to the time period Th = 0 to Te = T. This is the time interval that is relevant for the exchange rate risk.」、W1 p.29 式(103)（割引は受渡日まで、ボラティリティは満期まで）。EX 3 | F（考え方）、単純化 |

## 1 T5 の値段は何で決まるか

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 1-01 | T5 の満期の損益の表（②の4.2節）：満期の為替 140・145・150円なら銀行の損益は代金を含めて +90、155円で −10、160円で −110、165円で −210。この表は満期の為替ごとの結果で、今の値段は、満期の為替がどう散らばるかを決めないと出ない | ②の4.2節、EX 1（②の表と一致） | 計算＋I |
| 1-02 | 受渡日（2027-12-14）の予約の値段（フォワード）は 156.25 × 0.965251 ÷ 0.991080 = 152.18円（丸める前 152.1778円）。②の1.2節の値と同じ | ②の1.2節、EX 1 | 計算 |
| 1-03 | フォワードは、満期の為替の予想ではなく、今の為替と2つの金利から決まる値。オプションの式では、フォワードが市場の予約の値段と合うように金利を選ぶことが大事で、合わないとコールとプットの関係（3-08）が崩れる | W1 p.7「it is very important to ensure that the interest rates are chosen such that the forward price (9) matches the market, as otherwise the options may not satisfy the put-call parity (41)」。予想でないことは②の1.2節 | F |
| 1-04 | **本質的な価値**：今のフォワードで行使したとして得られる分を今の値に直したもの。T5 では 割引の係数 ×（フォワード − 行使価格）× 2,000万ドル = 0.991080 ×（152.1778 − 150.00）× 20.0 = 43.17（1ドルあたり 2.1584円）。フォワードが行使価格以下なら0 | 定義の言い方は K（「今のフォワードで」とするのは、受け渡しで決済する FX のオプションの本質的な価値が受渡日のフォワードで測られる W1 p.28 式(99)からの読み方）。数値は EX 1 | K（定義）、I、計算 |
| 1-05 | **時間的な価値**：オプションの値段のうち、本質的な価値を超える分。満期までに為替が動けば、行使価格より有利になる可能性があり、損はしない（行使しなければよい）ことの値打ち。T5 では 141.56 − 43.17 = 98.39 で、値段の約 70%（69.5%） | 定義は K。数値は EX 3 | K、計算 |
| 1-06 | 時間的な価値は、ボラティリティ0のときに0になる。T5 をボラティリティ0で計算すると 43.17 で、本質的な価値と同じ | W1 p.37 式(139)（σ = 0 での値は先渡しの値の正の部分）。EX 4 の 0% の行 | F（式）＋計算 |
| 1-07 | オプションの値段を決める数は5つ：今の為替、2つの金利（円とドル）、行使価格、残りの期間、ボラティリティ。J1 は通貨オプションの価格の決定要素を、マクロ経済変数（スポット、国内外金利）、商品特性（満期、行使価格）、将来の不確実性（ボラティリティ）に分けている | J1 p.7 BOX「通貨オプションの価格は、マクロ経済変数（ドル／円スポットレート、国内外金利〔米金利、国内金利〕）、商品特性（満期、権利行使価格）、将来の不確実性（ボラティリティ）によって決定される」 | F |
| 1-08 | 5つのうち、行使価格と満期は契約（確認書）にあり、今の為替と2つの金利は②③で集めた市場の値から決まる。ボラティリティだけは、契約にもカーブにもない | 1-07、②の4.3節（確認書の項目）、③。O1 の 3-12 | I |
| 1-09 | **ボラティリティ**：為替の変化率（対数）のばらつきを標準偏差で測り、年あたりにしたもの | W1 p.33「Volatility is the annualized standard deviation of the log-returns.」 | F |
| 1-10 | **標準偏差**：値が平均からどれだけ散らばるかを表す数。散らばりの2乗の平均（分散）の平方根 | W1 p.34 式(125)(126)（分散と標準偏差の式）。言い換えは K | F（式）、K（言い換え） |
| 1-11 | **正規分布**：平均の近くの値が出やすく、平均から左右対称に散らばる分布。平均から標準偏差1つ分の範囲に約68%が入る。R1 は、IV（ボラティリティ）20bp を、正規分布を想定して「68％のレンジ」で ±20bp 動くと解釈できると書く | R1 p.3「（正規分布を想定し）68％のレンジで評価した場合、10年スワップレートが年率で±20bps変化すると投資家が予測していると解釈できます」。68% の数は K（標準正規分布の性質。EX 10 の最後の行でも使う） | F（R1 の解釈）、K（68%） |
| 1-12 | **対数正規分布**：対数を取ると正規分布になる分布。変化率（対数）が正規分布に従えば、為替そのものは対数正規分布に従い、マイナスにならず、上側に長く伸びる形になる。2倍になる確率と半分になる確率が同じ | W1 p.6「which shows that St is log-normally distributed, more precisely, lnSt is normal」。R2 p.1「先物のリターンが正規分布に従うことを前提としますが、このことは先物価格が対数正規分布に従うことを意味します」、p.2「価格が2倍になる確率と価格が1/2倍になる確率は同じ」 | F |
| 1-13 | ボラティリティが高いほど、オプションの値段は高い。T5 は 6% で 94.93、8% で 118.17、10% で 141.60、12% で 165.12、14% で 188.69（銀行から見た時価は同じ額のマイナス） | W1 p.33「vega is always positive, i.e. the higher the volatility, the higher the price」（行使価格が1つの普通のオプションの場合）。O1「The option value is higher, … the higher the volatility」。数値は EX 4 | F＋計算 |
| 1-14 | ボラティリティを1%上げると、T5 の値段は約 11.7 増える（6〜14% の間で 11.62〜11.78。T5 のボラティリティ 9.997% から +1% で +11.75、−1% で −11.73）。0.01% なら約 0.12。この変化の名前（ベガ）と管理は⑤ | EX 4。W1 p.10 は、システムがベガを「1% absolute change in the volatility」で示すと書く | 計算、F（1% で示す慣行） |
| 1-15 | 値段がボラティリティとともに増えるのは、受け取りが「行使価格を超えた分だけ、下はゼロ」という形だから。為替が大きく動く可能性が増えると、上側の受け取りは増え、下側の損はゼロのまま増えないので、平均が上がる | W1 p.4「The one-to-one correspondence between volatilities and options values rests on the convex payoff function of both call and put options.」。言葉の説明は I | F、I |
| 1-16 | 反例：受け取りの形が凸でないオプション（例：為替が上の水準に触れると消えるコール）は、ボラティリティを上げると値段が下がることがある。T5 は普通のコールなので当てはまらない | W1 p.33〜34 図1.4「The vanilla value is monotone in the volatility, whereas the barrier value is not.」 | F |
| 1-17 | 約定時の代金（1ドル 4.50円、計 90）は、約定の日（2026-06-12）の市場で決まった値で、今の値段（1ドル 7.08円、計 141.56）とは別。差は、約定から今までに為替やボラティリティなどが動いたことによる。約定時の市場の値は②③にないので、差の内訳はこの章では出せない | EX 3。約定時の値がないことは②③ | I |

## 2 予想なしに値段が決まる：複製とリスク中立

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 2-01 | 1期間・2通りの例（仮定）：満期（受渡日と同じ1年後と単純化）の為替が 172円か 140円のどちらかになるとする。フォワード 152.18円はこの間にある。T5 と同じ1ドル分のコールの受け取りは、172円なら 22円、140円なら 0円 | EX 2。1期間の2項の例は説明の道具で、この形のまま書いた資料はない（SOURCES.md「取れなかった資料」）。W1 p.32 の演習に多段の2項の式がある（2-09） | K（説明の道具）＋計算 |
| 2-02 | **複製**：売ったオプションと同じ受け払いを、別の取引（ここではドルの持ち高と円の借り入れ）の組み合わせで作ること。T5 の1ドル分なら、今 0.663610ドルを持ち（ドルの金利で1年後に 0.6875ドル）、95.3915円を借りる（1年後に 96.25円を返す）。172円なら 0.6875 × 172 − 96.25 = 22円、140円なら 0円で、コールの受け取りと同じ | 考え方は O1「options can be created synthetically by trading in the underlying share and a risk-free bond」（Merton 1977 の説明）。通貨に当てはめた形と数値は EX 2 | F（考え方）、I（通貨への当てはめ）、計算 |
| 2-03 | 同じ受け取りになる組み合わせを作る費用（0.663610ドル × 156.25 − 95.3915 = 8.2976円、2,000万ドル分で 165.95）が、オプションの値段になる。値段がそれより高ければ、オプションを売って組み合わせを作れば、どちらになっても損なく得をする（逆も同じ）から | O1「It was thus Merton who devised the important generalization that market equilibrium is not necessary for option valuation; it is sufficient that there are no arbitrage opportunities.」、O1「If it did not, arbitrage trading would begin to eliminate the possibility of making risk-free profits.」。数値は EX 2 | F（裁定がないこと）、I、計算 |
| 2-04 | 上がる確率（実際の予想）を 30%、50%、70% と変えても、作る費用は 8.2976円で変わらない。予想の確率で受け取りの平均を取って割り引くと 6.54円、10.90円、15.26円と変わるが、それは値段ではない。作る費用に、確率が出てこないから | EX 2。考え方は O1「it is not necessary to use any risk premium when valuing an option」 | 計算＋I |
| 2-05 | 1973年より前の考え方は、満期のオプションの値の期待値を求め、割り引くものだった。そのためには割引に使うリスクの上乗せを決める必要があり、投資家のリスクへの態度は観察できないので難しかった。Black、Scholes、Merton は、オプションの値段にリスクの上乗せは要らないと示した | O1「The attempts at valuation before 1973 basically determined the expected value of a stock option at expiration and then discounted its value back」「Such an approach requires taking a stance on which risk premium to use in the discounting.」「recognizing that it is not necessary to use any risk premium」 | F |
| 2-06 | リスクの上乗せが消えたのではなく、すでに原資産の値段（株の場合は株価）に含まれている。通貨の場合は、今の為替と2つの金利（フォワード）に含まれていると読める | O1「This does not mean that the risk premium disappears, but that it is already incorporated in the stock price.」。通貨への読み替えは I | F、I |
| 2-07 | **リスク中立の確率**：値段を計算するために、フォワードが満期の為替の平均になるように決めた確率。2通りの例では q = (152.1778 − 140) ÷ (172 − 140) = 0.3806 で、q で受け取りの平均を取って割り引くと 8.2976円になり、作る費用と同じ。実際に為替が上がる確率（予想）とは別のもの | W1 p.8「the forward price is the expected price of the underlying at time T in a risk-neutral measure」、W1 p.6 式(6)（値段は割り引いた期待値）。数値は EX 2。「予想とは別」は J2 脚注3（2-11） | F（フォワードがリスク中立の平均）、計算、I |
| 2-08 | 売った銀行から見ると、T5 を売り、複製の組み合わせ（ドルを持ち、円を借りる）を持てば、満期の為替がどちらになっても損益は0になる。O1 は株の例で、株を持ち、その2倍のオプションを売ると、小さな値動きではリスクのない組み合わせになると説明する | O1「He can then, in fact, construct a risk-free portfolio by selling (writing) twice as many options as the number of shares he owns.」。T5 での形は EX 2 | F（株の例）、I（T5 への当てはめ）、計算 |
| 2-09 | 2通りを細かくしていく（多段の2項）：ボラティリティ 10% で、段数 1・2・10・100・1,000 の値段は全体で 170.38、137.62、142.73、141.77、141.62。ブラック・ショールズの式の値 141.60 に近づく（差 +28.78、−3.98、+1.13、+0.18、+0.02） | 多段の2項の式（上げ幅 e^{σ√Δt}、下げ幅 e^{−σ√Δt}、確率 (e^{(r−rf)Δt} − d)/(u − d)）は W1 p.32 の演習の式(119)〜(121)。W1 p.33 の演習は段数を変えて収束の様子を調べさせるが、近づくことを本文で述べてはいない。EX 2 はフォワードで木を作る形（K）。近づくことは計算で確かめた | F（式）、K（フォワードの木、近づくことの一般的な説明）、計算 |
| 2-10 | 1段・2段の値は式の値から大きく外れ、段数を増やすと上下しながら近づく。2項は説明と計算の道具で、段数（計算の設定）でも値が変わる | EX 2 の表 | 計算＋I |
| 2-11 | J2 は「オプションの価格は、将来の原資産価格についての市場参加者の予想を映じて決定される」と書くが、同じ資料の脚注3は、オプション価格から取り出す確率分布は「リスク中立確率の分布であり、実確率の分布ではない」と注意する。この章の「予想なしに値段が決まる」と合わせると、オプションの値段に映っているのは、リスクの上乗せを含んだ値段から逆に読んだ確率であって、実際の予想そのものではない、と整理できる | J2 p.2「オプションの価格は、将来の原資産価格についての市場参加者の予想を映じて決定される」、J2 p.7 脚注3「本稿で算出するインプライド確率分布は、リスク中立確率の分布であり、実確率の分布ではない点には留意する必要がある」。整理は 2-06 と合わせた I | F、I |
| 2-12 | J2 は、オプションから取り出した分布は将来の値動きに強い予測力を持つとは限らないと書く。ドル円の25デルタのリスク・リバーサルは将来の為替を予測する力が低い、という論文も引いている | J2 p.6「必ずしも将来の値動きに対して強い予測力を持つものではない」、J2 p.8 脚注10「RR の将来のスポットレートに対する予測力は低い」 | F |
| 2-13 | 複製が成り立つ前提：ドルと円をいつでも、費用なしに、好きな額で売り買いし、借りたり預けたりできること。実際には売り買いの差（スプレッド）や、借りられる額の制限がある | W1 p.6 の仮定「2. Trading is frictionless, no transaction costs. 3. Any position can be taken at any time, short, long, arbitrary fraction, no liquidity constraints.」。O1「Black, Merton and Scholes assumed that such trading can take place continuously without any transaction costs」 | F |
| 2-14 | 予想の扱い：予想が値段に入らないのは、複製（ヘッジ）ができるからで、予想が誰にとっても不要という意味ではない。J1 は、銀行など取引仲介者がマーケットメーカーとして顧客と反対の取引をし、受けた為替リスクを他の仲介者に移していると書く | J1 p.2「顧客等から受け取った為替リスクを他の取引仲介者に移転する等の目的でも、通貨オプションの売り・買いを行っている」。前半は I | F、I |

## 3 ブラック・ショールズの式

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 3-01 | **ブラック・ショールズの式**：為替の変化率（対数）が正規分布に従い、ボラティリティが一定だと仮定して、ヨーロッパ型のオプションの値段を出す式。2節の複製を、時間を細かく分けて続けた極限として出てくる | O1「The condition that the return on a risk-free stock-option portfolio yields the risk-free rate, at each point in time, implies a partial differential equation, the solution of which is the Black-Scholes formula」。W1 p.5〜6 式(1)(2)（幾何ブラウン運動、ln S が正規分布）。「2項の極限」という言い方は K（2-09） | F、K（極限としての説明） |
| 3-02 | 式（フォワードを使った形）：値段 = 割引の係数 ×（フォワード × N(d1) − 行使価格 × N(d2)）、d1 = (ln(フォワード ÷ 行使価格) + σ²T/2) ÷ (σ√T)、d2 = d1 − σ√T。N は標準正規分布の累積分布 | W1 p.7 式(7)(9)(11)（d± = (ln f/K ± σ²τ/2)/(σ√τ)）、Q1 p.4 式(4)（Black (1976) の形 F0 N(d1) − K N(d2)）。EX 3 で計算 | F＋計算 |
| 3-03 | 通貨のオプションでは、2つの金利が入る（Garman–Kohlhagen の式）。今の為替で書くと 値段 = 今の為替 × e^{−ドルの金利×T} × N(d1) − 行使価格 × e^{−円の金利×T} × N(d2)。フォワード = 今の為替 × e^{(円の金利 − ドルの金利)T} を入れると、3-02 と同じ式になる。W1 は、Garman–Kohlhagen のモデルは Black–Scholes に外国の金利を足しただけなので、Black–Scholes と呼ぶと書く | W1 p.6「Model (1) is sometimes referred to as the Garman-Kohlhagen model [54]. However, all that happened there was adding the foreign interest rate rf to the Black-Scholes model」、W1 p.29 式(103)。EX 3 で、2つの形が 7.0780円で一致することを確かめた | F＋計算 |
| 3-04 | T5 の値段：ボラティリティ 9.997%（数値例8の方法 B）、期間 0.989041年、フォワード 152.1778円、割引の係数 0.991080 で、σ√T = 0.099418、d1 = 0.1947、d2 = 0.0953、N(d1) = 0.5772、N(d2) = 0.5380。1ドルあたり 0.991080 ×（152.1778 × 0.5772 − 150.00 × 0.5380）= 7.0780円、全体 141.56 | EX 3 | 計算 |
| 3-05 | 銀行から見た T5 の時価は −141.56（売った側なので値段の分だけマイナス）。内訳は、本質的な価値 43.17 と時間的な価値 98.39 | EX 3、1-04、1-05 | 計算 |
| 3-06 | 割引は③の TONA のカーブの1年の係数 0.991080（B社との円の現金担保の CSA の仮定）。受け取りは受渡日の円なので、受渡日までの円の係数で割り引く | 0-05、③の7.1節。W1 p.27「the term e−rd(Td−Ths) represents the factor used for discounting the payoff」 | 仮定、F（受渡日まで割り引く形） |
| 3-07 | N(d2) は、リスク中立の確率で、満期に行使される（満期の為替が行使価格を超える）確率。T5 では 0.5380 で、モンテカルロ法で行使された本の割合（100万本で 0.5383）と近い。実際に行使される確率の予想ではない | W1 p.12 式(38) N(φd−) = P[φS_T ≥ φK]、W1 p.11「also represents the risk-neutral exercise probability of the option」、O1「(this probability is, under risk neutrality, evaluated by the standardized normal distribution function N)」。数値は EX 3、EX 9 | F＋計算 |
| 3-08 | 式の検算：同じ条件のプットの値段は 98.39。コール − プット = 141.56 − 98.39 = 43.17 で、割引の係数 ×（フォワード − 行使価格）× 額 = 43.17 と一致する。右辺は、行使価格 150円でドルを買う為替予約の今の値で、コールを買いプットを売ると、満期にどちらに動いても予約と同じ受け払いになるから | W1 p.12 式(40)「call − put = forward」、式(41)。EX 3 | F＋計算 |
| 3-09 | T5 のプットは今のフォワードで行使しても得がないので、値段 98.39 はすべて時間的な価値で、コールの時間的な価値と同じ額になる（3-08 の式から） | EX 3 | 計算＋I |
| 3-10 | **デルタ**：今の為替が少し動いたときの、オプションの値段の変化の割合。T5 のフォワードのデルタ N(d1) は 0.5772。今の為替を ±1円動かすと、T5 の値段は +11.38／−10.90 変わる（差が上下で違うのは、値段が為替に対して曲がっているから）。管理とヘッジは⑤ | O1「How much the value of the option is altered by a change in the current share price is called the "delta" of the option.」、W1 p.8 式(16)(17)。数値は EX 3 | F（定義）、計算 |
| 3-11 | 仮定と限界：(1) ボラティリティが満期まで一定 (2) 為替が飛ばずに連続して動く（ジャンプがない） (3) いつでも費用なしに売り買いでき、どんな額でも持てる (4) 金利が一定。W1 は、このモデルを使うのは為替の統計的な性質を表すからではなく（表していない）、実務とフロントのシステムで広く使われ、値段とボラティリティの換算の道具だからだと書く | W1 p.6 の仮定 1〜3、W1 p.5〜6「We consider this standard model not because it reflects the statistical properties of the exchange rate (in fact, it doesn't) but because it is widely used in practice and front-office systems and mainly serves as a tool to communicate prices」。O1「In modern option pricing the interest rate can be stochastic, the volatility … can vary stochastically over time, the price process can include jumps, transaction costs can be positive」。R3 p.3 脚注8（Hull の、ボラティリティ一定とジャンプなしの仮定）は抜き出しで化けているので使わない | F |
| 3-12 | 式の中で観察できないのはボラティリティだけ。だから、ボラティリティは市場データから見積もるか、オプションの値段が分かれば式を逆に解いて出す（4節） | O1「All the parameters in the equation can be observed except sigma, which has to be estimated from market data. Alternatively, if the price of the call option is known, the formula can be used to solve for the market's estimate of sigma.」 | F |
| 3-13 | 歴史：1900年の Bachelier の式は、金利ゼロと、株価がマイナスになりうる動きを仮定していた。その後、株価を対数正規分布として改良されたが、リスクの上乗せを含む未知の割引率が残った。1973年に Black と Scholes、Merton が、上乗せの要らない式を出した | O1「Louis Bachelier in his Ph.D. thesis at the Sorbonne in 1900 … based on unrealistic assumptions, a zero interest rate, and a process that allowed for a negative share price」「They assumed that stock prices are log-normally distributed」 | F |
| 3-14 | O1 は株のオプションで説明しているが、同じ方法が通貨のオプション、金利のオプション、先物のオプションにも使われると書く。O1 は通貨のオプションの例として、ドルで支払う予定の英国の輸入企業が、ドルのコールを買ってポンド安の片側のリスクをヘッジする例を挙げる | O1「The same method has been used to determine the value of currency options, interest rate options, options on futures, and so on.」「An importing British firm … can hedge against the one-sided risk … by buying call options for dollars」 | F |
| 3-15 | アメリカ型（満期までいつでも行使できる）の評価には別の方法が要るが、T5 はヨーロッパ型なので要らない。FX のオプションは、特に断らなければヨーロッパ型。日本のドル円の通貨オプション（店頭）は、ほとんどがヨーロッパ型 | W1 p.4「Usually, FX options are European. If you don't mention anything, they are understood to be of European exercise style.」、J1 p.2「ヨーロピアン・オプション取引は、本邦ドル／円通貨オプション取引の殆どを占める」（2020年の分析、少なくとも一方が本邦の金融機関の取引） | F |
| 3-16 | 値段は、計算の設定でも動く。例：ATM の期間の補間を方法 A にすると T5 は 141.52 で、方法 B より 0.04 低い（8節）。ボラティリティを 0.01% 変えると約 0.12 動く。為替もボラティリティも動いていない日に時価が動いたら、こうした設定（使ったボラティリティの値、補間、期間の数え方、割引のカーブ）の変更をまず疑う | EX 4、EX 8。最後の文は I | 計算＋I |

## 4 インプライド・ボラティリティ

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 4-01 | **インプライド・ボラティリティ**：オプションの値段から、式を逆に解いて出したボラティリティ | J1 p.7「インプライドボラティリティとは、約定されたオプション価格をもとに、オプションの理論価格式を逆算することで得られるボラティリティのことである」、R3 p.1「オプション価格からIVを算出するにはモデルが必要になります」 | F |
| 4-02 | FX のオプションの市場では、値段をインプライド・ボラティリティで示すのが標準。ブラック・ショールズの式は、市場とのずれがあっても、ボラティリティと値段を換算する道具として、ディーラー、ブローカー、リスク管理のシステムの標準になっている | W1 p.4「It is a standard in the FX options market to quote prices for FX options in terms of their implied volatility.」「as a basic tool to convert volatilities into values and values into volatilities, it is the market standard for dealers, brokers, and basically all risk management systems」 | F |
| 4-03 | 値段からボラティリティへの換算が一対一になるのは、値段がボラティリティとともに必ず増えるから。ただし、ニュートン法で解くときは始める値の選び方に注意が要る（大きな値から始めると、次の値がマイナスになることがある） | W1 p.37〜38「In particular the mapping σ → v(σ) is invertible. However, the starting guess for employing Newton's method should be chosen with care」「The danger is that a large initial guess could lead to a negative successive guess for σ.」 | F |
| 4-04 | 式から直接ボラティリティを出す形はないので、繰り返し計算（根の探索）で解く | Q1 p.9「Due to the lack of analytical form, the implied volatility must be computed iteratively through a root search algorithm.」 | F |
| 4-05 | 二分法の例：仮定の「市場の値段」1ドルあたり 7.50円から、1%〜50% の範囲で始めると、1回目 25.5%、4回目 10.19%、10回目 10.714% で値段の差 −0.0006円。34回で幅が 0.00000001% 未満になり、解は 10.7149%。1回ごとに範囲が半分になるので、10回で 1/1024 | 二分法そのものは K。数値は EX 5 | K＋計算 |
| 4-06 | 同じ 7.50円でも、入力を取り違えると別のボラティリティが出る：今の為替をフォワードとして使うと 5.95%、ボラティリティの期間を受渡日までの1年にすると 10.66%、割引を忘れると 10.60%。ドルの金利を入れ忘れてフォワードを 157.66円にすると、ボラティリティ0でも 7.59円になり、解がない | EX 5 | 計算 |
| 4-07 | だから、ボラティリティの数字には、どのモデルで、どの入力（フォワード、割引、期間の数え方）から出した値かを添えて記録する。③で「金利には表し方を添える」としたのと同じ理由で、添えないと受け取った側が同じ値段を再現できない | 4-06 の計算、R1 p.3（ボラティリティの値はモデル依存）、③の1節。I | I |
| 4-08 | 実務の見方：オプションの公式で IV を出すとき、モデルの仮定が現実に合っているかより、プレミアム（代金）からボラティリティへの変換式としての使いやすさが重視される傾向がある。Rebonato の「間違った式に入れる間違った数で、正しい値段を出す」という言い方を W1 が引いている | R2 p.3「実務的には、オプションの公式を用いてIVを算出する場合、オプションのプレミアムからボラティリティへの変換式としての実用性がフォーカスされる傾向」、W1 p.46「Rebonato's well-known statement of implied volatility as the wrong number in the wrong formula to obtain the right price」 | F |
| 4-09 | Q1 は、Bachelier や BS のモデルは主に値段をボラティリティで伝える「報告のモデル」として使われ、普通のオプションの値段は需要と供給で決まるので、報告のモデルの選び方では値段は変わらない、と書く | Q1 p.9「the Bachelier and BS models are primarily used as reporting models to report option prices via their implied volatilities」「The choice of the reporting model does not affect the price of the vanilla option because prices are determined by supply and demand in the market.」 | F |
| 4-10 | **ヒストリカル・ボラティリティ**：過去の一定期間の値動き（変化率）の標準偏差を年あたりにしたもの | J1 p.8 脚注15「過去の一定期間における価格変動率の標準偏差のことをヒストリカル・ボラティリティと呼び」、R1 p.7「過去のデータから標準偏差を算出してリスク量を把握する場合（これを「ヒストリカル・ボラティリティ」といいます）」 | F |
| 4-11 | 出し方：日々の終値から変化率（対数）ln(今日 ÷ 前日) を作り、標準偏差（n−1 で割る）を出し、年あたりにする | W1 p.33〜34 式(122)〜(127) | F |
| 4-12 | 例（仮定の11営業日の終値）：変化率10個の標準偏差は1日あたり 0.4672%。年あたりは、√250 倍で 7.39%、√365 倍で 8.93%、W1 の式(128)（変化率の数 ÷ 暦の日数 × 365 = 10 ÷ 14 × 365）で 7.54%。同じデータでも、年あたりにする置き方で値が変わる | 数値は EX 6。式(128) B = N/k × d は W1 p.34〜35。√250 は R1 p.3 の書き方（20bps/√250） | 計算、F（式） |
| 4-13 | ヒストリカルとインプライドは、測るものと時点が違う。ヒストリカルは過去の実際の値動き。インプライドは今の値段に含まれる、これから満期までの値。J1 は、ヒストリカルは過去の価格変動に基づくもので、将来の不確実性とは必ずしも一致しないと書く。R1 は、オプションの価格は将来の予測を含む「フォワード・ルッキングな変数」だと書く | J1 p.8 脚注15「ヒストリカル・ボラティリティはあくまで、過去の価格変動に基づいたものであり、将来の不確実性とは必ずしも一致しない」、R1 p.7「オプションの価格は投資家の将来の予測を含むという意味で「フォワード・ルッキングな変数」」。例は EX 6（7.39〜8.93% と 9.997%） | F＋計算 |
| 4-14 | 使い道：活発なオプションの市場がなければ、ボラティリティは過去のデータから見積もるしかない。ドル円のように流動性のある通貨の組では、ボラティリティ自体がトレーダー、ブローカー、データの画面で示される | W1 p.33「If no active option market is present, the only source of information is estimating the historic volatility.」「In liquid currency pairs volatility is often a traded quantity on its own, quoted by traders, brokers, and real-time data pages.」 | F |
| 4-15 | 過去のデータから変化率の平均（ドリフト）を見積もるのは、とても当てにならない。ボラティリティの見積もりのほうがずっと質がよい。リスク中立の値付けでは、平均は金利から決まるので見積もらなくてよい | W1 p.36「Notice that the quality of the return estimate is horrendously bad.」「Quality of the volatility estimate is substantially better than the return estimate. In risk-neutral pricing (assuming it works), returns can be inferred from money market rates」 | F |
| 4-16 | インプライド・ボラティリティには、市場の流動性も映る。J1 は、2020年3月に大口の取引が難しくなった局面で、オプションの価格が上がり、逆算した IV にその影響が出たと書く。同じ時期に、取引した主体ごとの IV のばらつきが広がった | J1 p.7 BOX「オプション価格から逆算したインプライドボラティリティは、こうしたオプション市場の流動性も反映している」、J1 p.4「20 年 3 月については、主体間のインプライドボラティリティのばらつきが拡大した」（2020年の分析） | F |
| 4-17 | インプライド・ボラティリティは、金融市場で広く使われている指標である | J2 p.2「インプライド・ボラティリティ（IV）と呼ばれ、金融市場で広く用いられている」 | F |

## 5 スマイルとサーフェス

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 5-01 | ブラック・ショールズの式はボラティリティが一定だと仮定するが、市場の値段から逆に出したボラティリティは、期間とデルタ（行使価格）ごとに違う | W1 p.37「The Black-Scholes model assumes constant volatility throughout. However, market prices of traded options imply different volatilities for different maturities and different deltas.」、R3 p.3「ブラック・ショールズ・モデルやブラック76モデルでは、そもそもボラティリティが（権利行使価格に依存せず）一定であることを仮定しています」 | F |
| 5-02 | **スマイル**：同じ期間のオプションで、行使価格（の離れ方）によってインプライド・ボラティリティが違うこと。グラフが笑った口の形になることがあるので、こう呼ぶ。**期間の構造**：期間ごとにボラティリティが違うこと。**ボラティリティ・サーフェス**：期間の構造とスマイルを合わせた、期間と行使価格（デルタ）の2つで決まる面 | W1 p.39「This effect is called the volatility smile. The term structure and smile together are called a volatility matrix or volatility surface」、R3 p.3（抜き出しの重複部分）「権利行使価格と IV の関係は人の笑顔のような形状をしていることから、このカーブをスマイル・カーブといいます」 | F |
| 5-03 | スマイルが出る理由の1つ：実際の値動きは正規分布より大きな動きが起こりやすい（裾が厚い）。正規分布に基づく値段は暴落（や急騰）を小さく見積もるので、それに備えるオプションに上乗せが付く。R3 は国債先物と国債の金利の日々の変化の尖度が 8.3〜11.5（正規分布は3）だったと示し、スマイルの発生は1987年のブラック・マンデーがきっかけと言われると書く | R3 p.1「オプションの売り手が正規分布に基づいて判断すると、例えば価格の暴落（金利の急騰）を過小評価してしまう可能性がある」「これがボラティリティ・スマイルと呼ばれる現象です」、R3 p.2 表1（2000/1〜2019/12 の日次、カートシス 9.019、8.296、8.600、11.504） | F |
| 5-04 | R3 の「ブラック76モデルと呼ばれる正規分布に基づくモデル」は、先物価格の変化率（対数）を正規分布とする（価格そのものは対数正規分布）という意味。価格や金利の変化の幅そのものを正規分布とする Bachelier のモデル（7節）とは別 | R3 p.1「ブラック76モデルと呼ばれる正規分布に基づくモデルが商慣行として用いられています」。同じ筆者の R2 p.1「ブラック・モデル…このモデルの特徴は先物のリターンが正規分布に従うことを前提としますが、このことは先物価格が対数正規分布に従うことを意味します」。SOURCES.md の注意 | F、I（R2 で R3 の書き方を読む） |
| 5-05 | 国債先物オプションでは、各社が違うモデルを使うと混乱するので、ブラック76モデルを標準とし、正規分布から出る値段にプレミアムを付けるという商慣行になった（R3 の筆者の説明、2020年時点） | R3 p.3「実務の現場では、各社が異なるモデルを用いると混乱するため、正規分布に基づくブラック76モデルを標準モデルとし、実際の取引に当たっては正規分布から示唆されるプライスにプレミアムを付すという商慣行が生まれた」 | F |
| 5-06 | W1 の 2005年4月のユーロ／ポンドの例：ATM のインプライド・ボラティリティは1週間 4.69%〜2年 6.09% と期間で違い、日によっても動く。だから期間の構造があり、その構造自体が時間とともに動く | W1 p.39 表1.7、「We have a term structure of volatility as well as a stochastic nature of the term structure curve as time passes.」（ドル円ではない） | F |
| 5-07 | FX の市場では、インプライド・ボラティリティを、行使価格ではなく、アウト・オブ・ザ・マネーのコールとプットのデルタに対して示す。25デルタのコールのように示せば、今の為替によらない言い方になり、行使価格は取引が決まる直前に今の為替から決める | W1 p.39「In foreign exchange options markets implied volatilities are generally quoted and plotted against the deltas of out-of-the-money call and put options. This allows market participants to ask various partners for quotes on a 25-delta call, which is spot independent.」 | F |
| 5-08 | **ATM**（アット・ザ・マネー）：行使価格を「真ん中」に置いたオプション。何を真ん中とするかに慣行が複数ある：今の為替（個人向けの商品）、フォワード（1年を超える期間や新興国通貨の組）、コールとプットのデルタが等しくなる行使価格（主要な通貨の組で1年まで）。どれを使うかは慣行で、時とともに変わりうる | W1 p.39「For retail products, strike is commonly understood to be at the current spot. In the interbank market, strike is equal to the forward rate for options with tenors above one year or for emerging markets currency pairs. … For tenors up to one year in standard currency pairs, strike is chosen to make the delta of the call and put equal.」「Which at-the-money version is applied is convention-based and may change over time.」 | F |
| 5-09 | 資料ごとに ATM の定義が違う例：J1 は分析で「ATM は権利行使価格が約定時のドル／円スポットレートと等しいこと」とする。R1 のスワップションの ATM はフォワード・レート（ATMF） | J1 p.4 図表7 の注、R1 p.3〜4「権利行使価格がフォワード・レートで定義されます（…At The Money Forward（ATMF）と記載することもあります）」 | F |
| 5-10 | **リスク・リバーサル**：同じ期間の25デルタのコールのボラティリティから、25デルタのプットのボラティリティを引いた差。スマイルの傾き（片寄り）を示す。**バタフライ**：25デルタのコールとプットのボラティリティの平均が、ATM のボラティリティをどれだけ上回るか。スマイルの膨らみを示す。どちらも、取引の戦略の名前としても、スマイルを表す数の名前としても使われる | W1 p.42 式(145)(146)、W1 p.40「the terms risk reversal and butterfly/strangle are used both as names for trading strategies and numbers indicating the symmetric decomposition of the volatility smile」。J2 p.2「コール・オプションとプット・オプションの IV の差であるリスク・リバーサル（RR）」 | F |
| 5-11 | FX の市場は、ATM、リスク・リバーサル、バタフライ（ストラングルとも呼ぶ）を示す。J2 は、ベンダーから取れる通貨オプションのデータは ATM の IV、10デルタと25デルタのリスク・リバーサルとストラングルの5系列で、足し引きして各デルタの IV を得ると書く | W1 p.40「the market quotes risk reversals (RR) and butterflies (BF) or strangles」、J2 p.8 脚注9「ATM における IV、デルタ 10 およびデルタ 25 におけるリスク・リバーサル、同ストラングルの計 5 系列」 | F |
| 5-12 | 換算の式（スマイルの版）：25デルタのコール = ATM + バタフライ + リスク・リバーサル ÷ 2、25デルタのプット = ATM + バタフライ − リスク・リバーサル ÷ 2。仮想の1年の値（ATM 10.0%、RR −1.5%、BF 0.30%）では、コール 9.55%、プット 11.05% | W1 p.42 式(147)(148)、H1 p.1 式(1)。数値は EX 7 | F＋計算 |
| 5-13 | リスク・リバーサルがマイナスのとき、ドルのプット（円高に備える側）のほうが、ドルのコールより高いボラティリティで値段が付く。J1 は、2020年3月にドル円の3か月25デルタのリスク・リバーサルが、平時に比べて強い円高警戒を示したと書く | W1 p.40 表1.8 の説明（RR がプラスならコールが高い）からの読み替え。J1 p.3「リスクリバーサルは、平時に比べて強い円高警戒感を示していた」、J1 p.3 図表4（縦軸は負の側に「円高警戒感が強い」） | F、I（符号の読み替え） |
| 5-14 | 日本の為替市場では、リスク・リバーサルは、実需の参加者がヘッジのために実際に取引に使うことも多い（J2 の脚注） | J2 p.7 脚注2「為替市場では、RR は、本邦実需勢を中心にヘッジ用途で実際に取引に用いられることも多く」 | F |
| 5-15 | 市場でよく使われるのは、ブローカーの版（ストラングルの値段で合わせる形）で、数値の解き方が要る。スマイルの版は線形で解けて、リスク・リバーサルが小さいときのよい近似。この章はスマイルの版で計算する（単純化） | W1 p.42「In the more common brokers' version of the smile」、p.43「The smile version is much easier to solve because it is linear, and can be considered a good approximation, especially if risk reversals are small.」、H1 p.1 | F、単純化 |
| 5-16 | デルタから行使価格への換算は、ブラック・ショールズの式のデルタを行使価格について解いて行う。代金を含めないフォワードのデルタ（N(d1)）で換算すると、25デルタのコールは 163.04円、プットは 142.11円（1年、フォワード 152.18円） | W1 p.20 式(56)（今の為替のデルタからの換算）、J2 p.8 脚注9「デルタから権利行使価格への変換は、ブラック・ショールズの公式から得られるデルタの明示式を権利行使価格について解いた式を用いる」。フォワードのデルタの形での換算と数値は EX 7 | F（方法）、計算 |
| 5-17 | デルタには種類がある（今の為替かフォワードか、代金を含めるか）。代金をドル（外貨）で払うと、受け取った代金の分だけドルの持ち高がすでにあるので、デルタからその分を引く（代金を含めたデルタ）。USD/JPY は、代金を含める側の通貨の組 | W1 p.17〜18「For consistency the premium needs to be incorporated into the delta hedge, since a premium in foreign currency will already hedge part of the option's delta risk.」「This is called a premium-adjusted delta or delta with premium included.」、W1 p.19 表1.3（Premium-adjusted の列に USD/JPY） | F |
| 5-18 | 慣行を取り違えると行使価格がずれる：代金を含めたフォワードのデルタ（(K/F) × N(d2)）で換算すると、25デルタのコールは 162.34円（−0.71円）、プットは 141.31円（−0.80円）。ATM を「代金を含めたデルタが等しくなる行使価格 = フォワード × e^{−σ²T/2}」とすると 151.42円（フォワードより −0.76円）。代金を含めない場合は 152.94円 | W1 p.21 式(61)、p.12 式(43)、p.45「Entering "ATM" … up to one-year tenor is expected to produce K+ (K− respectively for USD/JPY)」、H1 p.2 式(4)。数値は EX 7 | F（式と慣行）、計算 |
| 5-19 | W1 は、トレーダーやクオンツがデルタと言うとき、どの種類か（代金を含めるか、今の為替かフォワードか、どの通貨の額か）を必ず尋ねる習慣を付けるべきだと書く。スマイルを示すときも、どのデルタかを指定することが大事 | W1 p.21「It is imperative to develop a habit to ask which notion of delta is applied when traders or quants talk about it」、p.45「It is important to specify the notion that is used to quote the smile.」 | F |
| 5-20 | この章の単純化（ATM = フォワード、デルタ = 代金を含めないフォワードのデルタ）は、W1 が書く USD/JPY の慣行（1年までは、ATM はデルタが等しくなる行使価格、デルタは代金を含める）とは違う。H1 は、OECD の通貨だけの組で1年までは今の為替のデルタを使うことがあるが、2008年以降はフォワードのデルタも使われると書く | W1 p.39、p.45、表1.3。H1 p.1「the percentage or pips spot ∆ may be used for maturities up to and including one year when the currency pair only contains currencies from OECD economies」、脚注2「since the 2008 crisis … forward ∆ tends to be also used」 | F、単純化 |
| 5-21 | 市場の値は少ない点（ATM、25デルタ、10デルタ）にしかなく、その間と外は補間と外挿で埋める。補間と外挿は、ボラティリティ・スマイルを作る作業の一部 | H1 p.1「Market prices of Foreign exchange (FX) options are typically quoted as a sparse set volatilities per option maturity.」、W1 p.43 図1.9「Note that the dots are the only market input. Their interpolation and extrapolation are part of the volatility smile construction.」 | F |
| 5-22 | 補間の方法には、スプライン、カーネル、確率ボラティリティのモデル（Heston、SABR）に基づくもの、vanna-volga などがあり、唯一の方法はない | W1 p.48「kernels are by no means the only way to interpolate. Other methods include splines, stochastic volatility-based approaches (Heston, SABR), vanna-volga-based approaches.」 | F |
| 5-23 | 同じブローカーの値に正確に合う補間でも、方法が違うと、10デルタや25デルタのボラティリティが違ってくることがある（H1 の 2022年11月のユーロ／トルコ・リラの例） | H1 p.1 要旨「different exact interpolations of broker quotes may lead to different implied volatilities at the 10∆ and 25∆ Puts and Calls」、p.5「the resulting vanilla implied volatilities can be quite different, especially the 10∆ Put and Call, even though the error in MS, RR and ATM prices is zero」 | F |
| 5-24 | J2 は、スマイルの補間にスプラインを使うと取り出す分布が不自然になりやすいので、SABR モデルの近似式で補間したと書く。補間の選び方は結果を変える | J2 p.8 脚注12「スプライン補間を用いた場合、対応して得られる分布は、多峰性を持つ非直観的なものになりやすい。このため、本稿では、SABR モデルに基づいて得られる、パラメトリックな補間式（Hagan 近似）を用いる」 | F |
| 5-25 | SABR は、スマイルを補間するための代表的なモデルの名前（この章では名前と位置づけだけ）。R2 は、スワップションでは Bloomberg のスマイルの補間の既定が SABR だと書く | R2 p.6「Bloombergでもスマイルカーブを補間するツールとしてSABRがデフォルトの設定とされています」（2021年時点、筆者の説明） | F |
| 5-26 | T5 に当てはめる（単純化：1年のリスク・リバーサルとバタフライをそのまま使い、ATM は T5 の満期の値 9.997%）：25デルタのプット 11.047%（行使価格 142.16円）、ATM 9.997%（152.18円）、25デルタのコール 9.547%（162.97円）。T5 の行使価格 150円は、プットと ATM の間 | EX 7。ATM に満期の値を使い、RR と BF の差を足す形は、W1 p.48 式(159) の「スプレッドを補間した ATM に足す」考え方に合わせた単純化 | 計算、単純化 |
| 5-27 | 150円のボラティリティを、行使価格で直線に補間すると 10.225%、行使価格の対数で2次式（3点を通る放物線）にすると 10.169%。T5 の値段は、ATM の 9.997% で 141.56、直線で 144.24（+2.68）、2次式で 143.58（+2.02）。補間の方法だけで 0.66 違う | EX 7 | 計算 |
| 5-28 | 同じ3つの数を慣行 B（代金を含めるデルタ、ATM はデルタが等しい行使価格）で読むと、150円のボラティリティは直線で 10.146%、2次式で 10.106% になり、T5 の値段は 143.31、142.84（慣行 A よりそれぞれ 0.93、0.74 低い） | EX 7 | 計算 |
| 5-29 | だから T5 では、ATM の値だけで計算するか、スマイルから読むかで、時価が 200〜270万円違う。T5 は行使価格がフォワードより低い（円高側の）ドルのコールで、リスク・リバーサルがマイナス（円高側のボラティリティが高い）なので、スマイルから読むと ATM より高くなる | EX 7、5-13。問い2の答え | 計算＋I |
| 5-30 | 期間の補間：ATM の値を全体の分散（ボラティリティの2乗 × 期間）で補間するのは、0 から t2 までの分散は、間の小さな期間の分散の和になるという考え方による。W1 は、時間の方向に同じデルタの分散を直線で補間すると、期間をまたぐ裁定が起こりにくいと書く | W1 p.44 式(151)「which means that total variance over a time interval from t0 to t2 is the sum of all the variances of the sub-intervals」、p.47「In time direction one might connect different slice kernels by linear interpolation of the variances for same deltas. This also normally ensures the absence of calendar arbitrage」 | F |
| 5-31 | ボラティリティを直線で補間する（方法 A）と、全体の分散で補間する（方法 B）とで、T5 の満期（361/365年）では 9.9934% と 9.9967%（差 0.003%、値段で 0.04）でほとんど同じ。1.5年では 10.150% と 10.201%（差 0.05%）。仮定の 1.5年の ATM のオプション（2,000万ドル）では値段が 146.94 と 147.68 で 0.74 違う | EX 8 | 計算 |
| 5-32 | 1.5年で差が出るのは、1年から2年の間だけのボラティリティ（フォワードのボラティリティ）が √((0.103² × 2 − 0.100² × 1) ÷ 1) = 10.59% と、どちらの点より高いから。方法 B はこの値で分散を足し、方法 A は 10.0% と 10.3% の真ん中を取る。T5 は1年の点のすぐ手前なので差が小さい | W1 p.44 式(152)。数値は EX 8 | F（式）、計算、I |
| 5-33 | W1 は、ATM の期間の補間で、週末や休日（ロンドン、ニューヨーク、東京など）にはボラティリティが小さいとして分散を減らす調整を書くが、減らす割合は任意で、トレーダーによって意見が違うと書く。期間を暦の日で数えるか、営業日で数えるかも値を変える（4-06 で、営業日 245 ÷ 250 とするとインプライドが 10.76%） | W1 p.44「Obviously, the reduction percentages are arbitrary and different traders may have different opinions about these.」。数値は EX 5 | F、計算 |
| 5-34 | 時価を再現するために記録するもの（スマイルの部分）：市場の値（ATM、リスク・リバーサル、バタフライ）とその期間・取った時刻・出どころ、ATM とデルタの慣行、スマイルの版かブローカーの版か、行使価格の間の補間と外挿の方法、期間の補間の方法（分散か、休日の扱いか）、使ったモデル（式）。EX 7、EX 8 で、これらを変えるとどれも値段が変わった | 5-18、5-27、5-28、5-31、5-33 からの帰結 | I |
| 5-35 | ボラティリティの出どころ：W1 はデータの例として、BBA（過去のスマイルのデータ）、Bloomberg の画面（インプライドとヒストリカル）、Reuters の画面、ブローカー（ICAP、GFI、Tullett Prebon）などを挙げる。W1 は、Reuters の画面ではどの数が市場の入力で、残りがどう補間・外挿されたかが分からないと書く | W1 p.49〜52 1.5.9節、p.51 図1.15「It is not obvious to me (but hopefully to Reuters and its subscribers) which figures are used as market input and how the rest of the figures are interpolated or extrapolated.」（2017年の版の記述） | F |
| 5-36 | ボラティリティ自体も時間とともに動く（確率的に見える）。だから、ある日のサーフェスは、その日の時点の値として記録する | W1 p.52「FX volatility appears stochastic」。後半は I | F、I |

## 6 モンテカルロ法

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 6-01 | **モンテカルロ法**：乱数で将来の値（ここでは満期の為替）を多数作り、それぞれの受け取りを計算して平均を取り、オプションの値段（割り引いた期待値）を見積もる方法 | M1 p.1「Monte Carlo methods for estimating expected values of financial payoff functions based on underlying assets」、p.2（N 本の独立なサンプルの平均 f̄N ≈ E[f]） | F |
| 6-02 | 満期の値は、リスク中立の確率で作る：満期の値 = 今の値 × exp((金利 − σ²/2)T + σW(T))（M1 の株の例）。T5 ではフォワードで書いて、満期の値 = フォワード × exp(−σ²T/2 + σ√T × Z)、Z は標準正規分布の乱数。平均がフォワード 152.18円になる | M1 p.1「S(T) = S0 exp((r − ½σ²)T + σW(T))」、W1 p.6 式(2)、W1 p.8（フォワードはリスク中立の平均）。T5 の形は EX 9 | F（式）、I（フォワードでの書き方）、計算 |
| 6-03 | T5 を 種 20261214 で、本数 1,000、4,000、16,000、64,000、256,000、1,000,000 にすると、推定値は 147.03、147.72、143.78、143.13、142.35、141.96、標準誤差は 6.18、3.24、1.60、0.80、0.40、0.20。式の値は 141.56 | EX 9 | 計算 |
| 6-04 | **標準誤差**：モンテカルロ法の推定値が、本当の値からどれくらいずれうるかの目安。1本ごとの値の標準偏差 ÷ √本数。中心極限定理から、本数が多いと誤差は正規分布に近づく | M1 p.2「the Central Limit Theorem proves that for large N the error is asymptotically Normally distributed εN(f) ∼ σ N^{−1/2} Z」 | F |
| 6-05 | 本数を4倍にすると標準誤差は約半分になる（T5 で 0.49〜0.52倍）。1本ごとの値の標準偏差（約 200.6）は本数によらずほぼ一定なので、√本数 で割った値が小さくなる。誤差を 1/10 にするには本数を100倍にする必要がある | M1 p.2（σ N^{−1/2}）。数値は EX 9。最後の文は式からの計算（I） | F＋計算、I |
| 6-06 | 範囲の目安：推定値 ± 3 × 標準誤差 の範囲に、本当の値が約 99.7% の確率で入る（M1）。T5 の 16,000本では 138.98〜148.58。100万本では、95% の範囲（± 1.96 倍）141.57〜142.36 に式の値 141.56 がわずかに入らず、99.7% の範囲には入る。95% の範囲は20回に1回は外れる幅 | M1 p.3「Typically we use s = 3, corresponding to a 3-standard deviation confidence interval, with 1 − 2Φ(−s) ≈ 0.997」。数値は EX 9。1.96 は K | F＋計算、K（1.96） |
| 6-07 | 同じ種でもう一度計算すると、同じ値（16,000本で 143.784063）になる。別の種（20261215）では、1,000本で 146.92、100万本で 141.40 と少し違う。差は標準誤差の数倍の範囲 | EX 9 | 計算 |
| 6-08 | だから、モンテカルロ法の時価を再現するには、乱数の種、本数、乱数の作り方（どの生成器か、どの順に使うか）、時点の刻み方を記録する。どれかが違えば、同じ入力でも値が標準誤差の範囲で違う | 6-07 からの帰結。M1 は種について書いていない（M1 のコードは randn を使うだけ） | I |
| 6-09 | 誤差を減らす工夫（分散を減らす方法）として、対称な乱数を使う、期待値の分かる別の受け取りを使う（control variates）などがある。M1 の例では、control variates で誤差が 0.179 から 0.045 に減った | M1 p.6「antithetic variables / control variates / importance sampling …」、p.8「estimated price (without CV) = 17.624089 +/- 0.178710 / estimated price (with CV) = 17.651112 +/- 0.045128」 | F |
| 6-10 | T5 のような普通のオプションは式で値段が出るので、モンテカルロ法は要らない（式と比べて誤差を確かめる例として使う）。途中の経路で支払いが決まる商品や、式で解けないモデルでは、経路を時点ごとに作るモンテカルロ法を使う | M1 p.12「the option is path-dependent, and/or the SDE is not integrable」（経路を近似して作る場合）。O1「Options on instruments other than shares give rise to other formulas that sometimes have to be solved numerically.」 | F |
| 6-11 | 平均の為替で決まるオプション（仮定）：T5 と同じ額・行使価格で、満期までの12回の為替の平均で決まるもの。種 20261216、10万本、1本につき12個の乱数で、値段は 119.17（標準誤差 0.44）。同じ経路の最後の点で決まるオプション（T5 と同じ）は 140.80（標準誤差 0.63、式の値 141.56）で、平均で決まるほうが 21.64 安い | EX 9 | 計算 |
| 6-12 | 平均で決まるほうが安いのは、平均を取ると満期の値のばらつきが小さくなり、時間的な価値が減るから。本質的な価値で比べると、平均のほうが高い（途中の時点のフォワードの平均 154.04円 > 152.18円で、79.99 と 43.17）のに、値段は安くなる | EX 9。理由の説明は K（平均のばらつきが小さいことは、Q1 p.4 の式(3) が「basket options and Asian options」に使える、という記述の前提と同じ） | 計算、K |
| 6-13 | 平均の為替で決まるオプションの例の単純化：12回の時点は満期までを12等分した点、途中のフォワードは今の為替から満期のフォワードへ一定の割合で動く、ボラティリティは一定、差額を受渡日に円で受け取る | EX 9 の出力の「単純化」 | 単純化 |
| 6-14 | M1 は、資産の数が少ない（3つ以下）なら偏微分方程式を数値で解くほうが安いことが多く、多いならモンテカルロ法のほうが安いと書く | M1 p.1「Usually less costly than MC when there are very few underlying assets (M ≤ 3), but much more expensive when there are many.」 | F |
| 6-15 | ⑩の将来の値の見積もり（PFE）でも、将来の市場の値を乱数で多数作るので、同じ記録（種、本数、刻み）が要る | 本の構成（BRIEF.md）。中身は⑩ | 本の設定 |

## 7 金利のオプション：キャップとスワップション

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 7-01 | **キャップ**：ある金利が、前もって決めた金利（行使の水準）を上回ったとき、その差額を売り手が買い手に払うオプション。利払いのたびに行使の機会がある | R1 p.10「キャップとは、ある金利が、事前に定めた金利を上回った場合、その差額をキャップの売り手が買い手に支払うオプションです」、p.11「キャップとフロアの大きな特徴は権利行使が複数回ある点です」 | F |
| 7-02 | **キャップレット**：キャップのうち、1回の利払いの分だけを取り出したオプション。キャップはキャップレットの組み合わせ（合計）で、キャップレットの値段が分かればキャップの値段も出せる | R1 p.11「その一つのオプションだけを取り出したものをキャップレットとフロアレットといいます。その意味では、キャップ（フロア）とは、キャプレット（フロアレット）のポートフォリオと解釈できます」 | F |
| 7-03 | キャップレットは、③の3節のフォワードレートを原資産とするオプションと見られる。3年目（2028-12-14〜2029-12-14）のフォワードレートは D2 ÷ D3 − 1 = 1.3037% | EX 10、③の3節。前半は C1 p.3 式(1)（R(t) は、固定 K と交換するスワップの値が0になる K）からの読み方 | I、計算 |
| 7-04 | LIBOR のキャップレットは、期間の初めに金利が決まり、終わりに払う。LIBOR の後は2つの形がありうる：期間の後決め複利をもとにするもの（期間の終わりまで支払いが決まらない）と、期間の初めに決まる OIS の金利をもとにするもの | C1 p.1「The payment occurs at the end of the accrual period … while the Libor rate itself … is already known at the start of the accrual period.」「replaces the Libor rate by the compounded overnight rate over the accrual period … its payoff is only known at the end of the accrual period」 | F |
| 7-05 | 後決めのキャップレットは、期間に入る前なら、前決めのものと同じかそれより高い。期間の中の金利が確定的なときだけ同じになる | C1 p.3 式(2)「the backward-looking caplet is always worth at least as much as the forward-looking caplet, provided we have not yet entered the accrual period」「we have equality in (2) if and only if interest rates are deterministic in the accrual period」 | F |
| 7-06 | 後決めの金利は、期間に入ってからも毎日の金利で少しずつ決まっていくので、不確かさは期間の終わりに向けて減っていく（C1 のモデルの置き方） | C1 p.2「Once the rate enters the accrual period, it keeps evolving stochastically but its volatility is gradually scaled down to account for already realized overnight fixings.」 | F |
| 7-07 | キャップレットの例（仮定）：想定元本 10,000、3年目の TONA の後決め複利、行使の水準 1.50%、ノーマル・ボラティリティ 0.55%、期間の終わり（3年）に払う（3年の係数 0.967671）。オプションの期間を期間の初め（2年）とすると 21.48（想定元本の 21.5bp）、期間の終わり（3年）とすると 28.06（28.1bp）。差 6.58 | EX 10 | 計算 |
| 7-08 | 期間に入ってから不確かさが直線的に減ると置く（C1 の式(10) の考え方で q = 1）と、実質の期間は 2 + 1/3 年で、値段は 23.82。本当の値はモデルの置き方で2年と3年の間のどこかになるので、どう置いたかを記録する | C1 p.8 式(10)（α̃ = α√(1 + (τ1 − τ0)/(3τ0))、Piterbarg による初期のボラティリティの調整。SABR の文脈）。ノーマル・ボラティリティの式にこの期間を使うのは筆者の当てはめ。数値は EX 10 | F（式）、I（当てはめ）、計算 |
| 7-09 | **スワップション**：将来の決まった日に、前もって決めた固定金利で金利スワップを始める権利。固定金利を払うスワップを始める権利をペイヤーズ、受け取るスワップを始める権利をレシーバーズと呼ぶ | J2 p.7 脚注1「固定受け・変動払いの金利スワップのオプション取引はレシーバー・スワップション、固定払い・変動受けの金利スワップのオプション取引はペイヤー・スワップションと呼ばれる」、R1 p.2 | F |
| 7-10 | スワップションを行使すると、その後何年にもわたって支払いが続くので、値段の式には割引の係数の合計（スワップの固定の側の1%分の今の値に当たるもの）が掛かる | R2 p.6「Aが掛けられている理由は、スワップションが行使された場合、n年スワップを払うというポジションが生まれるため、n年間キャッシュ・フローが発生し、その時点時点のキャッシュ・フローを割り引いているためです」、R2 p.2・p.5 の式（A = Σ D(0, t)） | F |
| 7-11 | 例（仮定）：1年後に始まる5年の固定払いのスワップを始める権利、想定元本 10,000。係数の合計（2〜6年）4.759112、フォワードのスワップ金利 = (0.991080 − 0.920647) ÷ 4.759112 = 1.4800%（③の2節のパーレートと同じ考え方を、1年後に始まるスワップに当てはめたもの） | EX 10。式の形は③の2節の C2-2 の考え方（K） | 計算、K |
| 7-12 | ノーマル・ボラティリティ 0.60% で、行使の水準をフォワード（1.4800%）にすると 113.92（想定元本の 113.9bp）、+0.25%（1.7300%）にすると 64.18（64.2bp）。ATM では 想定元本 × 係数の合計 × σ × √(T ÷ 2π) の簡単な形になる | EX 10、Q1 p.4 式(2)（ATM の Bachelier の値 σn√(T/2π)） | 計算、F（式） |
| 7-13 | **ノーマル・ボラティリティ**：金利（や価格）の変化の幅そのものを正規分布とするモデル（Bachelier のモデル、ノーマル・モデル）でのボラティリティ。変化の幅を年あたりで示すので、bp で表す。ブラックのモデルのボラティリティ（変化率）とは意味が違う | Q1 p.3 式(1)（dFt = σn dWt）、p.2 脚注1「the term "normal volatility" is more widely used than "Bachelier volatility."」、p.4「while the BS volatility σbs measures the relative change in Ft, the Bachelier volatility σn measures the absolute change in Ft」、R2 p.2〜3 | F |
| 7-14 | 式（Bachelier）：値段 = 割引の係数 ×（(F − K) × N(d) + σn√T × n(d)）、d = (F − K) ÷ (σn√T)。n は標準正規分布の密度 | Q1 p.3 式(1)、R2 p.5 のノーマル・モデルのペイヤーズの式。EX 10 で計算 | F＋計算 |
| 7-15 | 金利の市場では、スワップションをノーマル・ボラティリティで示し、管理している（Q1）。金利の日々の変化が金利の水準に比例するという BS の仮定が、実際のデータでは弱いからだと Q1 は書く | Q1 p.2「swaptions are quoted and risk-managed by Bachelier volatility. This is because the proportionality between the daily changes in and the level of the interest rate—a key assumption of the BS model—is empirically weak.」 | F |
| 7-16 | 円の金利では、マイナス金利になってからブラックのモデル（金利が対数正規分布でマイナスにならない）が使えなくなり、ベンダーがブラックの IV を出さなくなって、ノーマル・モデルが広まった（R2 の筆者の経験。2021年時点） | R2 p.2「マイナス金利以前は、スワップションのIVを計算するときのデフォルトのモデルはブラック・モデルに基づくもの」「ブラック・モデルのIVをBloombergなどのベンダーが提供しなくなり、スワップ・レートが正規分布に従うノーマル・モデルが普及されていくことになりました」、R2 p.6「ブラック・モデルでは金利がマイナスになると算出できなくなる」 | F |
| 7-17 | 金利を一定の幅だけずらしてブラックのモデルを使う方法（シフティッド・ログノーマル）も実務で使われ、ずらす幅は慣行による（Bloomberg では 2% が既定の傾向、円では 1% や 2% という筆者の印象。2021年時点） | R2 p.4「どの程度シフトされるかは商慣行によるところが多く、例えば、Bloombergでは2％がデフォルトで用いられる傾向にあります」「円金利について筆者の実感では1%や2％などといった区切りの良い数値が用いられているという印象です」（R2 p.4 の脚注7 は抜き出しで化けて読めないので使わない） | F |
| 7-18 | 同じ値段を、変化率で示すボラティリティ（ブラックのモデル）で言い表すと別の数になる：キャップレット（2年とした場合）39.82%、スワップション ATM 40.82%、+0.25% で 37.68%。ノーマル・ボラティリティを行使価格によらず同じとしても、ブラックのボラティリティでは行使価格ごとに違う | EX 10。Q1 p.4「σn = σbsF0」（短い期間で2つのモデルが似る関係）。R2 p.1「モデルの選択によって算出されるIVの値や動きは異なります」 | 計算、F |
| 7-19 | 円の金利の市場では、取引の値段をボラティリティでなく代金（想定元本に対する bp）で示す傾向がある。ボラティリティの値はモデルによって違い、業界で使うモデルが複数あるので、ボラティリティで取引すると混乱しうるから（R1 の筆者の見解）。例えば 35bp なら、額面100億円に対して3,500万円 | R1 p.3「円金利市場の場合、プレミアムでクオートされる傾向にあります。ボラティリティの値はモデル依存であり、業界で活用されているモデルは複数あるがゆえ、取引の際にボラティリティを用いて取引を行うと混乱が生じる可能性があることが一因です」「35bpという価格を提示する場合、額面100億に対して3500万円を支払えば」 | F |
| 7-20 | データ会社（Bloomberg など）でスワップションのデータを取ると、特定のモデル（例：ノーマル・モデル）の IV が出る。R1 の図3 は、円の金利の1か月後に行使する ATM のスワップション（2年、5年、10年、20年）のノーマル・ボラティリティの推移（2011〜2020年）を示す | R1 p.3「Bloombergなどでスワップションのデータをとると、特定のモデル（例えば、ノーマル・モデル）に基づいたIVが得られる傾向があります」、R1 p.6 図3「ここではノーマル・ボルを示しています」 | F |
| 7-21 | 日本の店頭デリバティブでは、スワップションの残高（想定元本）は2020年3月末に約140兆円で、固定と変動を交換する金利スワップ（約3,000兆円）よりずっと小さいが、OIS より大きい | R1 p.5「固定と変動金利を交換するスワップは3,000兆円である中、スワップションは140兆円に相当します」、R1 p.6 図2（金融庁資料、2020年3月末） | F |
| 7-22 | 市場の参加者が金利のオプションで分析するときは、国債先物オプションかスワップションがほとんどで、スワップションのほうがキャップやフロアより流動性が高い（R1 の筆者の実感） | R1 p.10「スワップションが使われる最大の理由は、スワップションのほうがキャップやフロアに比べて（相対的に）流動性が高いことが挙げられます」 | F |
| 7-23 | ノーマル・ボラティリティも年あたりの数。0.60% なら、正規分布として1年後のフォワードのスワップ金利が ±0.60% の範囲に入る確率が約68%。1日あたりは 0.60% ÷ √250 = 0.038% | R1 p.3「IVは基本的に年率で表示される点にも注意が必要です」、R1 p.3 の ±1.26bps（= 20bps/√250）の書き方。数値は EX 10 | F、計算 |
| 7-24 | J2 は、円のスワップ金利のオプションにはバシュリエの公式、ドル円にはブラック・ショールズの公式を使い、円の金利ではマイナスを扱うためにシフトを入れるか、バシュリエのモデルを使う必要があると書く | J2 p.6 BOX1「本稿では、円スワップ金利についてはバシュリエの公式、ドル／円レートについてはブラック・ショールズの公式」、J2 p.8 脚注13 | F |
| 7-25 | 2020年4月に原油の先物の値段が初めて大きくマイナスになり、CME と ICE は原油と天然ガスのオプションのモデルを、2020年8月まで一時的に Black–Scholes から Bachelier に切り替えた。値段がマイナスになりうると、モデルを変えなければならないことがある | Q1 p.2「in April 2020, the price of oil futures contracts became sharply negative for the first time in history」「temporarily changed their models for oil and natural gas options from the BS to the Bachelier model until August 2020」 | F |
| 7-26 | Bachelier のモデルも BS のモデルも、それだけでは市場のスマイルに合わないので、値段を決めるモデルとしてはあまり使われず、報告（換算）のモデルとして使われる（Q1） | Q1 p.9「the Bachelier model alone is rarely used as a pricing model … as it cannot fit the market volatility smile. The same limitation holds for the BS model.」 | F |
| 7-27 | 記録に要るもの（金利のオプション）：ノーマルかブラックか（シフトの幅を含む）、後決めのキャップレットのオプションの期間の置き方、使ったカーブ（③）、値段を bp で受け取ったか、ボラティリティで受け取ったか | 7-08、7-17、7-18、7-19 からの帰結 | I |

## 8 公開資料では分からないこと

| ID | 主張 | 根拠 | 区分 |
|---|---|---|---|
| 8-01 | 個々の銀行が、どのデータ会社やブローカーのボラティリティを使い、どの換算の慣行（デルタの種類、ATM の決め方）と補間の方法でボラティリティの面を作っているかは、公開資料では分からない。W1 と H1 は一般的な慣行と方法を示すだけ | SOURCES.md「公開資料では分からないこと」、W1 p.39「A first source of information can be your risk management system」 | 分からない |
| 8-02 | 市場の値がない行使価格や期間（とても遠い行使価格、長い期間）のボラティリティを、銀行がどう決めているかは分からない。J2 は、ATM から大きく離れた行使価格のスワップションは流動性が低いと考えられると書くだけ | SOURCES.md、J2 p.8 脚注7 | 分からない |
| 8-03 | 今のドル円のボラティリティの水準とスマイルの形は分からない。この章の値は仮想で、J2 の分析は 2023年まで、J1 は 2020年の分析 | SOURCES.md、J1、J2 の時点 | 分からない |
| 8-04 | TONA をもとにした円のキャップとフロアが、どれだけ取引されているかは分からない。R1 は、キャップとフロアは円 LIBOR や TIBOR などで取引されると書き（2021年時点）、R1 の残高の表にキャップの列はない | SOURCES.md、R1 p.10「キャップとフロアの場合、円LIBORやTIBOR…など短期金利のオプションが取引される」、R1 p.6 図2 | 分からない |
| 8-05 | 銀行がモンテカルロ法で、どの商品に、何本の経路を使い、種をどう管理しているかは分からない | SOURCES.md | 分からない |
| 8-06 | B社との実際の CSA の内容と、T5 を実際にどのカーブで割り引くかは分からない（この章は円の現金担保と仮定） | 0-05、③の7.1節 | 分からない |
| 8-90 | フロアでは、金利が前もって決めた水準を下回ると、売り手が買い手に差額を払う。8-04 の用語の説明 | R1（sources/mof_swaption1.txt）p.10「フロアとは事前に定めた金利を下回った場合に、その差額を売り手が買い手に支払うオプションです」 | F（codex が足した） |

## 式の一覧（どの資料にあり、どの数値例で確かめたか）

| 式 | 資料 | 区分 | 確かめた数値例 |
|---|---|---|---|
| ブラック・ショールズの式（フォワードの形）：割引の係数 ×（F × N(d1) − K × N(d2)） | W1 p.7 式(7)(9)(11)、Q1 p.4 式(4) | F | EX 3（7.0780円）、EX 4 |
| 通貨の2つの金利の形（Garman–Kohlhagen）：S e^{−rf Td} N(d1) − K e^{−rd Td} N(d2)、ボラティリティは満期まで | W1 p.6、p.29 式(103) | F | EX 3（フォワードの形と一致） |
| コール − プット = 割引の係数 ×（F − K）× 額 | W1 p.12 式(40)(41) | F | EX 3（43.1684 で一致） |
| N(d2) = リスク中立の確率で行使される確率 | W1 p.12 式(38)、p.11 | F | EX 3、EX 9（行使された本の割合 0.5383） |
| 1期間の2項の複製（持つドル =（受け取りの差）÷（為替の差）、作る費用 = 値段） | 資料になし（考え方は O1 の複製） | K | EX 2（8.2976円。リスク中立の確率での平均と一致） |
| 多段の2項（上げ幅 e^{σ√Δt}、下げ幅 e^{−σ√Δt}、確率 (e^{(r−rf)Δt} − d)/(u − d)） | W1 p.32 式(119)〜(121)（演習） | F（式）、K（フォワードで木を作る形と、近づくこと） | EX 2（1,000段で式との差 +0.02） |
| デルタ → 行使価格（代金を含めないフォワードのデルタ） | W1 p.20 式(56)（今の為替のデルタの形）、p.8 式(17) | F（方法）、K（フォワードのデルタの形に直したもの） | EX 7（163.04円、142.11円） |
| 代金を含めたフォワードのデルタ (K/F) × N(d2) | W1 p.21 式(61)、H1 p.1 式(2) | F | EX 7（162.34円、141.31円） |
| ATM（デルタが等しい行使価格）F e^{±σ²T/2} | W1 p.12 式(43)、H1 p.2 式(4) | F | EX 7（151.42円、152.94円） |
| 25デルタのボラティリティ = ATM + BF ± RR/2 | W1 p.42 式(147)(148)、H1 式(1) | F | EX 7（9.55%、11.05%） |
| 全体の分散で期間を補間、フォワードのボラティリティ | W1 p.44 式(151)(152) | F | EX 8（9.9967%、10.59%） |
| ヒストリカル・ボラティリティ（対数の変化率の標準偏差 × √年あたりの数） | W1 p.33〜35 式(122)〜(128) | F | EX 6 |
| モンテカルロ法の標準誤差 = 標準偏差 ÷ √本数 | M1 p.2〜3 | F | EX 9（4倍で 0.49〜0.52倍） |
| Bachelier の式 (F − K)N(d) + σn√T n(d)、ATM で σn√(T/2π) | Q1 p.3 式(1)、p.4 式(2)、R2 p.5 | F | EX 10（キャップレット、スワップション） |
| スワップションの値段 = 係数の合計 × Bachelier の式 | R2 p.2、p.5〜6（A = Σ D(0, t)） | F | EX 10（113.92） |
| ノーマルとブラックのボラティリティの換算（数値で同じ値段になるように解く） | 近似式は Q1 p.4（σn = σbs F0）、p.11〜12 式(17)(18)、R2 p.4 | F（近似式）。この章は二分法で正確に解いた | EX 10 |
| 後決めのキャップレットの実質の期間 τ0 + (τ1 − τ0)/3 | C1 p.8 式(10)（SABR の初期のボラティリティの調整） | F（式）、I（ノーマルのモデルへの当てはめ） | EX 10（23.82） |

## 資料の読み方の注意（執筆で守ること）
- J2 の「オプションの価格は…予想を映じて決定される」は、必ず脚注3（リスク中立確率の分布で、実確率の分布ではない）とあわせて書く（2-11）。
- R3 の「正規分布に基づくブラック76モデル」は、変化率（対数）を正規分布とする意味。Bachelier のモデルと取り違えない（5-04）。
- O1 の式は画像でテキストにない。式は W1 で確かめた（3-02、3-03）。O1 は株のオプションでの説明。
- W1 の市場の表（表1.7〜1.10）は 2005年のユーロ／ポンドで、ドル円ではない（0-04、5-06）。
- R2 p.4〜5 の数値例は「ブラック・ボルは 0.398%、ノーマル・ボルは 0.570%」と書くが、続く検算「0.67 × 0.570 ≒ 0.398%」と近似式 σN ≈ F × σB からは、ノーマル・ボルが 0.398%（約 40bp）、ブラック・ボルが 57.0% と読むのが自然で、ラベルが入れ替わっている可能性がある。本文では使わない。
- R1・R2・R3 は筆者の見解を含む解説記事。市場の慣行の記述は「筆者の説明（年）」と書く。脚注と図の文字の一部は抜き出しで化けているので、化けた所は根拠にしない。
- J1 は 2020年3月を中心とする分析、J2 は 2022〜2023年、R1 の図は 2011〜2020年。日本の市場の様子は、資料の日付の時点の話として書く。
- 1期間の2項の例、二分法、「本質的な価値」「時間的な価値」の定義の言い方は、資料で確かめていない（K）。本文で「資料では確認していない」と書く。
