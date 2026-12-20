"""③「金利カーブと割引」の数値例。標準ライブラリだけ。乱数なし。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円（ドルは百万ドル）。

市場の値はすべて仮想のもので、実際の市場の値ではない（②と同じ）。
単純化（②と同じ）:
- 利息の期間は1年ちょうど。1年、2年…の点は、ちょうど 1、2…年の位置に置く。
- 補間の例でだけ、ずれた日数を 365 で割って年に直す（実際の日数 / 365。Act/365）。
- 「仮定」と書いた数字は、説明のために置いたもの。
"""

import datetime as dt
import math

# ---------------------------------------------------------------
# 仮想の市場（評価日 2026-12-14。②と同じ）
# ---------------------------------------------------------------
VAL_DATE = dt.date(2026, 12, 14)
PAR = [0.0090, 0.0100, 0.0110, 0.0120, 0.0130,
       0.0138, 0.0145, 0.0152, 0.0158, 0.0165]   # 1〜10年の釣り合う固定金利（毎年1回払い）
SPOT = 156.25          # 1ドルの円の値段
USD_RATE = 0.036       # ドルの金利（単利、期間によらない）
JPY_6M = 0.0085        # 円の半年の金利（単利）

# ②の数値（変えてはいけない値。一致を確かめる）
CH2_DF = [0.991080, 0.980286, 0.967671, 0.953292, 0.937216,
          0.920647, 0.903521, 0.885405, 0.867180, 0.847315]
CH2_T = {"T1": 250.18, "T2": -180.10, "T3": 90.00, "T4": -39.95}
CH2_FWD_PRICE_1Y = 152.18
CH2_T1_FLOAT = [90.0, 110.1, 130.4, 150.8, 171.5, 180.0, 189.5]


def header(title):
    print()
    print(f"==== {title} ====")


def check(label, value, expected, fmt):
    ok = format(value, fmt) == format(expected, fmt)
    print(f"  確認: {label} {format(value, fmt)}、②の値 {format(expected, fmt)} -> {'一致' if ok else '不一致'}")
    return ok


# ---------------------------------------------------------------
# カーブ（ブートストラップ）
# ---------------------------------------------------------------
def bootstrap(par):
    """毎年1回払いのパーレートから、1年、2年…の割引の係数を順に決める。
    n年の係数 = (1 - パーレート x それまでの係数の合計) / (1 + パーレート)"""
    dfs, annuity = [], 0.0
    for s in par:
        d = (1 - s * annuity) / (1 + s)
        dfs.append(d)
        annuity += d
    return dfs


DF = bootstrap(PAR)
TIMES = [float(i) for i in range(1, 11)]


def zero_cont(d, t):
    return -math.log(d) / t


def zero_annual(d, t):
    return d ** (-1 / t) - 1


def zero_simple(d, t):
    return (1 / d - 1) / t


def zero_semi(d, t):
    return 2 * (d ** (-1 / (2 * t)) - 1)


def df_interp(t, method, dfs=DF, times=TIMES):
    """割引の係数の補間。点は (0, 1)、(1, D1)、(2, D2)… 。
    method = 'zero'  : ゼロレート（連続複利）を直線でつなぐ
    method = 'logdf' : 割引の係数の対数を直線でつなぐ"""
    pts_t = [0.0] + list(times)
    pts_d = [1.0] + list(dfs)
    if t <= 0:
        return 1.0
    for i in range(1, len(pts_t)):
        if t <= pts_t[i]:
            t0, t1 = pts_t[i - 1], pts_t[i]
            d0, d1 = pts_d[i - 1], pts_d[i]
            w = (t - t0) / (t1 - t0)
            if method == "logdf" or t0 == 0.0:
                # 0年と1年の間はどちらの方法も「係数の対数の直線」とする（0年のゼロレートがないため）
                return math.exp((1 - w) * math.log(d0) + w * math.log(d1))
            z0, z1 = zero_cont(d0, t0), zero_cont(d1, t1)
            z = (1 - w) * z0 + w * z1
            return math.exp(-z * t)
    raise ValueError("10年より先は扱わない")


print("③「金利カーブと割引」数値例の出力（単位は断りがなければ百万円、ドルは百万ドル）")
print("市場の値はすべて仮想のもの（②と同じ）。評価日 2026-12-14（月）")

# ---------------------------------------------------------------
header("1. 割引の係数とゼロレート")
d1 = 1 / (1 + PAR[0])
print(f"1年の円の金利 {PAR[0]:.2%}（単利）から、1年の割引の係数 = 1 / (1 + {PAR[0]:.3f}) = {d1:.6f}")
print(f"  確かめ: 今 {d1:.6f} を {PAR[0]:.2%} で1年預けると {d1 * (1 + PAR[0]):.6f}")
for i in (0, 6):
    t = TIMES[i]
    d = DF[i]
    print(f"{int(t)}年の割引の係数 {d:.6f} を、いろいろな表し方の金利（ゼロレート）で言い表すと:")
    print(f"  単利       {zero_simple(d, t):.4%}   （1 / (1 + 金利 x {int(t)}) = 係数）")
    print(f"  1年複利    {zero_annual(d, t):.4%}   （1 / (1 + 金利)^{int(t)} = 係数）")
    print(f"  半年複利   {zero_semi(d, t):.4%}   （1 / (1 + 金利/2)^{2 * int(t)} = 係数）")
    print(f"  連続複利   {zero_cont(d, t):.4%}   （exp(-金利 x {int(t)}) = 係数）")
print("T1 の1年後の差額 92.6 の今の値（例）: "
      f"{92.6:.1f} x {DF[0]:.6f} = {92.6 * DF[0]:.2f}")
# T3
f1 = SPOT * (1 + PAR[0]) / (1 + USD_RATE)
pay_yen = 32.0 * 149.34
recv_yen_fwd = 32.0 * f1
t3 = (recv_yen_fwd - pay_yen) * DF[0]
print("T3（ドル買い 3,200万ドル、約定レート 149.34円、受渡日 2027-12-14）の時価の出し方:")
print(f"  1年後の予約の値段 {SPOT} x (1 + {PAR[0]:.2%}) / (1 + {USD_RATE:.1%}) = {f1:.2f}円（丸める前 {f1:.4f}円）")
print(f"  受け取るドルを予約の値段で円にした額 {recv_yen_fwd:,.2f}、払う円 {pay_yen:,.2f}、差 {recv_yen_fwd - pay_yen:+.2f}")
print(f"  差に1年の割引の係数を掛ける: {recv_yen_fwd - pay_yen:+.2f} x {DF[0]:.6f} = {t3:+.2f}")
usd_pv_yen = 32.0 / (1 + USD_RATE) * SPOT
print(f"  受け取るドルの今の値（円）: 予約の値段で円にして円で割り引く {recv_yen_fwd * DF[0]:,.2f}、"
      f"ドルの金利で割り引いて今の為替で円にする {usd_pv_yen:,.2f}（同じ）")
print(f"  払う円の今の値 {pay_yen * DF[0]:,.2f}")
check("T3 の時価", t3, CH2_T["T3"], "+.2f")

# ---------------------------------------------------------------
header("2. ブートストラップ（スワップの金利から割引の係数を順に決める）")
print(f"1年: 期間1年の釣り合うスワップは、1年後に固定 {PAR[0]:.2%} と元本1 を受け取ると考えて、"
      f"(1 + {PAR[0]:.3f}) x D1 = 1 -> D1 = {DF[0]:.6f}")
s2 = PAR[1]
print("2年: 釣り合う固定金利 1.00% のスワップで、固定の側の今の値 + 最後の元本1 の今の値 = 1")
print(f"  1年後の固定 {s2:.3f} x D1 + 2年後の (1 + {s2:.3f}) x D2 = 1")
print(f"  {s2:.3f} x {DF[0]:.6f} = {s2 * DF[0]:.6f}")
print(f"  (1 + {s2:.3f}) x D2 = 1 - {s2 * DF[0]:.6f} = {1 - s2 * DF[0]:.6f}")
print(f"  D2 = {1 - s2 * DF[0]:.6f} / {1 + s2:.2f} = {DF[1]:.6f}")
print("n年: Dn = (1 - パーレート x (D1 + ... + D(n-1))) / (1 + パーレート)")
print("年 | パーレート | 割引の係数 | ゼロレート（1年複利） | ゼロレート（連続複利） | 係数の合計")
ann = 0.0
for i, (s, d) in enumerate(zip(PAR, DF)):
    ann += d
    t = TIMES[i]
    print(f"  {int(t):2d} | {s:.2%} | {d:.6f} | {zero_annual(d, t):.4%} | {zero_cont(d, t):.4%} | {ann:.4f}")
all_ok = all(format(a, ".6f") == format(b, ".6f") for a, b in zip(DF, CH2_DF))
print(f"  確認: 10年分の割引の係数が②の値（1年 0.991080 … 10年 0.847315）と {'すべて一致' if all_ok else '不一致あり'}")
print("  確かめ: 作った係数で各年のパーレートを計算し直すと（1 - Dn）/（係数の合計）:")
ann = 0.0
back = []
for i, d in enumerate(DF):
    ann += d
    back.append((1 - d) / ann)
print("   " + "、".join(f"{i + 1}年 {r:.4%}" for i, r in enumerate(back)))

# ---------------------------------------------------------------
header("3. T1 と T2 の時価（固定の側と変動の側を別々に）")
ann7 = sum(DF[:7])
t1_fixed = 10_000 * 0.01826 * ann7
t1_float = 10_000 * (1 - DF[6])
t1 = t1_fixed - t1_float
print("T1（銀行が固定 1.826% を受け取り、変動を払う。想定元本 10,000、残り7年）")
print(f"  固定の側の今の値: 10,000 x 1.826% x 係数の合計(1〜7年) {ann7:.4f} = 182.6 x {ann7:.4f} = {t1_fixed:,.2f}")
print(f"  変動の側の今の値: 10,000 x (1 - 7年の係数 {DF[6]:.6f}) = {t1_float:,.2f}")
print(f"  時価 = {t1_fixed:,.2f} - {t1_float:,.2f} = {t1:+.2f}")
t1_ch2 = 10_000 * (0.01826 - PAR[6]) * ann7
print(f"  ②の式: 10,000 x (1.826% - 7年のパーレート {PAR[6]:.2%}) x {ann7:.4f} = {t1_ch2:+.2f}")
print(f"  （7年のパーレート x 係数の合計 = {PAR[6] * ann7:.6f}、1 - 7年の係数 = {1 - DF[6]:.6f}。同じなので2つの式は一致する）")
check("T1 の時価", t1, CH2_T["T1"], "+.2f")
ann3 = sum(DF[:3])
t2_fixed = 8_000 * 0.01866 * ann3
t2_float = 8_000 * (1 - DF[2])
t2 = t2_float - t2_fixed
print("T2（銀行が固定 1.866% を払い、変動を受け取る。想定元本 8,000、残り3年）")
print(f"  固定の側の今の値: 8,000 x 1.866% x 係数の合計(1〜3年) {ann3:.4f} = {t2_fixed:,.2f}")
print(f"  変動の側の今の値: 8,000 x (1 - 3年の係数 {DF[2]:.6f}) = {t2_float:,.2f}")
print(f"  時価 = {t2_float:,.2f} - {t2_fixed:,.2f} = {t2:+.2f}")
print(f"  ②の式: -8,000 x (1.866% - {PAR[2]:.2%}) x {ann3:.4f} = {-8_000 * (0.01866 - PAR[2]) * ann3:+.2f}")
check("T2 の時価", t2, CH2_T["T2"], "+.2f")
# T4（②と同じ式。半年の円の金利 0.85% を使う）
f05 = SPOT * (1 + JPY_6M * 0.5) / (1 + USD_RATE * 0.5)
d05_6m = 1 / (1 + JPY_6M * 0.5)
t4 = -19.2 * (f05 - 152.05) * d05_6m
print(f"T4（ドル売り 1,920万ドル、152.05円、半年後）: 半年の予約の値段 {f05:.2f}円（丸める前 {f05:.4f}円）、1ドルあたりの差 {152.05 - f05:+.2f}円、半年の円の係数 {d05_6m:.6f}、時価 -19.2 x ({f05:.4f} - 152.05) x {d05_6m:.6f} = {t4:+.2f}")
check("T4 の時価", t4, CH2_T["T4"], "+.2f")

# ---------------------------------------------------------------
header("4. フォワードレート（今決まる、将来の1年の金利）")
print("年目 | 期間 | 係数の比から | ゼロレート（1年複利）から | 連続複利のフォワード | T1 の変動の見込み（10,000 x フォワード）")
prev_d, prev_t = 1.0, 0.0
fwds = []
for i in range(7):
    d, t = DF[i], TIMES[i]
    f_df = prev_d / d - 1
    z_now, z_prev = zero_annual(d, t), (zero_annual(prev_d, prev_t) if prev_t > 0 else 0.0)
    f_z = (1 + z_now) ** t / (1 + z_prev) ** prev_t - 1
    f_c = (zero_cont(d, t) * t - (zero_cont(prev_d, prev_t) * prev_t if prev_t > 0 else 0.0))
    fwds.append(f_df)
    print(f"  {i + 1} | {2026 + i}-12-14〜{2027 + i}-12-14 | {f_df:.4%} | {f_z:.4%} | {f_c:.4%} | {10_000 * f_df:.1f}")
    prev_d, prev_t = d, t
proj = [round(10_000 * f, 1) for f in fwds]
ok = proj == CH2_T1_FLOAT
print(f"  確認: T1 の変動の見込み {proj} と②の値 {CH2_T1_FLOAT} -> {'一致' if ok else '不一致'}")
print("2年目の式（係数から）: D1 / D2 - 1 = "
      f"{DF[0]:.6f} / {DF[1]:.6f} - 1 = {DF[0] / DF[1] - 1:.4%}")
z1a, z2a = zero_annual(DF[0], 1), zero_annual(DF[1], 2)
print(f"2年目の式（ゼロレートから）: (1 + {z2a:.4%})^2 / (1 + {z1a:.4%}) - 1 = {(1 + z2a) ** 2 / (1 + z1a) - 1:.4%}")
# 今固定できることの例
print("2年目の金利を今固定する組み合わせ（例。割引債を売り買いできると仮定）:")
pay1 = 100.0
pv = pay1 * DF[0]
recv2 = pv / DF[1]
print(f"  1年後に {pay1:.0f} を払う約束で今 {pv:.4f} を借り（1年の割引債を売る）、")
print(f"  その {pv:.4f} で2年後に受け取る割引債を買うと、2年後に {recv2:.4f} を受け取る")
print(f"  -> 1年後に {pay1:.0f} 払い、2年後に {recv2:.2f} 受け取る。1年後から2年後の金利 {recv2 / pay1 - 1:.4%} が今決まる")
print(f"  （2年後に受け取る額 = 今払う {pv:.4f} / 2年の係数 {DF[1]:.6f} = {recv2:.4f}。借りる額 = 100 x 1年の係数 {DF[0]:.6f} = {pv:.4f}）")

# ---------------------------------------------------------------
header("5. 間の日付：補間（2つの方法）")
print("方法A: ゼロレート（連続複利）を直線でつなぐ。方法B: 割引の係数の対数を直線でつなぐ")
print("1年、2年…の点はちょうど 1、2…年に置き、ずれた日数を 365 で割る（Act/365）。0〜1年は両方とも方法B")
# (a) T1 の支払日のずれ
print("(a) T1 の支払日を営業日の調整（Following）でずらす")
shift = [(4, dt.date(2030, 12, 14), dt.date(2030, 12, 16)),
         (5, dt.date(2031, 12, 14), dt.date(2031, 12, 15))]
d_shift = {"zero": list(DF[:7]), "logdf": list(DF[:7])}
for n, orig, adj in shift:
    days = (adj - orig).days
    t = n + days / 365
    da, db = df_interp(t, "zero"), df_interp(t, "logdf")
    d_shift["zero"][n - 1] = da
    d_shift["logdf"][n - 1] = db
    print(f"  {orig}（{'土' if orig.weekday() == 5 else '日'}）-> {adj}（+{days}日、{t:.5f}年）: "
          f"ずらさない係数 {DF[n - 1]:.7f}、方法A {da:.7f}、方法B {db:.7f}、A - B {da - db:+.2e}")
fixed_amt = 10_000 * 0.01826
for m, label in (("zero", "方法A"), ("logdf", "方法B")):
    fx = fixed_amt * sum(d_shift[m])
    fl = 10_000 * (1 - DF[6])
    v = fx - fl
    print(f"  T1 の時価（{label}）: 固定の側 {fx:,.4f}、変動の側 {fl:,.4f}（変わらない）、時価 {v:+.4f}、"
          f"ずらさない場合との差 {v - t1:+.4f}")
va = fixed_amt * sum(d_shift["zero"]) - 10_000 * (1 - DF[6])
vb = fixed_amt * sum(d_shift["logdf"]) - 10_000 * (1 - DF[6])
print(f"  方法A と方法B の時価の差: {va - vb:+.6f}")
print("  支払日ごとの T1 の時価の変化（固定の受け取り 182.6 x 係数の変化）:")
for n, orig, adj in shift:
    ca = fixed_amt * (d_shift["zero"][n - 1] - DF[n - 1])
    cb = fixed_amt * (d_shift["logdf"][n - 1] - DF[n - 1])
    print(f"    {adj}: 方法A 182.6 x ({d_shift['zero'][n - 1]:.7f} - {DF[n - 1]:.7f}) = {ca:+.4f}、"
          f"方法B 182.6 x ({d_shift['logdf'][n - 1]:.7f} - {DF[n - 1]:.7f}) = {cb:+.4f}")
print("  変動の側が変わらない理由: 4年目の期間の終わりと5年目の期間の始まりが、同じ日（2030-12-16）にずれる。")
print("  預け直しの考え方（2節）では、変動の利息の列 + 最後の1 = 今の1 のまま")
print("  参考（日数の数え方を当てはめた場合。期間の終わりもずらすと仮定。資料では確認していない）:")
for start, end in ((dt.date(2029, 12, 14), dt.date(2030, 12, 16)),
                   (dt.date(2030, 12, 16), dt.date(2031, 12, 15)),
                   (dt.date(2031, 12, 15), dt.date(2032, 12, 14))):
    days = (end - start).days
    print(f"    {start}〜{end}: {days}日、固定の受け取り 10,000 x 1.826% x {days}/365 = {10_000 * 0.01826 * days / 365:.2f}")
# (b) 1.5年後の為替予約
print("(b) 仮定の新しい取引: 受渡日が1.5年後の為替予約（ドル買い 1,000万ドル、約定レート 150.00円。仮定）")
t = 1.5
d_usd = 1 / (1 + USD_RATE * t)
for m, label in (("zero", "方法A"), ("logdf", "方法B")):
    dj = df_interp(t, m)
    fwd = SPOT * d_usd / dj
    val = 10.0 * (fwd - 150.00) * dj
    print(f"  {label}: 1.5年の円の係数 {dj:.6f}（ゼロレート 連続複利 {zero_cont(dj, t):.4%}）、"
          f"予約の値段 {fwd:.4f}円、時価 {val:+.3f}")
dja, djb = df_interp(t, "zero"), df_interp(t, "logdf")
fa, fb = SPOT * d_usd / dja, SPOT * d_usd / djb
print(f"  予約の値段の差（A - B）: {fa - fb:+.4f}円。1,000万ドルなら受渡日の時点の評価で {10.0 * (fa - fb):+.3f}、今の時価で {10.0 * (fb - 150.00) * djb - 10.0 * (fa - 150.00) * dja:+.3f}（B - A）。契約で払う円は 1,500 のまま")
print(f"  （ドルの係数 1 / (1 + 3.6% x 1.5) = {d_usd:.6f}。予約の値段 = 今の為替 x ドルの係数 / 円の係数）")
# (c) 1日ごとのフォワードレート
print("(c) 1日ごとのフォワードレート（その日から翌日までの金利を年率にしたもの。連続複利）")
print("  年 | 方法A | 方法B")
for t0 in (1.0, 1.25, 1.5, 1.75, 2.0 - 1 / 365, 2.0, 2.25, 2.5, 2.75, 3.0 - 1 / 365):
    dt_ = 1 / 365
    fa_ = math.log(df_interp(t0, "zero") / df_interp(t0 + dt_, "zero")) / dt_
    fb_ = math.log(df_interp(t0, "logdf") / df_interp(t0 + dt_, "logdf")) / dt_
    print(f"  {t0:.3f} | {fa_:.4%} | {fb_:.4%}")
print("  参考: 4〜7年（パーレートの上がり方が5年で変わる所）")
for t0 in (4.0, 4.5, 5.0 - 1 / 365, 5.0, 5.5, 6.0 - 1 / 365, 6.0, 6.5, 7.0 - 1 / 365):
    dt_ = 1 / 365
    fa_ = math.log(df_interp(t0, "zero") / df_interp(t0 + dt_, "zero")) / dt_
    fb_ = math.log(df_interp(t0, "logdf") / df_interp(t0 + dt_, "logdf")) / dt_
    print(f"  {t0:.3f} | {fa_:.4%} | {fb_:.4%}")
# (d) T4 を、半年の値なしで補間した場合
print("(d) T4（半年後のドル売り）: ②は円の半年の金利 0.85% を別に仮定した。半年の値がなく、0年（係数1）と1年の間を補間すると")
d05_i = df_interp(0.5, "logdf")
f05_i = SPOT * (1 / (1 + USD_RATE * 0.5)) / d05_i
t4_i = -19.2 * (f05_i - 152.05) * d05_i
print(f"  半年の円の係数: 0.85% から {d05_6m:.6f}、補間で {d05_i:.6f}（単利にすると {zero_simple(d05_i, 0.5):.3%}）")
print(f"  半年の予約の値段: {f05:.3f}円 -> {f05_i:.3f}円、T4 の時価: {t4:+.2f} -> {t4_i:+.2f}（差 {t4_i - t4:+.2f}）")

# ---------------------------------------------------------------
header("6. 債券（仮定の債券と、実在の国債の入札結果）")
cpn, face, n = 1.5, 100.0, 5
cfs = [cpn] * (n - 1) + [cpn + face]
price = sum(c * d for c, d in zip(cfs, DF[:n]))
print(f"仮定の債券: 残り5年、利率 {cpn}%、毎年1回払い、額面 {face:.0f}。TONA のカーブの割引の係数で値付け（例のため）")
for i, (c, d) in enumerate(zip(cfs, DF[:n])):
    print(f"  {i + 1}年後 受け取り {c:.1f} x 係数 {d:.6f} = {c * d:.4f}")
print(f"  値段 = {price:.4f}")


def price_from_yield(y):
    return sum(c / (1 + y) ** (i + 1) for i, c in enumerate(cfs))


lo, hi = 0.0, 0.1
for _ in range(200):
    mid = (lo + hi) / 2
    if price_from_yield(mid) > price:
        lo = mid
    else:
        hi = mid
y_comp = (lo + hi) / 2
y_simple = (cpn + (face - price) / n) / price
print(f"  1年複利の利回り（すべての受け取りを同じ1つの金利で割り引いて値段 {price:.4f} になる金利）: {y_comp:.4%}")
print(f"  単利の利回り（(年の利息 + (100 - 値段) / 残りの年数) / 値段）: ({cpn} + ({face:.0f} - {price:.4f}) / {n}) / {price:.4f} = {y_simple:.4%}")
print(f"  2つの差: {(y_comp - y_simple) * 1e4:.2f} ベーシス・ポイント（1ベーシス・ポイント = 0.01%）")
print(f"  参考: 5年のパーレート {PAR[4]:.2%}。利率 {cpn}% の債券は、額面より高い値段になる")
# G1
issue, mat = dt.date(2025, 9, 3), dt.date(2035, 6, 20)
days = (mat - issue).days
yrs = days / 365
g_price, g_cpn = 99.05, 1.5
g_y = (g_cpn + (100 - g_price) / yrs) / g_price
print("実在の国債: 10年利付国債（第379回）の入札結果（財務省、2025-09-02）")
print(f"  表面利率 {g_cpn}%、発行日 {issue}、償還期限 {mat}、募入平均価格 {g_price}円、公表の募入平均利回り 1.612%")
print(f"  残りの年数: {days}日 / 365 = {yrs:.4f}年")
print(f"  単利の式: ({g_cpn} + (100 - {g_price}) / {yrs:.4f}) / {g_price} = {g_y:.4%} -> 小数第3位で {g_y * 100:.3f}%")
print(f"  確認: 公表値 1.612% と {'一致' if f'{g_y * 100:.3f}' == '1.612' else '不一致'}")
g_y2 = (g_cpn + (100 - g_price) / 10) / g_price
print(f"  （比べ: 残りを10年とすると {g_y2:.4%}。残りの年数の数え方で、小数第3位が変わる）")

# ---------------------------------------------------------------
header("7. フォールバック（仮定の、円 LIBOR 6か月をもとにした古い取引）")
tona_comp = 0.0085
sa = 0.0005809
fb_rate = tona_comp + sa
notional = 1_000.0
print(f"ある6か月の TONA の後決め複利（仮定）: {tona_comp:.2%}")
print(f"円 LIBOR 6か月のスプレッド調整: {sa:.5%}（2021-03-05 に固まった値。360日ベース）")
print(f"切り替え後の金利: {tona_comp:.2%} + {sa:.5%} = {fb_rate:.5%}")
print(f"想定元本 {notional:,.0f}（仮定）、期間 0.5年（単純化）の利息: {notional * fb_rate * 0.5:.5f}"
      f"（スプレッド調整がなければ {notional * tona_comp * 0.5:.5f}、差 {notional * sa * 0.5:.5f}）")
sa365_bp = round(sa * 1e4 * 365 / 360, 3)
print(f"参考: 日本証券クリアリング機構の方法（365日ベースに直し、ベーシス・ポイントで小数第3位に丸める）: "
      f"{sa * 1e4:.3f} x 365 / 360 = {sa * 1e4 * 365 / 360:.5f} -> {sa365_bp:.3f} ベーシス・ポイント = {sa365_bp / 100:.5f}%")

# ---------------------------------------------------------------
header("8. 割り引くカーブだけを変えたとき（T1）")
bump = 0.0015
nets = [fixed_amt - 10_000 * f for f in fwds]
base = sum(c * d for c, d in zip(nets, DF[:7]))
d_bumped = [d * math.exp(-bump * t) for d, t in zip(DF[:7], TIMES[:7])]
disc_only = sum(c * d for c, d in zip(nets, d_bumped))
print(f"仮定: 割り引く金利だけを、TONA のカーブのゼロレート（連続複利）より一律 {bump:.2%} 高くする。見込み（変動の額）は TONA のまま")
print("年 | 差額（見込み） | TONA の係数 | 高くした係数")
for i in range(7):
    print(f"  {i + 1} | {nets[i]:+.1f} | {DF[i]:.6f} | {d_bumped[i]:.6f}")
print(f"T1 の時価: TONA で割り引く {base:+.2f}、高くした金利で割り引く {disc_only:+.2f}、差 {disc_only - base:+.2f}")
# 比べ: 見込みも割引も高くしたカーブ
proj_b, prev = [], 1.0
for d in d_bumped:
    proj_b.append(prev / d - 1)
    prev = d
both = sum((fixed_amt - 10_000 * f) * d for f, d in zip(proj_b, d_bumped))
print(f"比べ: 見込みも割引も、高くしたカーブ1本で計算すると T1 の時価 {both:+.2f}（差 {both - base:+.2f}）")
print(f"  （差額の合計（割り引く前）{sum(nets):+.1f}。差額が小さいので、割引だけの違いの影響は小さい）")
t3_b = (recv_yen_fwd - pay_yen) * DF[0] * math.exp(-bump * 1)
print(f"参考: T3 を同じく高くした金利で割り引くと {t3_b:+.2f}（差 {t3_b - t3:+.2f}）")

# ---------------------------------------------------------------
header("9. 指標の違いのベーシス（仮定の、TIBOR 6か月をもとにした5年のスワップ。半年ごとの決定と支払いは省く）")
basis_tenor = 0.0015
n = 5
ann5 = sum(DF[:n])
tona_fwd5 = fwds[:5] if len(fwds) >= 5 else None
tibor_fwd = [f + basis_tenor for f in tona_fwd5]
par_two = sum(f * d for f, d in zip(tibor_fwd, DF[:n])) / ann5
par_one = sum(f * d for f, d in zip(tona_fwd5, DF[:n])) / ann5
print("仮定: 変動も年1回払い（例を簡単にするため。実際の TIBOR 6か月は半年ごと）。")
print(f"仮定: TIBOR の見込み = TONA のフォワードレート + {basis_tenor:.2%}（すべての年で同じ）。割引は TONA のカーブ")
print("年 | TONA のフォワード | TIBOR の見込み | TONA の係数")
for i in range(n):
    print(f"  {i + 1} | {tona_fwd5[i]:.4%} | {tibor_fwd[i]:.4%} | {DF[i]:.6f}")
print(f"2本のカーブ（TIBOR で見込み、TONA で割り引く）の釣り合う固定金利: {par_two:.4%}")
print(f"ベーシスを無視（TONA のカーブ1本で見込みも割引も）: {par_one:.4%}（= 5年のパーレート {PAR[4]:.2%}）")
print(f"差: {(par_two - par_one) * 1e4:.2f} ベーシス・ポイント")
nom = 10_000
print(f"想定元本 {nom:,}（仮定）で、固定 {par_two:.2%} を受け取るスワップを、ベーシスを無視して評価すると"
      f" 時価 {nom * (par_two - par_one) * ann5:+.2f}（本当は0）")
print(f"  = {nom:,} x {(par_two - par_one):.4%} x 係数の合計(1〜5年) {ann5:.4f}")

# ---------------------------------------------------------------
header("10. 通貨間のベーシス（②の1.2節の釣り合いに、円の側のベーシスを入れる）")
b = -0.0030
f_b = SPOT * (1 + (PAR[0] + b) * 1) / (1 + USD_RATE * 1)
t3_basis = 32.0 * (f_b - 149.34) * DF[0]
print(f"仮定: ベーシス {b:.2%} を円の金利の側に足す。予約の値段 = 今の為替 x (1 + (円の金利 + ベーシス) x 年数) / (1 + ドルの金利 x 年数)")
print(f"1年後の予約の値段: {SPOT} x (1 + ({PAR[0]:.2%} {b:+.2%})) / (1 + {USD_RATE:.1%}) = {f_b:.2f}円"
      f"（ベーシスなし {f1:.2f}円、差 {f_b - f1:+.2f}円）")
print(f"T3 の時価（円の TONA で割り引く）: 32.0 x ({f_b:.4f} - 149.34) x {DF[0]:.6f} = {t3_basis:+.2f}"
      f"（ベーシスなし {t3:+.2f}、差 {t3_basis - t3:+.2f}）")
implied_usd = SPOT * (1 + PAR[0]) / f_b - 1
print(f"この予約の値段から逆算した、為替スワップでドルを借りる金利: 156.25 x (1 + {PAR[0]:.2%}) / {f_b:.4f} - 1 = {implied_usd:.4%}"
      f"（直接借りるドルの金利 {USD_RATE:.2%} より高い）")

# ---------------------------------------------------------------
header("11. 演習の数値")
par_alt = list(PAR)
par_alt[6] = PAR[6] + 0.0001
df_alt = bootstrap(par_alt)
t1_alt = 10_000 * 0.01826 * sum(df_alt[:7]) - 10_000 * (1 - df_alt[6])
print(f"練習1: 7年のパーレートだけが 0.01% 高い 1.46% だった場合、T1 の時価 {t1_alt:+.2f}（差 {t1_alt - t1:+.2f}）")
print(f"練習3: 4年目（2029-12-14〜2030-12-14）のフォワードレート D3 / D4 - 1 = {DF[2]:.6f} / {DF[3]:.6f} - 1 = "
      f"{DF[2] / DF[3] - 1:.4%}、T1 の変動の見込み {10_000 * (DF[2] / DF[3] - 1):.1f}")
r3, r4 = round(DF[2], 6), round(DF[3], 6)
print(f"  表示した係数で計算すると {r3:.6f} / {r4:.6f} - 1 = {r3 / r4 - 1:.4%}、見込み {10_000 * (r3 / r4 - 1):.1f}")
sa3 = 0.0000835
print(f"練習4: 円 LIBOR 3か月の取引、TONA の後決め複利 {tona_comp:.2%}（仮定）: {tona_comp:.2%} + {sa3:.5%} = {tona_comp + sa3:.5%}")
