"""②「商品と契約、取引の一生」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円（ドルは百万ドル）。

市場の値はすべて仮想のもので、実際の市場の値ではない。
単純化:
- 利息の期間は1年ちょうど（日数の数え方の違いを無視する）。
- 割引の係数は、円の金利スワップの仮想の金利から作る（作り方は③）。
- ドルの金利は期間によらず年3.6%（単利）、円の半年の金利は年0.85%と仮定する。
- 休日に当たる日も、例の計算では日付をずらさない（ずらす決め方は2節で説明する）。
- 「仮定」と書いた数字は、説明のために置いたもの。
"""

import datetime as dt

# ---------------------------------------------------------------
# 仮想の市場（評価日 2026-12-14）
# ---------------------------------------------------------------
VAL_DATE = dt.date(2026, 12, 14)
PAR = [0.0090, 0.0100, 0.0110, 0.0120, 0.0130,
       0.0138, 0.0145, 0.0152, 0.0158, 0.0165]   # 1〜10年の釣り合う固定金利（毎年1回払い）
SPOT = 156.25          # 1ドルの円の値段
USD_RATE = 0.036       # ドルの金利（単利、期間によらない）
JPY_6M = 0.0085        # 円の半年の金利


def discount_factors(par):
    """毎年1回払いの釣り合う固定金利から、1〜10年後の割引の係数を作る（作り方は③）。"""
    dfs, annuity = [], 0.0
    for s in par:
        d = (1 - s * annuity) / (1 + s)
        dfs.append(d)
        annuity += d
    return dfs


DF = discount_factors(PAR)


def swap_value(notional, fixed, years, receive_fixed):
    """評価日が支払日の直後なので、変動の側の価値は元本と釣り合う。
    時価 = 想定元本 x (固定金利 - 今の釣り合う固定金利) x 割引の係数の合計。"""
    annuity = sum(DF[:years])
    v = notional * (fixed - PAR[years - 1]) * annuity
    return v if receive_fixed else -v


def fx_forward(t, jpy_rate):
    """t年後に受け渡す予約の値段。円を預けた結果と、ドルに替えて預けた結果が釣り合う値段。"""
    return SPOT * (1 + jpy_rate * t) / (1 + USD_RATE * t)


def fx_value(usd, strike, t, jpy_rate, buy_usd):
    """為替予約の時価 = ドルの額 x (今の予約の値段 - 約定レート) を円の金利で割り引く。"""
    fwd = fx_forward(t, jpy_rate)
    v = usd * (fwd - strike) / (1 + jpy_rate * t)
    return v if buy_usd else -v


def header(title):
    print()
    print(f"==== {title} ====")


print("②「商品と契約、取引の一生」数値例の出力（単位は断りがなければ百万円、ドルは百万ドル）")
print("市場の値はすべて仮想のもの。評価日 2026-12-14（月）")

# ---------------------------------------------------------------
header("1. 仮想の市場と5つの取引の時価")
print("円の金利スワップの仮想の金利と、そこから作った割引の係数（作り方は③）:")
for i, (s, d) in enumerate(zip(PAR, DF), start=1):
    print(f"  {i:2d}年: 金利 {s:.2%}、割引の係数 {d:.6f}")
print(f"ドル円の今の為替 {SPOT}円、ドルの金利 {USD_RATE:.1%}（単利）、円の半年の金利 {JPY_6M:.2%}")

t1 = swap_value(10_000, 0.01826, 7, True)
t2 = swap_value(8_000, 0.01866, 3, False)
t3 = fx_value(32.0, 149.34, 1.0, PAR[0], True)
t4 = fx_value(19.2, 152.05, 0.5, JPY_6M, False)
expected = {"T1": 250, "T2": -180, "T3": 90, "T4": -40}
values = {"T1": t1, "T2": t2, "T3": t3, "T4": t4}
print("時価（銀行Aから見た値）:")
print(f"  T1 円金利スワップ 固定受け 10,000、固定 1.826%、残り7年: {t1:+.2f}"
      f"（7年の今の金利 {PAR[6]:.2%}、割引の係数の合計 {sum(DF[:7]):.4f}）")
print(f"  T2 円金利スワップ 固定払い 8,000、固定 1.866%、残り3年: {t2:+.2f}"
      f"（3年の今の金利 {PAR[2]:.2%}、割引の係数の合計 {sum(DF[:3]):.4f}）")
print(f"  T3 為替予約 ドル買い 3,200万ドル、約定レート 149.34円、残り1年: {t3:+.2f}")
print(f"  T4 為替予約 ドル売り 1,920万ドル、約定レート 152.05円、残り0.5年: {t4:+.3f}")
for k in values:
    print(f"  {k}: 計算 {values[k]:+.2f} -> 丸めると {round(values[k]):+d}、①の値 {expected[k]:+d}、"
          f"{'一致' if round(values[k]) == expected[k] else '不一致'}")
print("  T5（通貨オプション、銀行が売り）の時価は④で計算する。ここでは計算しない")
print(f"  T1〜T4 の合計（①の丸めた値）: {sum(expected.values()):+d}")

# ---------------------------------------------------------------
header("2. 為替予約の約定レート（予約の値段）")
jpy_1y = PAR[0]
yen_dep = SPOT * (1 + jpy_1y)
usd_dep = 1 * (1 + USD_RATE)
f1 = fx_forward(1.0, jpy_1y)
f05 = fx_forward(0.5, JPY_6M)
print(f"今 {SPOT}円を円で1年預けると: {yen_dep:.4f}円（円の1年の金利 {jpy_1y:.2%} と仮定）")
print(f"今 {SPOT}円を1ドルに替えて1年預けると: {usd_dep:.3f}ドル（ドルの金利 {USD_RATE:.1%}）")
print(f"2つが釣り合う1年後の1ドルの値段: {yen_dep:.4f} / {usd_dep:.3f} = {f1:.2f}円")
print(f"同じ考え方で、半年後の1ドルの値段: {SPOT} x (1 + {JPY_6M:.2%} x 0.5) / (1 + {USD_RATE:.1%} x 0.5) = {f05:.2f}円")
print(f"今の為替との差: 1年 {f1 - SPOT:+.2f}円、半年 {f05 - SPOT:+.2f}円（ドルの金利が高いので、予約の値段は円高）")
print("T3（ドル買い、受渡日 2027-12-14）の受渡日に動く金額:")
pay_yen = 32.0 * 149.34
print(f"  銀行が払う円: 3,200万ドル x 149.34円 = {pay_yen:,.2f}")
print(f"  銀行が受け取るドル: 3,200万ドル（今の為替で {32.0 * SPOT:,.0f}、今の1年の予約の値段で {32.0 * f1:,.2f}）")
print(f"  予約の値段で見た差: {32.0 * f1 - pay_yen:+.2f}、割り引くと時価 {t3:+.2f}")
print(f"  B社が倒れ、銀行の円の支払いだけが済んだ場合に失いうる額: ドル {32.0} 百万（今の為替で {32.0 * SPOT:,.0f}）。時価 {t3:+.0f} ではない")
print("T4（ドル売り、受渡日 2027-06-14）の受渡日に動く金額:")
print(f"  銀行が渡すドル: 1,920万ドル（今の為替で {19.2 * SPOT:,.0f}）、受け取る円: 1,920万ドル x 152.05円 = {19.2 * 152.05:,.2f}")

# ---------------------------------------------------------------
header("3. 金利スワップの支払いの予定（T1）")
# 3a. 後決め複利の短い例（仮定の7日間）
print("3a. 後決め複利の短い例（仮定の7日間。金利は仮定。計算の形は一般的な形を単純にしたもの）")
daily = [  # (日付, 曜日, 年率, その金利を使う日数)
    ("2027-01-04", "月", 0.00850, 1),
    ("2027-01-05", "火", 0.00852, 1),
    ("2027-01-06", "水", 0.00855, 1),
    ("2027-01-07", "木", 0.00860, 1),
    ("2027-01-08", "金", 0.00858, 3),   # 金曜の金利を土日にも使う
]
growth, total_days = 1.0, 0
for date, wd, r, n in daily:
    growth *= 1 + r * n / 365
    total_days += n
    print(f"  {date}（{wd}）金利 {r:.3%} を {n}日 使う: 1 + {r:.5f} x {n}/365 を掛ける -> 累積 {growth:.10f}")
comp_rate = (growth - 1) * 365 / total_days
simple_avg = sum(r * n for _, _, r, n in daily) / total_days
print(f"  期間 {total_days}日 の後決め複利の金利: (累積 - 1) x 365 / {total_days} = {comp_rate:.4%}")
print(f"  （単純な日数の加重平均は {simple_avg:.6%}、複利は {comp_rate:.6%}。7日では差はごく小さい）")
print(f"  想定元本 10,000 に対する この7日分の変動の利息: {10_000 * comp_rate * total_days / 365:.4f}")
print("  金利が分かるのは、期間の最後の日の金利が出た後。T1 の1年の期間も、約365日分を同じように掛け合わせる")

# 3b. T1 の残り7回の支払いの予定
print("3b. T1 の残り7回の支払い（変動の側は、仮想の市場から見込んだ値。見込み方は③）")
fixed_amt = 10_000 * 0.01826
weekday_ja = "月火水木金土日"
prev = 1.0
for i in range(7):
    pay = dt.date(2027 + i, 12, 14)
    adj = pay
    while adj.weekday() >= 5:            # Following：土日なら次の営業日（日本の祝日は無視）
        adj += dt.timedelta(days=1)
    fwd = prev / DF[i] - 1
    float_amt = 10_000 * fwd
    net = fixed_amt - float_amt
    note = "" if adj == pay else f" -> 土日なので Following なら {adj}（{weekday_ja[adj.weekday()]}）"
    print(f"  {pay}（{weekday_ja[pay.weekday()]}）{note}: 固定の受け取り {fixed_amt:.1f}、"
          f"変動の支払い（見込み）{float_amt:.1f}（{fwd:.3%}）、"
          f"差額 {abs(net):.1f} を銀行が{'受け取る' if net >= 0 else '払う'}")
    prev = DF[i]
print("  ただし、例の計算では日付をずらさない（単純化）。")
nets = []
prev = 1.0
for i in range(7):
    nets.append(fixed_amt - 10_000 * (prev / DF[i] - 1))
    prev = DF[i]
print(f"  差額の単純な合計 {sum(nets):+.1f}、割引の係数を掛けた合計 {sum(n * d for n, d in zip(nets, DF)):+.1f}（= T1 の時価）")
print(f"  2027-12-14 の支払い: 固定 {fixed_amt:.1f} と変動 {10_000 * (1 / DF[0] - 1):.1f} を別々に払わず、"
      f"差額 {fixed_amt - 10_000 * (1 / DF[0] - 1):.1f} だけを B社が銀行に払う")
t2_fixed = 8_000 * 0.01866
t2_float = 8_000 * (1 / DF[0] - 1)
t1_net = fixed_amt - 10_000 * (1 / DF[0] - 1)
t2_net = t2_float - t2_fixed
print(f"同じ 2027-12-14 の T2（銀行が固定払い 8,000）: 固定の支払い {t2_fixed:.1f}、変動の受け取り（見込み）{t2_float:.1f}、"
      f"差額 {abs(t2_net):.1f} を銀行が払う")
print(f"  取引ごとに差額を払う場合: T1 で B社から {t1_net:.1f} を受け取り、T2 で B社に {abs(t2_net):.1f} を払う（2回の支払い）")
print(f"  取引をまたいで差し引く場合: B社から {t1_net + t2_net:.1f} を1回受け取る")
print("T1 の過去の支払日: 2024-12-14、2025-12-14、2026-12-14（3回済み）。約定日 2023-12-12（開始の2営業日前）")

# ---------------------------------------------------------------
header("4. 為替スワップと通貨スワップ（企業C。B社ではない。すべて仮定）")
usd_amt = 100.0
yen_amt = usd_amt * SPOT
print(f"4a. 為替スワップ（半年）: 1億ドル")
print(f"  今: 企業Cが {yen_amt:,.2f} を払い、{usd_amt:.0f} 百万ドルを受け取る（今の為替 {SPOT}円）")
far = usd_amt * f05
print(f"  半年後: 企業Cが {usd_amt:.0f} 百万ドルを返し、{far:,.2f} を受け取る（半年後の予約の値段 {f05:.2f}円）")
print(f"  円の差 {yen_amt - far:,.2f}: 企業Cが受け取る円は、払った円より少ない。"
      f"ドルを使える代わりに、半年分の2つの通貨の金利の差を払う形")
print(f"    確かめ: 円の元本 x 半年の円の金利 = {yen_amt * JPY_6M * 0.5:.2f}、"
      f"ドルの元本 x 半年のドルの金利 x 予約の値段 = {usd_amt * USD_RATE * 0.5 * f05:.2f}、差 {usd_amt * USD_RATE * 0.5 * f05 - yen_amt * JPY_6M * 0.5:.2f}")
print("  途中の利息の受け払いはない")
print("4b. 通貨スワップ（5年）: 1億ドル、最初と最後の元本の交換は 156.25円、利息はドル 3.6%、円 1.30%（毎年1回、仮定）")
usd_int = usd_amt * USD_RATE
yen_int = yen_amt * 0.0130
print(f"  最初: 企業Cが {yen_amt:,.2f} を払い、{usd_amt:.0f} 百万ドルを受け取る")
print(f"  毎年（5回）: 企業Cがドルの利息 {usd_int:.1f} 百万ドルを払い、円の利息 {yen_int:.3f} を受け取る")
print(f"  最後: 企業Cが {usd_amt:.0f} 百万ドルを返し、{yen_amt:,.2f} を受け取る")
moved = SPOT * 1.10
print(f"  最後の交換の時にドルが10%高い（{moved:.3f}円）場合、銀行から見た損得（割引しない）:")
p_gain = usd_amt * moved - yen_amt
i_gain_last = usd_int * (moved - SPOT)
i_gain_all = 5 * i_gain_last
print(f"    最後の元本の交換: 受け取る 100百万ドルの価値 {usd_amt * moved:,.2f} - 払う円 {yen_amt:,.2f} = {p_gain:+,.2f}")
print(f"    利息の交換では、為替が動かなかった場合に比べた最後の1回の増加分: {usd_int:.1f}百万ドル x {moved - SPOT:.4f}円 = {i_gain_last:+.2f}")
print(f"    利息の交換で、5回すべてがドル10%高だったとしても、増加分は: {i_gain_all:+.2f}")
print(f"    元本の交換の分は、最後の利息の分の {p_gain / i_gain_last:.1f} 倍")

# ---------------------------------------------------------------
header("5. オプション（T5：B社がドルを買う権利を買い、銀行が売る）")
usd_opt, strike, prem_per = 20.0, 150.00, 4.50
prem = usd_opt * prem_per
print(f"2,000万ドル、行使価格 {strike:.2f}円、代金 1ドル {prem_per:.2f}円 x 2,000万ドル = {prem:.1f}（B社が 2026-06-16 に払い済み）")
print(f"今のスポットで {usd_opt * SPOT:,.0f}。代金は割り引かずに足す（単純化）")
print("満期の為替 | B社は使うか | 銀行が受け取る円 - 渡すドルの満期の為替での価値 | 代金を含めた銀行の損益")
for s in [140, 145, 150, 155, 160, 165]:
    exercise = s > strike
    pay = usd_opt * (s - strike) if exercise else 0.0
    pay = pay if pay else 0.0
    pnl = prem - pay
    print(f"  {s}円 | {'使う' if exercise else '使わない'} | {-pay + 0.0:+.1f} | {pnl:+.1f}")
print(f"損益が0になる満期の為替: {strike + prem / usd_opt:.2f}円")
print(f"銀行の得の上限: {prem:.1f}。満期の為替が行使価格を1円上回るごとに、銀行の損は {usd_opt:.0f} ずつ増え、上限はない")
print("代金を受け取った後、権利が使われる前は、銀行が B社に求めるものはない（損の可能性だけが残る）。行使の後は、円を受け取るまで元本のリスクがある")

# ---------------------------------------------------------------
header("6. 先物の毎日の受け払い（仮定の5日間）")
contracts = 10
face_per_contract = 100.0   # 額面1億円 = 100百万円（X1 の取引単位）
prices = [135.00, 135.30, 134.80, 134.60, 135.10, 135.40]  # 価格は仮定（額面100円あたり）
mult = contracts * face_per_contract / 100   # 価格1.00の動きで動く金額（百万円）
print(f"国債の先物を 価格 {prices[0]:.2f} で {contracts}枚 買う（1枚 額面1億円。価格は額面100円あたり。仮定）")
print(f"価格が 0.01 動くと {mult * 0.01:.2f} 百万円 動く")
cum = 0.0
for day in range(1, len(prices)):
    vm = (prices[day] - prices[day - 1]) * mult
    cum += vm
    print(f"  {day}日目: 清算の価格 {prices[day]:.2f}、この日の受け払い {vm:+.1f}、累計 {cum:+.1f}")
fwd_pnl = (prices[-1] - prices[0]) * mult
print(f"毎日の受け払いの合計: {cum:+.1f}")
print(f"同じ価格で結んだ先渡しを、最後の日に一度に決済した損益: ({prices[-1]:.2f} - {prices[0]:.2f}) x {mult:.0f} = {fwd_pnl:+.1f}")
print("合計は同じ。違うのは、お金が動く時期（途中で累計がマイナスになる日は、先に払う）")
print("（毎日の受け払いの利息は無視）")

# ---------------------------------------------------------------
header("7. CSA（担保の受け渡し。閾値、最低の受け渡し額、時価の動きは仮定）")
mtm = sum(expected.values())
print(f"T1〜T4 の時価の合計（銀行から見た値、①の丸めた値）: {mtm:+d}")
print("T5 は時価を④で計算するので含めない。T5 の銀行から見た時価は0以下なので、含めると合計は減る")
print(f"仮に B社が倒れ、T1〜T4 を終了して差額を1つにすると: {mtm:+d}（プラスの取引だけなら {250 + 90}）")
MTA = 10


def delivery(exposure, threshold, held, mta=MTA):
    """B社が渡す額。必要な担保 = max(時価の合計 - 閾値, 0)。差が最低の受け渡し額以上なら渡す。"""
    need = max(exposure - threshold, 0)
    diff = need - held
    return need, diff, (diff if diff >= mta else 0)


path = [("1日目（今日）", 120), ("2日目", 128), ("3日目", 135)]
for th in (0, 100):
    print(f"閾値 {th}、最低の受け渡し額 {MTA}:")
    held = 0
    for label, exp in path:
        need, diff, move = delivery(exp, th, held)
        held += move
        print(f"  {label}: 時価の合計 {exp}、必要な担保 {need}、不足 {diff}、"
              f"B社が渡す {move}、銀行が持つ担保 {held}")
print("（担保の利息、端数の丸め、争いの解決、評価の時刻は⑩⑪で扱う）")

# ---------------------------------------------------------------
header("8. 取引の一生の出来事と記録（仮定の出来事。識別子は説明用の仮のもの）")
events = [
    ("一部の解約", "T1 想定元本 10,000（識別子 UTI-T1）",
     "T1 想定元本 6,000。解約した 4,000 の分の清算の金額を受け払い",
     "元の識別子のまま減らすか、新しく付けるかは資料で未確認"),
    ("ノベーション（T2 を銀行Dへ移す）", "銀行A と B社の T2 8,000（UTI-T2）",
     "銀行A の T2 は終了（終了の理由：ノベーション）。銀行D と B社の新しい取引 8,000（UTI-N1）",
     "UTI-N1 の前の取引 = UTI-T2（1対1）"),
    ("清算（銀行A と業者E の7年の固定払い 6,571 を清算機関へ）", "銀行A と業者E の H1 6,571（UTI-H1）",
     "H1 は消える。清算機関と銀行A の C1 6,571、清算機関と業者E の C2 6,571",
     "C1、C2 の前の取引 = UTI-H1（1対多）"),
    ("圧縮（清算した取引3本を1本に。固定金利、指標、支払日、満期は同じと仮定）", "C1 固定払い 6,571、C3 固定受け 2,000、C4 固定払い 1,500",
     f"3本を終了し、差し引きの固定払い {6_571 - 2_000 + 1_500:,} を新しい取引1本（C5）にする",
     "多対1なので、前の取引の欄は使わない"),
]
for name, before, after, link in events:
    print(f"  {name}")
    print(f"    前: {before}")
    print(f"    後: {after}")
    print(f"    つなぎ: {link}")
partial_value = t1 * 4_000 / 10_000
print(f"参考: 評価日に T1 の 4,000 を解約したとすると、解約する分の時価は {partial_value:+.1f}（仮想の市場で。実際の清算の金額は交渉と契約による）")

# ---------------------------------------------------------------
header("9. 演習の数値")
held = 135
for exp in (118, 130):
    excess = held - max(exp, 0)
    ret = excess if excess >= MTA else 0
    print(f"練習3: 銀行が持つ担保 {held}、時価の合計 {exp}（閾値0）: 多すぎる分 {excess}、銀行が返す {ret}")
s_exp = 152
pay = usd_opt * max(s_exp - strike, 0)
print(f"練習5: 満期の為替 {s_exp}円: B社は{'使う' if s_exp > strike else '使わない'}、"
      f"銀行の支払い {pay:.1f}、代金を含めた銀行の損益 {prem - pay:+.1f}")
