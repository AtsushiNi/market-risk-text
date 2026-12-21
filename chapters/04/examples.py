"""④「オプションとボラティリティ」の数値例。標準ライブラリだけ（math、statistics、random）。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円（ドルは百万ドル）。1ドルあたりの値段は円。

市場の値はすべて仮想のもので、実際の市場の値ではない（②③と同じ。ボラティリティもこの章で置いた仮想の値）。
乱数を使うのは数値例9だけ。random.Random(種) で種を固定する。
単純化（BRIEF.md の「単純化」）:
- T5 のボラティリティに使う期間は、評価日から満期の日まで（2026-12-14 -> 2027-12-10、361日 / 365）。
- 割引とフォワードは、受渡日（ちょうど1年後、2027-12-14）で②③の値を使う。
- FX のスマイルの換算は、ATM の行使価格をフォワードと等しく置き、デルタはフォワードのデルタ（代金を含めない）で計算する。
- 1年のスマイル（リスク・リバーサルとバタフライ）を、T5 の満期（4日短い）にもそのまま使う。
- 「仮定」と書いた数字は、説明のために置いたもの。
"""

import math
import random
from statistics import NormalDist

ND = NormalDist()
N = ND.cdf          # 標準正規分布の累積分布
n_pdf = ND.pdf      # 標準正規分布の密度

# ---------------------------------------------------------------
# 仮想の市場（評価日 2026-12-14。②③と同じ）
# ---------------------------------------------------------------
PAR = [0.0090, 0.0100, 0.0110, 0.0120, 0.0130,
       0.0138, 0.0145, 0.0152, 0.0158, 0.0165]   # 円の金利スワップ（TONA）1〜10年の釣り合う固定金利
SPOT = 156.25          # ドル円の今の為替
USD_RATE = 0.036       # ドルの金利（単利、期間によらない）

# ②③の数値（変えてはいけない値。一致を確かめる）
CH3_DF = [0.991080, 0.980286, 0.967671, 0.953292, 0.937216, 0.920647]
CH3_FWD = [0.009000, 0.011011, 0.013037, 0.015083, 0.017153, 0.017997]
CH2_FWD_PRICE_1Y = 152.18
CH2_T5_TABLE = {140: (0.0, 90.0), 145: (0.0, 90.0), 150: (0.0, 90.0),
                155: (-100.0, -10.0), 160: (-200.0, -110.0), 165: (-300.0, -210.0)}

# T5（②）
T5_NOTIONAL = 20.0     # 百万ドル
T5_STRIKE = 150.0
T5_PREMIUM = 4.50      # 1ドルあたり、約定時に B社が払い済み
TAU = 361 / 365        # ボラティリティに使う期間（評価日 -> 満期の日）

# この章で足す仮想の市場（BRIEF.md）
ATM_TENORS = [1 / 12, 0.25, 0.5, 1.0, 2.0]
ATM_VOLS = [0.090, 0.094, 0.097, 0.100, 0.103]
RR25_1Y = -0.015       # 25デルタのリスク・リバーサル（ドルのコール - ドルのプット）
BF25_1Y = 0.0030       # 25デルタのバタフライ
SIGMA_N_CAPLET = 0.0055
SIGMA_N_SWAPTION = 0.0060


def header(title):
    print()
    print(f"==== {title} ====")


def check(label, value, expected, fmt, ref="②③の値"):
    ok = format(value, fmt) == format(expected, fmt)
    print(f"  確認: {label} {format(value, fmt)}、{ref} {format(expected, fmt)} -> {'一致' if ok else '不一致'}")
    return ok


# ---------------------------------------------------------------
# カーブ（③と同じブートストラップ）
# ---------------------------------------------------------------
def bootstrap(par):
    """n年の係数 = (1 - パーレート x それまでの係数の合計) / (1 + パーレート)"""
    dfs, annuity = [], 0.0
    for s in par:
        d = (1 - s * annuity) / (1 + s)
        dfs.append(d)
        annuity += d
    return dfs


DF = bootstrap(PAR)                         # 円の割引の係数 1〜10年
DF_JPY_1Y = DF[0]
DF_USD_1Y = 1 / (1 + USD_RATE)
FWD = SPOT * DF_USD_1Y / DF_JPY_1Y          # 1年後（受渡日）の予約の値段（フォワード）


# ---------------------------------------------------------------
# オプションの式
# ---------------------------------------------------------------
def black_call(F, K, sigma, tau, df):
    """フォワードで書いたブラック・ショールズの式（W1 の式(7)(9)(11)、Q1 の式(4)）。
    値段 = 割引の係数 x (フォワード x N(d1) - 行使価格 x N(d2))"""
    if sigma <= 0 or tau <= 0:
        return df * max(F - K, 0.0)
    s = sigma * math.sqrt(tau)
    d1 = (math.log(F / K) + 0.5 * s * s) / s
    d2 = d1 - s
    return df * (F * N(d1) - K * N(d2))


def black_put(F, K, sigma, tau, df):
    if sigma <= 0 or tau <= 0:
        return df * max(K - F, 0.0)
    s = sigma * math.sqrt(tau)
    d1 = (math.log(F / K) + 0.5 * s * s) / s
    d2 = d1 - s
    return df * (K * N(-d2) - F * N(-d1))


def d1d2(F, K, sigma, tau):
    s = sigma * math.sqrt(tau)
    d1 = (math.log(F / K) + 0.5 * s * s) / s
    return d1, d1 - s


def bachelier_call(F, K, sigma_n, tau, df):
    """値動きの幅を正規分布とするモデル（Bachelier。Q1 の式(1)）。
    値段 = 割引の係数 x ((F - K) x N(d) + σn√T x n(d))、d = (F - K) / (σn√T)"""
    s = sigma_n * math.sqrt(tau)
    d = (F - K) / s
    return df * ((F - K) * N(d) + s * n_pdf(d))


def bisect(f, lo, hi, target, tol=1e-12, max_iter=200, trace=None):
    """f(x) = target を二分法で解く（f は増える関数）。trace にリストを渡すと途中の値を記録する。"""
    flo, fhi = f(lo) - target, f(hi) - target
    if flo * fhi > 0:
        return None
    for i in range(1, max_iter + 1):
        mid = 0.5 * (lo + hi)
        fm = f(mid) - target
        if trace is not None:
            trace.append((i, lo, hi, mid, fm + target))
        if abs(hi - lo) < tol:
            return mid
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def interp_vol_atm(t, method):
    """ATM のボラティリティの期間の補間。
    method = 'A' : ボラティリティを直線でつなぐ
    method = 'B' : ボラティリティの2乗 x 期間（全体の分散）を直線でつなぐ（W1 の式(151)の考え方）"""
    ts, vs = ATM_TENORS, ATM_VOLS
    for i in range(1, len(ts)):
        if t <= ts[i]:
            t0, t1, v0, v1 = ts[i - 1], ts[i], vs[i - 1], vs[i]
            w = (t - t0) / (t1 - t0)
            if method == "A":
                return v0 + w * (v1 - v0)
            var = v0 * v0 * t0 + w * (v1 * v1 * t1 - v0 * v0 * t0)
            return math.sqrt(var / t)
    raise ValueError("2年より先は扱わない")


SIGMA_T5 = interp_vol_atm(TAU, "B")      # T5 に使う ATM のボラティリティ（数値例8の方法 B）


def t5_value(sigma, F=FWD, df=DF_JPY_1Y, tau=TAU):
    return black_call(F, T5_STRIKE, sigma, tau, df) * T5_NOTIONAL


print("④「オプションとボラティリティ」数値例の出力（単位は断りがなければ百万円、ドルは百万ドル、1ドルあたりの値段は円）")
print("市場の値はすべて仮想のもの（②③と同じ。ボラティリティはこの章で置いた仮想の値）。評価日 2026-12-14（月）")

# ---------------------------------------------------------------
header("0. ③のカーブの作り直しと、②③の値との一致")
print("③のパーレート（毎年1回払い）からブートストラップで割引の係数を作り直す: Dn = (1 - パーレート x (D1 + ... + D(n-1))) / (1 + パーレート)")
for i in range(6):
    print(f"  {i + 1}年: パーレート {PAR[i]:.2%}、割引の係数 {DF[i]:.6f}")
ok = all(format(DF[i], ".6f") == format(CH3_DF[i], ".6f") for i in range(6))
print(f"  確認: 1〜6年の割引の係数が③の値（1年 0.991080 … 6年 0.920647）と {'すべて一致' if ok else '不一致あり'}")
fwd_rates = [1 / DF[0] - 1] + [DF[i - 1] / DF[i] - 1 for i in range(1, 6)]
print("フォワードレート（n年目 = D(n-1) / Dn - 1）: " + "、".join(f"{i + 1}年目 {fwd_rates[i]:.4%}" for i in range(6)))
ok = all(format(fwd_rates[i], ".6f") == format(CH3_FWD[i], ".6f") for i in range(6))
print(f"  確認: ③のフォワードレート（0.9000%、1.1011%、1.3037%、1.5083%、1.7153%、1.7997%）と {'すべて一致' if ok else '不一致あり'}")

# ---------------------------------------------------------------
header("1. T5 の出発点：フォワード、満期の損益、本質的な価値")
print("T5: 銀行が B社に売ったドルのコール（円のプット）。2,000万ドル、行使価格 150.00円、満期 2027-12-10、受渡日 2027-12-14、ヨーロッパ型")
print(f"  約定時（2026-06-12）の代金 1ドル {T5_PREMIUM:.2f}円 x 20.0 = {T5_PREMIUM * T5_NOTIONAL:.1f}（B社が 2026-06-16 に払い済み）")
print(f"フォワード（受渡日 2027-12-14 の予約の値段）= 今の為替 x ドルの割引の係数 / 円の割引の係数")
print(f"  = {SPOT} x {DF_USD_1Y:.6f} / {DF_JPY_1Y:.6f} = {FWD:.2f}円（丸める前 {FWD:.4f}円）")
print(f"  （ドルの割引の係数 = 1 / (1 + {USD_RATE:.1%}) = {DF_USD_1Y:.6f}）")
check("フォワード", FWD, CH2_FWD_PRICE_1Y, ".2f", ref="②の値")
print("満期の為替ごとの損益（②の4.2節の表。受渡日までの割引は無視し、代金は割り引かずに足す）:")
print("満期の為替 | B社 | 交換による銀行の損益 | 代金を含めた銀行の損益")
all_ok = True
for st in [140, 145, 150, 155, 160, 165]:
    ex = st > T5_STRIKE
    pl = -max(st - T5_STRIKE, 0) * T5_NOTIONAL + 0.0
    tot = pl + T5_PREMIUM * T5_NOTIONAL
    all_ok &= (round(pl, 1), round(tot, 1)) == CH2_T5_TABLE[st]
    print(f"  {st}円 | {'行使する' if ex else '行使しない'} | {pl:+.1f} | {tot:+.1f}")
print(f"  確認: ②の4.2節の表（数値例5）と {'すべて一致' if all_ok else '不一致あり'}")
intr_per = DF_JPY_1Y * (FWD - T5_STRIKE)
intr = intr_per * T5_NOTIONAL
print("本質的な価値（今のフォワードで行使したとして得られる分の今の値）:")
print(f"  = 割引の係数 x (フォワード - 行使価格) x 2,000万ドル = {DF_JPY_1Y:.6f} x ({FWD:.4f} - {T5_STRIKE:.2f}) x 20.0")
print(f"  = 1ドルあたり {intr_per:.4f}円、全体で {intr:.2f}")
print("値段を決める数（5つ）: 今の為替 156.25円、2つの金利（円の割引の係数 0.991080、ドルの金利 3.6%）、行使価格 150.00円、")
print(f"  残りの期間（ボラティリティに {TAU:.6f}年 = 361/365、割引とフォワードに 1年）、ボラティリティ（数値例3で {SIGMA_T5:.3%}）")
print("  契約にあるもの: 行使価格、満期、額。カーブと為替から決まるもの: フォワード、割引の係数。どちらにもないもの: ボラティリティ")

# ---------------------------------------------------------------
header("2. 1期間の2項の例（複製とリスク中立の確率）")
UP, DOWN = 172.0, 140.0
print(f"仮定: 満期（受渡日と同じ1年後と単純化）の為替は {UP:.0f}円か {DOWN:.0f}円のどちらかになる。フォワード {FWD:.2f}円はこの2つの間にある")
print("T5 と同じ1ドル分のコール（行使価格 150円）の満期の受け取り: "
      f"{UP:.0f}円なら {max(UP - T5_STRIKE, 0):.0f}円、{DOWN:.0f}円なら {max(DOWN - T5_STRIKE, 0):.0f}円")
pay_u, pay_d = max(UP - T5_STRIKE, 0), max(DOWN - T5_STRIKE, 0)
usd_at_T = (pay_u - pay_d) / (UP - DOWN)
usd_now = usd_at_T * DF_USD_1Y
yen_repay = usd_at_T * DOWN - pay_d
yen_borrow = yen_repay * DF_JPY_1Y
cost = usd_now * SPOT - yen_borrow
print("複製（今ドルを持ち、円を借りる。ドルはドルの金利で、円の借り入れは円の金利で1年運ぶ）:")
print(f"  満期に持つドル = (受け取りの差) / (為替の差) = ({pay_u:.0f} - {pay_d:.0f}) / ({UP:.0f} - {DOWN:.0f}) = {usd_at_T:.6f}ドル")
print(f"  今持つドル = {usd_at_T:.6f} x ドルの割引の係数 {DF_USD_1Y:.6f} = {usd_now:.6f}ドル（今の為替で {usd_now * SPOT:.4f}円）")
print(f"  満期に返す円 = {usd_at_T:.6f} x {DOWN:.0f} - {pay_d:.0f} = {yen_repay:.4f}円、今借りる円 = {yen_repay:.4f} x {DF_JPY_1Y:.6f} = {yen_borrow:.4f}円")
print(f"  確かめ: {UP:.0f}円なら {usd_at_T:.6f} x {UP:.0f} - {yen_repay:.4f} = {usd_at_T * UP - yen_repay:.4f}円、"
      f"{DOWN:.0f}円なら {usd_at_T * DOWN - yen_repay:.4f}円（コールの受け取りと同じ）")
print(f"  作る費用（= 値段）= {usd_now * SPOT:.4f} - {yen_borrow:.4f} = {cost:.4f}円（2,000万ドル分で {cost * T5_NOTIONAL:.2f}）")
q = (FWD - DOWN) / (UP - DOWN)
print(f"リスク中立の確率（フォワードが平均になる上がる確率）q = (フォワード - 下) / (上 - 下) = ({FWD:.4f} - {DOWN:.0f}) / ({UP:.0f} - {DOWN:.0f}) = {q:.4f}")
print(f"  確かめ: {q:.4f} x {UP:.0f} + {1 - q:.4f} x {DOWN:.0f} = {q * UP + (1 - q) * DOWN:.4f}円 = フォワード")
print(f"  q で受け取りの平均を取って割り引く: {DF_JPY_1Y:.6f} x ({q:.4f} x {pay_u:.0f} + {1 - q:.4f} x {pay_d:.0f}) = {DF_JPY_1Y * (q * pay_u + (1 - q) * pay_d):.4f}円（作る費用と同じ）")
print("実際の上がる確率を変えた場合（予想で平均を取って割り引いた値と、作る費用）:")
for p in (0.30, 0.50, 0.70):
    ev = DF_JPY_1Y * (p * pay_u + (1 - p) * pay_d)
    print(f"  上がる確率 {p:.0%}: 予想での平均を割り引いた値 {ev:.4f}円、作る費用 {cost:.4f}円（変わらない）")
print("売った銀行から見ると: T5 を1ドル分売り、上の組み合わせ（ドル {:.4f}、円の借り入れ {:.4f}円）を持てば、どちらになっても損益は0".format(usd_now, yen_borrow))


def binomial_call(F, K, sigma, tau, df, steps):
    """フォワードの多段の2項（上げ幅 u = exp(σ√Δt)、下げ幅 d = 1/u、上がる確率 p = (1 - d) / (u - d)）。
    W1 の式(119)-(121)は今の為替で木を作る形（p = (exp((rd - rf)Δt) - d) / (u - d)）。ここではフォワードで作る（同じ値に近づく）。"""
    dt = tau / steps
    u = math.exp(sigma * math.sqrt(dt))
    d = 1 / u
    p = (1 - d) / (u - d)
    # 満期の値の期待値（2項分布）。対数で計算してあふれを防ぐ
    total = 0.0
    for j in range(steps + 1):
        fT = F * u ** j * d ** (steps - j)
        if fT <= K:
            continue
        logw = (math.lgamma(steps + 1) - math.lgamma(j + 1) - math.lgamma(steps - j + 1)
                + j * math.log(p) + (steps - j) * math.log(1 - p))
        total += math.exp(logw) * (fT - K)
    return df * total, u, d, p


bs10 = black_call(FWD, T5_STRIKE, 0.10, TAU, DF_JPY_1Y)
print("多段の2項（ボラティリティ 10%、期間 361/365年、フォワードで木を作る。上げ幅 u = exp(0.10 x √(期間/段数))、下げ幅 1/u）:")
print("段数 | 上げ幅 u | 上がる確率 | 1ドルあたりの値段 | 全体 | 式の値との差（全体）")
for steps in (1, 2, 10, 100, 1000):
    v, u, d, p = binomial_call(FWD, T5_STRIKE, 0.10, TAU, DF_JPY_1Y, steps)
    print(f"  {steps:>5} | {u:.6f} | {p:.4f} | {v:.4f}円 | {v * T5_NOTIONAL:.2f} | {(v - bs10) * T5_NOTIONAL:+.3f}")
print(f"  ブラック・ショールズの式（ボラティリティ 10%、数値例4の 10% の行）: 1ドルあたり {bs10:.4f}円、全体 {bs10 * T5_NOTIONAL:.2f}")
v1, u1, d1_, p1 = binomial_call(FWD, T5_STRIKE, 0.10, TAU, DF_JPY_1Y, 1)
print(f"  1段の木の2つの値: 上 {FWD * u1:.2f}円、下 {FWD * d1_:.2f}円（上の 172円／140円の例とは別の置き方）")

# ---------------------------------------------------------------
header("3. ブラック・ショールズの式で T5 の値段と時価")
sig = SIGMA_T5
s_sqrt = sig * math.sqrt(TAU)
d1, d2 = d1d2(FWD, T5_STRIKE, sig, TAU)
c_per = black_call(FWD, T5_STRIKE, sig, TAU, DF_JPY_1Y)
p_per = black_put(FWD, T5_STRIKE, sig, TAU, DF_JPY_1Y)
c_tot, p_tot = c_per * T5_NOTIONAL, p_per * T5_NOTIONAL
print(f"ボラティリティ: ATM の期間の構造を、全体の分散で補間（数値例8の方法 B）して 361/365年で読んだ値 {sig:.4%}（表示は {sig:.3%}）")
print(f"入力: フォワード {FWD:.4f}円、行使価格 {T5_STRIKE:.2f}円、期間 {TAU:.6f}年、割引の係数（円、受渡日） {DF_JPY_1Y:.6f}")
print(f"  σ√期間 = {sig:.6f} x √{TAU:.6f} = {s_sqrt:.6f}")
print(f"  d1 = (ln(フォワード / 行使価格) + σ²期間/2) / σ√期間 = (ln({FWD:.4f} / {T5_STRIKE:.0f}) + {0.5 * s_sqrt ** 2:.6f}) / {s_sqrt:.6f} "
      f"= ({math.log(FWD / T5_STRIKE):.6f} + {0.5 * s_sqrt ** 2:.6f}) / {s_sqrt:.6f} = {d1:.4f}")
print(f"  d2 = d1 - σ√期間 = {d1:.4f} - {s_sqrt:.4f} = {d2:.4f}")
print(f"  N(d1) = {N(d1):.4f}、N(d2) = {N(d2):.4f}（N(d2) はリスク中立の確率で行使される確率。W1 の式(38)）")
print(f"  1ドルあたりの値段 = 割引の係数 x (フォワード x N(d1) - 行使価格 x N(d2))")
print(f"    = {DF_JPY_1Y:.6f} x ({FWD:.4f} x {N(d1):.4f} - {T5_STRIKE:.2f} x {N(d2):.4f}) = {DF_JPY_1Y:.6f} x ({FWD * N(d1):.4f} - {T5_STRIKE * N(d2):.4f}) = {c_per:.4f}円")
print(f"  全体の値段 = {c_per:.4f} x 20.0 = {c_tot:.2f}")
print(f"  銀行から見た時価（売った側）= {-c_tot:.2f}")
print(f"  内訳: 本質的な価値 {intr:.2f}（1ドルあたり {intr_per:.4f}円） + 時間的な価値 {c_tot - intr:.2f}（1ドルあたり {c_per - intr_per:.4f}円）")
print(f"  時間的な価値の割合: {(c_tot - intr) / c_tot:.1%}")
print(f"  約定時の代金（1ドル {T5_PREMIUM:.2f}円、計 {T5_PREMIUM * T5_NOTIONAL:.1f}）は約定時の市場で決まった値で、今の値段とは別（約定時の市場の値は②③にない）")
print(f"同じ条件のプット（ドルのプット、行使価格 150円）: 1ドルあたり {p_per:.4f}円、全体 {p_tot:.2f}")
print("  （このプットは今のフォワードで行使しても得がないので、本質的な価値は0で、値段はすべて時間的な価値。"
      "コールの時間的な価値と同じ額になるのは、下の検算の式から）")
lhs = c_tot - p_tot
rhs = DF_JPY_1Y * (FWD - T5_STRIKE) * T5_NOTIONAL
print(f"検算（コール - プット = 割引の係数 x (フォワード - 行使価格) x 額）: {c_tot:.2f} - {p_tot:.2f} = {lhs:.4f}、"
      f"{DF_JPY_1Y:.6f} x ({FWD:.4f} - {T5_STRIKE:.2f}) x 20.0 = {rhs:.4f} -> {'一致' if abs(lhs - rhs) < 1e-9 else '不一致'}")
print("  （右辺は、行使価格 150円でドルを買う為替予約の今の値と同じ。W1 の式(41)）")
# 2つの金利の形（W1 の式(103)、受け渡しで決済するオプション）
rd = -math.log(DF_JPY_1Y)        # 円の連続複利の金利（1年）
rf = math.log(1 + USD_RATE)       # ドルの連続複利の金利（1年）
Td = 1.0
dd1 = (math.log(SPOT / T5_STRIKE) + (rd - rf) * Td + 0.5 * sig * sig * TAU) / (sig * math.sqrt(TAU))
dd2 = dd1 - sig * math.sqrt(TAU)
gk = SPOT * math.exp(-rf * Td) * N(dd1) - T5_STRIKE * math.exp(-rd * Td) * N(dd2)
print("2つの金利の形（Garman–Kohlhagen の形。W1 の式(103)。割引は受渡日まで、ボラティリティは満期まで）:")
print(f"  円の金利（連続複利）rd = -ln({DF_JPY_1Y:.6f}) = {rd:.6%}、ドルの金利（連続複利）rf = ln(1.036) = {rf:.6%}")
print(f"  値段 = 今の為替 x exp(-rf x 1) x N(d1) - 行使価格 x exp(-rd x 1) x N(d2)")
print(f"    = {SPOT} x {math.exp(-rf):.6f} x {N(dd1):.4f} - {T5_STRIKE:.0f} x {math.exp(-rd):.6f} x {N(dd2):.4f} = {gk:.4f}円"
      f"（フォワードの形 {c_per:.4f}円と {'一致' if abs(gk - c_per) < 1e-9 else '不一致'}）")
# デルタ（言葉だけ。管理は⑤）と、為替が1円動いたときの変化
fwd_delta = N(d1)
spot_delta = DF_USD_1Y * N(d1)
up1 = t5_value(sig, F=(SPOT + 1) * DF_USD_1Y / DF_JPY_1Y)
dn1 = t5_value(sig, F=(SPOT - 1) * DF_USD_1Y / DF_JPY_1Y)
print("参考（デルタという言葉だけ使う。⑤で扱う）:")
print(f"  フォワードのデルタ N(d1) = {fwd_delta:.4f}、今の為替に対するデルタ = ドルの割引の係数 x N(d1) = {spot_delta:.4f}"
      f"（2,000万ドル分で {spot_delta * T5_NOTIONAL:.2f}百万ドル）")
print(f"  今の為替を ±1円動かすと、T5 の値段は {dn1:.2f}（-1円）／{c_tot:.2f}／{up1:.2f}（+1円）。差は {up1 - c_tot:+.2f}／{dn1 - c_tot:+.2f}")
print(f"  （フォワードは今の為替に比例して動く: 157.25円なら {(SPOT + 1) * DF_USD_1Y / DF_JPY_1Y:.4f}円）")

# ---------------------------------------------------------------
header("4. ボラティリティを変えたときの T5 の値段")
print("ボラティリティ | 1ドルあたり | 全体 | 銀行から見た時価 | 時間的な価値（全体）")
vals = {}
for v in (0.0, 0.06, 0.08, 0.10, 0.12, 0.14):
    x = t5_value(v)
    vals[v] = x
    print(f"  {v:.0%} | {x / T5_NOTIONAL:.4f}円 | {x:.2f} | {-x:.2f} | {x - intr:.2f}")
print("  （ボラティリティ 0% の値は本質的な価値と同じ。W1 の式(139)）")
print("ボラティリティを1%上げたときの値段の増え方（2%ごとの差を2で割る。ベガという名前と管理は⑤）:")
for a, b in ((0.06, 0.08), (0.08, 0.10), (0.10, 0.12), (0.12, 0.14)):
    print(f"  {a:.0%}->{b:.0%}: 全体 {(vals[b] - vals[a]) / 2:+.2f}（1%あたり）")
bump = t5_value(sig + 0.01) - c_tot
print(f"T5 のボラティリティ {sig:.3%} から 1% 上げると: {t5_value(sig + 0.01):.2f}（{bump:+.2f}）、1% 下げると: {t5_value(sig - 0.01):.2f}（{t5_value(sig - 0.01) - c_tot:+.2f}）")
print(f"ボラティリティを 0.01% だけ変えたときの値段の変化: {t5_value(sig + 0.0001) - c_tot:+.4f}")

# ---------------------------------------------------------------
header("5. インプライド・ボラティリティ（値段からボラティリティを逆に解く）")
MKT_PRICE = 7.50
print(f"仮定: T5 と同じ条件のオプションの「市場の値段」が 1ドルあたり {MKT_PRICE:.2f}円（全体 {MKT_PRICE * T5_NOTIONAL:.1f}）だったとする")
f_vol = lambda v: black_call(FWD, T5_STRIKE, v, TAU, DF_JPY_1Y)
trace = []
iv = bisect(f_vol, 0.01, 0.50, MKT_PRICE, tol=1e-10, trace=trace)
print("(a) 二分法（ボラティリティの範囲 1%〜50% から始め、真ん中の値で値段を計算し、市場の値段より安ければ下側を、高ければ上側を捨てる）:")
print("回 | 下の端 | 上の端 | 真ん中 | 真ん中で計算した値段 | 市場の値段との差")
for (i, lo, hi, mid, val) in trace:
    if i <= 10 or i in (15, 20, 25, 30) or i == len(trace):
        print(f"  {i:>2} | {lo:.4%} | {hi:.4%} | {mid:.6%} | {val:.6f}円 | {val - MKT_PRICE:+.6f}")
print(f"  解: {iv:.4%}（{len(trace)}回で幅が 0.00000001% より小さくなった）。確かめ: このボラティリティで値段 {f_vol(iv):.6f}円")
print(f"  数値例3の ATM の値（{SIGMA_T5:.3%}）より {iv - SIGMA_T5:+.3%} 高い。値段は 7.0780円 -> {MKT_PRICE:.2f}円")
print("  10回で幅は最初の 1/1024、20回で約 1/100万 になる（1回ごとに半分）")
print("  （W1 の 1.5.3節: 値段はボラティリティとともに必ず増えるので、逆に解ける。ニュートン法は始める値の選び方に注意が要る）")
print("(b) 同じ値段 7.50円から、入力を取り違えてボラティリティを解いた場合:")
cases = []
# 1) 今の為替をフォワードとして使った（2つの金利を入れ忘れ）
cases.append(("今の為替 156.25円をフォワードとして使った（2つの金利の差を入れ忘れ）", SPOT, DF_JPY_1Y, TAU))
# 2) ドルの金利だけ入れ忘れた（フォワード = 今の為替 / 円の割引の係数）
cases.append(("ドルの金利を入れ忘れた（フォワード = 156.25 / 0.991080）", SPOT / DF_JPY_1Y, DF_JPY_1Y, TAU))
# 3) 円の割引を忘れた
cases.append(("円の割引の係数を 1 にした（割り引き忘れ）", FWD, 1.0, TAU))
# 4) 期間を受渡日まで（1年）にした
cases.append(("ボラティリティの期間を受渡日までの 365/365 年にした", FWD, DF_JPY_1Y, 1.0))
# 5) 期間を営業日で数えた（仮定: 満期までの営業日 245日、年 250日）
cases.append(("ボラティリティの期間を営業日で数えた（仮定: 245営業日 / 250）", FWD, DF_JPY_1Y, 245 / 250))
print(f"  正しい入力: フォワード {FWD:.4f}円、割引の係数 {DF_JPY_1Y:.6f}、期間 {TAU:.6f}年 -> {iv:.4%}")
for (lab, F_, df_, tau_) in cases:
    fn = lambda v, F_=F_, df_=df_, tau_=tau_: black_call(F_, T5_STRIKE, v, tau_, df_)
    lower = fn(1e-9)
    sol = bisect(fn, 1e-6, 1.0, MKT_PRICE, tol=1e-10)
    if sol is None:
        print(f"  {lab}: フォワード {F_:.4f}円、ボラティリティ 0 でも値段 {lower:.4f}円で 7.50円を超えるので、解がない")
    else:
        print(f"  {lab}: フォワード {F_:.4f}円、割引の係数 {df_:.6f}、期間 {tau_:.6f}年 -> {sol:.4%}（正しい値との差 {sol - iv:+.4%}）")
print("  同じ値段でも、どのモデルにどの入力を入れたかで、ボラティリティの数字が変わる。だから、ボラティリティにはモデルと入力を添えて記録する")

# ---------------------------------------------------------------
header("6. ヒストリカル・ボラティリティ（過去の値動きから測る）")
HIST_DATES = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-07",
              "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14"]
HIST_CLOSE = [155.40, 156.10, 155.62, 156.48, 157.05, 156.30, 155.48, 155.91, 156.86, 156.02, 156.25]
print("仮定: ドル円の11営業日の終値（実際の値ではない。最後の日を評価日、終値を今の為替 156.25円にした）")
rets = [math.log(HIST_CLOSE[i] / HIST_CLOSE[i - 1]) for i in range(1, len(HIST_CLOSE))]
for i in range(len(HIST_CLOSE)):
    r = "" if i == 0 else f"、日々の変化率（対数）ln({HIST_CLOSE[i]:.2f} / {HIST_CLOSE[i - 1]:.2f}) = {rets[i - 1]:+.4%}"
    print(f"  {HIST_DATES[i]} 終値 {HIST_CLOSE[i]:.2f}円{r}")
nr = len(rets)
mean = sum(rets) / nr
var = sum((r - mean) ** 2 for r in rets) / (nr - 1)
sd = math.sqrt(var)
print(f"変化率の数 {nr}、平均 {mean:+.4%}、標準偏差（n-1 で割る。W1 の式(126)）{sd:.4%}（1日あたり）")
for lab, B in (("√250 倍（1年を250営業日とする）", 250), ("√365 倍（1年を365日とする）", 365),
               ("W1 の式(127)(128): B = 変化率の数 / 暦の日数 x 365 = 10 / 14 x 365", nr / 14 * 365)):
    print(f"  年あたり {lab}: {sd:.4%} x √{B:.1f} = {sd * math.sqrt(B):.2%}")
print(f"  （同じ11日の値から、年あたりの置き方だけで {sd * math.sqrt(250):.2%}〜{sd * math.sqrt(365):.2%} の幅が出る）")
print(f"比べる: 数値例3の T5 に使うインプライド・ボラティリティ {SIGMA_T5:.3%}（満期まで約1年の、今の値段に含まれる値）")
print("  ヒストリカルは過去2週間の実際の動き。インプライドは今の値段から逆に出した、これから満期までの値（リスク中立の確率での値）。測るものと時点が違う")
print("  変化率の平均（ドリフト）は、10日分では当てにならない（W1 の 1.5.1節）。値段の計算には使わない")

# ---------------------------------------------------------------
header("7. スマイル（ATM、リスク・リバーサル、バタフライから行使価格ごとのボラティリティへ）")


def strike_fwd_delta(F, sigma, tau, delta, call):
    """フォワードのデルタ（代金を含めない。W1 の式(17)）から行使価格を出す。
    コール: N(d1) = デルタ、プット: N(-d1) = デルタ（符号は外す）"""
    s = sigma * math.sqrt(tau)
    d1 = ND.inv_cdf(delta) if call else -ND.inv_cdf(delta)
    return F * math.exp(-d1 * s + 0.5 * s * s)


def strike_fwd_delta_pa(F, sigma, tau, delta, call):
    """代金を含めたフォワードのデルタ（W1 の式(61)、H1 の式(2)）から行使価格を出す。
    コール: (K / F) x N(d2) = デルタ、プット: (K / F) x N(-d2) = デルタ（符号は外す）"""
    def g(K):
        _, d2 = d1d2(F, K, sigma, tau)
        return (K / F) * (N(d2) if call else N(-d2))
    if call:
        return bisect(g, F, 3 * F, delta, tol=1e-10)
    return bisect(g, F / 3, F, delta, tol=1e-10)


def fwd_delta_call(F, K, sigma, tau):
    d1, _ = d1d2(F, K, sigma, tau)
    return N(d1)


s25c = 0.100 + BF25_1Y + 0.5 * RR25_1Y
s25p = 0.100 + BF25_1Y - 0.5 * RR25_1Y
print("1年の市場の値（仮想）: ATM 10.00%、25デルタのリスク・リバーサル -1.50%、25デルタのバタフライ 0.30%")
print("25デルタのコールとプットのボラティリティ（W1 の式(147)(148)。スマイルの版）:")
print(f"  コール = ATM + バタフライ + リスク・リバーサル / 2 = 10.00% + 0.30% + (-1.50%) / 2 = {s25c:.2%}")
print(f"  プット = ATM + バタフライ - リスク・リバーサル / 2 = 10.00% + 0.30% - (-1.50%) / 2 = {s25p:.2%}")
print(f"  確かめ: コール - プット = {s25c - s25p:+.2%}（リスク・リバーサル）、(コール + プット) / 2 - ATM = {(s25c + s25p) / 2 - 0.100:+.2%}（バタフライ）")
print("  リスク・リバーサルがマイナス: 円高（ドル安）に備えるドルのプットのほうが、ドルのコールより高いボラティリティで値段が付く")
T1Y = 1.0
print(f"行使価格への換算（1年。フォワード {FWD:.4f}円、期間 1年）:")
print("  慣行 A（この章の単純化）: ATM の行使価格 = フォワード、デルタ = フォワードのデルタ（代金を含めない）")
kc_a = strike_fwd_delta(FWD, s25c, T1Y, 0.25, True)
kp_a = strike_fwd_delta(FWD, s25p, T1Y, 0.25, False)
print(f"    25デルタのコール: N(d1) = 0.25 -> d1 = {ND.inv_cdf(0.25):.4f}、行使価格 = フォワード x exp(-d1 x σ√T + σ²T/2) "
      f"= {FWD:.4f} x exp({-ND.inv_cdf(0.25):.4f} x {s25c:.4f} + {0.5 * s25c ** 2:.6f}) = {kc_a:.2f}円")
print(f"    25デルタのプット: N(-d1) = 0.25 -> d1 = {-ND.inv_cdf(0.25):.4f}、行使価格 = {FWD:.4f} x exp({ND.inv_cdf(0.25):.4f} x {s25p:.4f} + {0.5 * s25p ** 2:.6f}) = {kp_a:.2f}円")
print(f"    ATM: {FWD:.2f}円")
print("  慣行 B（W1 の表1.3、1.5.6節で USD/JPY は代金を含める側。1年までの ATM はデルタが等しくなる行使価格）:")
kc_b = strike_fwd_delta_pa(FWD, s25c, T1Y, 0.25, True)
kp_b = strike_fwd_delta_pa(FWD, s25p, T1Y, 0.25, False)
katm_b = FWD * math.exp(-0.5 * 0.100 ** 2 * T1Y)
katm_plus = FWD * math.exp(0.5 * 0.100 ** 2 * T1Y)
print(f"    25デルタのコール（代金を含めたフォワードのデルタ (K/F) x N(d2) = 0.25。W1 の式(61)）: {kc_b:.2f}円（慣行 A との差 {kc_b - kc_a:+.2f}円）")
print(f"    25デルタのプット（(K/F) x N(-d2) = 0.25）: {kp_b:.2f}円（慣行 A との差 {kp_b - kp_a:+.2f}円）")
print(f"    ATM（代金を含めたデルタが等しくなる行使価格 = フォワード x exp(-σ²T/2)。W1 の 1.5.6節、H1 の式(4)）: "
      f"{FWD:.4f} x exp(-{0.5 * 0.1 ** 2:.4f}) = {katm_b:.2f}円（慣行 A との差 {katm_b - FWD:+.2f}円）")
print(f"    参考: 代金を含めないデルタが等しくなる ATM（W1 の式(43)。EUR/USD など）= フォワード x exp(+σ²T/2) = {katm_plus:.2f}円")
print(f"    確かめ: 慣行 A の 25デルタのコール {kc_a:.2f}円を、代金を含めたデルタで測ると "
      f"{(kc_a / FWD) * N(d1d2(FWD, kc_a, s25c, T1Y)[1]):.4f}（0.25 ではない）")
print("  同じ3つの数（ATM、リスク・リバーサル、バタフライ）でも、慣行を取り違えると、どの行使価格のボラティリティかがずれる")

# T5 に当てはめる
atm_t5 = SIGMA_T5
v_c = atm_t5 + BF25_1Y + 0.5 * RR25_1Y
v_p = atm_t5 + BF25_1Y - 0.5 * RR25_1Y
print(f"T5 に当てはめる（単純化: 1年のリスク・リバーサルとバタフライをそのまま使い、ATM は数値例3の {atm_t5:.3%}、期間 361/365年）:")
print(f"  25デルタのプット {v_p:.3%}、ATM {atm_t5:.3%}、25デルタのコール {v_c:.3%}")


def smile_points(conv):
    if conv == "A":
        kp = strike_fwd_delta(FWD, v_p, TAU, 0.25, False)
        ka = FWD
        kc = strike_fwd_delta(FWD, v_c, TAU, 0.25, True)
    else:
        kp = strike_fwd_delta_pa(FWD, v_p, TAU, 0.25, False)
        ka = FWD * math.exp(-0.5 * atm_t5 ** 2 * TAU)
        kc = strike_fwd_delta_pa(FWD, v_c, TAU, 0.25, True)
    return [(kp, v_p), (ka, atm_t5), (kc, v_c)]


def vol_linear_strike(pts, K):
    for (k0, v0), (k1, v1) in zip(pts, pts[1:]):
        if k0 <= K <= k1:
            return v0 + (K - k0) / (k1 - k0) * (v1 - v0)
    raise ValueError("3点の外は扱わない")


def vol_quad_logstrike(pts, K):
    x = math.log(K)
    xs = [math.log(k) for k, _ in pts]
    vs = [v for _, v in pts]
    tot = 0.0
    for i in range(3):
        li = 1.0
        for j in range(3):
            if j != i:
                li *= (x - xs[j]) / (xs[i] - xs[j])
        tot += vs[i] * li
    return tot


pts_a = smile_points("A")
print("  慣行 A での3点（行使価格, ボラティリティ）: " + "、".join(f"({k:.2f}円, {v:.3%})" for k, v in pts_a))
print(f"  T5 の行使価格 150円は、25デルタのプット（{pts_a[0][0]:.2f}円）と ATM（{pts_a[1][0]:.2f}円）の間")
vl = vol_linear_strike(pts_a, T5_STRIKE)
vq = vol_quad_logstrike(pts_a, T5_STRIKE)
w150 = (T5_STRIKE - pts_a[0][0]) / (pts_a[1][0] - pts_a[0][0])
print(f"  補間 1（行使価格で直線）: {v_p:.4%} + ({T5_STRIKE:.0f} - {pts_a[0][0]:.4f}) / ({pts_a[1][0]:.4f} - {pts_a[0][0]:.4f}) x ({atm_t5:.4%} - {v_p:.4%})"
      f" = {v_p:.4%} + {w150:.4f} x ({atm_t5 - v_p:+.4%}) = {vl:.4%}")
print(f"  補間 2（行使価格の対数で2次式。3点を通る放物線）: {vq:.4%}")
pv_atm = t5_value(atm_t5)
pv_l = t5_value(vl)
pv_q = t5_value(vq)
print("T5 の値段の比較:")
print(f"  ATM のボラティリティ {atm_t5:.3%}（数値例3）: {pv_atm:.2f}（銀行から見た時価 {-pv_atm:.2f}）")
print(f"  スマイル・補間 1 {vl:.3%}: {pv_l:.2f}（ATM との差 {pv_l - pv_atm:+.2f}）")
print(f"  スマイル・補間 2 {vq:.3%}: {pv_q:.2f}（ATM との差 {pv_q - pv_atm:+.2f}、補間 1 との差 {pv_q - pv_l:+.2f}）")
pts_b = smile_points("B")
vl_b = vol_linear_strike(pts_b, T5_STRIKE)
vq_b = vol_quad_logstrike(pts_b, T5_STRIKE)
print("  慣行 B（代金を含めるデルタ、ATM はデルタが等しい行使価格）で同じ3つの数を読んだ場合:")
print("    3点: " + "、".join(f"({k:.2f}円, {v:.3%})" for k, v in pts_b))
print(f"    補間 1: {vl_b:.4%}、値段 {t5_value(vl_b):.2f}（慣行 A・補間 1 との差 {t5_value(vl_b) - pv_l:+.2f}）")
print(f"    補間 2: {vq_b:.4%}、値段 {t5_value(vq_b):.2f}（慣行 A・補間 2 との差 {t5_value(vq_b) - pv_q:+.2f}）")
print(f"  T5 のフォワードのデルタ（慣行 A、ATM のボラティリティで）: {fwd_delta_call(FWD, T5_STRIKE, atm_t5, TAU):.4f}"
      f"（コールで約 58デルタ。プットに直すと約 42デルタ）")
print("  （ボラティリティは、数値例3の値段の式に入れる。式は同じで、入れるボラティリティだけが変わる）")
print("時価を再現するために記録するもの（この例で値を変えたもの）: 市場の3つの数とその期間、ATM とデルタの慣行、行使価格の間の補間の方法、期間の補間の方法、使った式")

# ---------------------------------------------------------------
header("8. 期間の構造（ATM のボラティリティを期間の間で補間する）")
print("仮定の ATM（単純化: 1か月 = 1/12年、3か月 = 0.25年、6か月 = 0.5年、1年、2年）:")
for t, v in zip(ATM_TENORS, ATM_VOLS):
    print(f"  {t:.4f}年: {v:.1%}、全体の分散（ボラティリティの2乗 x 期間）{v * v * t:.6f}")
print("方法 A: ボラティリティを直線で補間。方法 B: 全体の分散を直線で補間し、期間で割って平方根を取る（W1 の式(151)の考え方）")
for lab, t in (("T5 の満期（361/365年）", TAU), ("仮定の 1.5年のオプション", 1.5)):
    a, b = interp_vol_atm(t, "A"), interp_vol_atm(t, "B")
    print(f"  {lab}: A {a:.4%}、B {b:.4%}、差 {b - a:+.4%}")
t0_, t1_ = 0.5, 1.0
w = (TAU - t0_) / (t1_ - t0_)
var_b = 0.097 ** 2 * 0.5 + w * (0.100 ** 2 * 1.0 - 0.097 ** 2 * 0.5)
print(f"  T5 の方法 B の出し方: 重み ({TAU:.6f} - 0.5) / 0.5 = {w:.6f}、分散 {0.097 ** 2 * 0.5:.6f} + {w:.6f} x ({0.01:.6f} - {0.097 ** 2 * 0.5:.6f}) = {var_b:.6f}、"
      f"√({var_b:.6f} / {TAU:.6f}) = {math.sqrt(var_b / TAU):.4%}")
fv12 = math.sqrt((0.103 ** 2 * 2 - 0.100 ** 2 * 1) / 1)
fv0510 = math.sqrt((0.100 ** 2 * 1 - 0.097 ** 2 * 0.5) / 0.5)
print(f"  なぜ 1.5年で差が出るか: 1年から2年の間だけのボラティリティ（フォワードのボラティリティ。W1 の式(152)）は √((0.103² x 2 - 0.100² x 1) / 1) = {fv12:.2%}。")
print(f"    方法 B は、1年までの分散に、この {fv12:.2%} で 0.5年分の分散を足す。方法 A は 10.0% と 10.3% の真ん中を取るだけ")
print(f"    （6か月から1年の間のフォワードのボラティリティは {fv0510:.2%}。T5 の満期は1年の点のすぐ手前なので、どちらの方法も 10.0% に近い）")
print(f"  T5 の値段への影響: A {t5_value(interp_vol_atm(TAU, 'A')):.2f}、B {t5_value(interp_vol_atm(TAU, 'B')):.2f}、差 {t5_value(interp_vol_atm(TAU, 'B')) - t5_value(interp_vol_atm(TAU, 'A')):+.2f}")
# 1.5年の仮定のオプションでの値段の差
df_jpy_15 = math.exp(0.5 * math.log(DF[0]) + 0.5 * math.log(DF[1]))   # 1年と2年の係数の対数を直線でつなぐ（③の4節の方法の1つ）
df_usd_15 = 1 / (1 + USD_RATE * 1.5)
fwd_15 = SPOT * df_usd_15 / df_jpy_15
va, vb = interp_vol_atm(1.5, "A"), interp_vol_atm(1.5, "B")
pa_ = black_call(fwd_15, fwd_15, va, 1.5, df_jpy_15) * T5_NOTIONAL
pb_ = black_call(fwd_15, fwd_15, vb, 1.5, df_jpy_15) * T5_NOTIONAL
print("仮定の 1.5年のオプション（ドルのコール 2,000万ドル、行使価格 = 1.5年のフォワード、ボラティリティの期間も割引の期間も 1.5年と単純化）:")
print(f"  円の割引の係数（1年と2年の係数の対数を直線でつなぐ）{df_jpy_15:.6f}、ドルの割引の係数 1 / (1 + 3.6% x 1.5) = {df_usd_15:.6f}、フォワード {fwd_15:.2f}円")
print(f"  値段: A {pa_:.2f}、B {pb_:.2f}、差 {pb_ - pa_:+.2f}")

# ---------------------------------------------------------------
header("9. モンテカルロ法（乱数で満期の為替を多数作り、受け取りの平均を割り引く）")
SEED_1 = 20261214
SEED_2 = 20261215
N_LIST = [1_000, 4_000, 16_000, 64_000, 256_000, 1_000_000]
sig = SIGMA_T5
s_sqrt = sig * math.sqrt(TAU)
bs_ref = c_tot
print("満期のフォワード（= 受渡日に受け取るドルの、満期の日の値段）を、リスク中立の確率で作る（M1 の満期の値の式。平均がフォワードになる）:")
print(f"  満期の値 = フォワード x exp(-σ²期間/2 + σ√期間 x Z)、Z は標準正規分布の乱数。σ = {sig:.4%}、期間 361/365年")
print(f"  1本ごとの今の値 = 割引の係数 {DF_JPY_1Y:.6f} x max(満期の値 - 150, 0) x 20.0")
print(f"  推定値 = 本数で割った平均、標準誤差 = 1本ごとの値の標準偏差 / √本数（M1 の中心極限定理による誤差の見積もり）")


def mc_t5(seed, n_max, checkpoints):
    rng = random.Random(seed)
    s1 = s2 = 0.0
    n_ex = 0
    out = {}
    drift = -0.5 * s_sqrt * s_sqrt
    for i in range(1, n_max + 1):
        z = rng.gauss(0.0, 1.0)
        fT = FWD * math.exp(drift + s_sqrt * z)
        if fT > T5_STRIKE:
            v = DF_JPY_1Y * (fT - T5_STRIKE) * T5_NOTIONAL
            n_ex += 1
        else:
            v = 0.0
        s1 += v
        s2 += v * v
        if i in checkpoints:
            mean = s1 / i
            sd = math.sqrt((s2 - i * mean * mean) / (i - 1))
            out[i] = (mean, sd / math.sqrt(i), n_ex / i, sd)
    return out


res1 = mc_t5(SEED_1, N_LIST[-1], set(N_LIST))
print(f"乱数の生成: Python の random.Random(種).gauss(0, 1)。種 {SEED_1}。最初の N 本を使う（本数を増やすときは前の本に足していく）")
print("本数 | 推定値 | 標準誤差 | 式の値との差 | 差 / 標準誤差 | 行使された本の割合")
for n_ in N_LIST:
    m, se, ex, sd = res1[n_]
    print(f"  {n_:>9,} | {m:.2f} | {se:.3f} | {m - bs_ref:+.3f} | {(m - bs_ref) / se:+.2f} | {ex:.4f}")
print(f"  式の値（数値例3）: {bs_ref:.2f}。N(d2) = {N(d2):.4f}（行使された本の割合は、この値に近づく）")
print(f"  1本ごとの値の標準偏差: {res1[N_LIST[-1]][3]:.2f}（本数によらずほぼ一定。だから標準誤差は 1/√本数 で小さくなる）")
for a_, b_ in zip(N_LIST, N_LIST[1:]):
    print(f"  {a_:,} 本 -> {b_:,} 本（4倍）: 標準誤差 {res1[a_][1]:.3f} -> {res1[b_][1]:.3f}（{res1[b_][1] / res1[a_][1]:.2f}倍）")
m16, se16 = res1[16_000][0], res1[16_000][1]
print(f"  16,000本の 95% の範囲（推定値 ± 1.96 x 標準誤差）: {m16 - 1.96 * se16:.2f}〜{m16 + 1.96 * se16:.2f}。"
      f"M1 の 99.7% の範囲（± 3 x 標準誤差）: {m16 - 3 * se16:.2f}〜{m16 + 3 * se16:.2f}")
m1m, se1m = res1[1_000_000][0], res1[1_000_000][1]
print(f"  1,000,000本: 95% の範囲 {m1m - 1.96 * se1m:.2f}〜{m1m + 1.96 * se1m:.2f}（式の値 {bs_ref:.2f} はわずかに外）、"
      f"99.7% の範囲 {m1m - 3 * se1m:.2f}〜{m1m + 3 * se1m:.2f}（内）。95% の範囲は、20回に1回は外れる幅")
again = mc_t5(SEED_1, 16_000, {16_000})
print(f"同じ種 {SEED_1} でもう一度 16,000本: {again[16_000][0]:.6f}（1回目 {m16:.6f}。{'同じ' if again[16_000][0] == m16 else '違う'}）")
res2 = mc_t5(SEED_2, N_LIST[-1], set(N_LIST))
print(f"別の種 {SEED_2} の場合:")
print("本数 | 推定値（種 1） | 推定値（種 2） | 2つの差 | 標準誤差（種 2）")
for n_ in N_LIST:
    print(f"  {n_:>9,} | {res1[n_][0]:.2f} | {res2[n_][0]:.2f} | {res2[n_][0] - res1[n_][0]:+.3f} | {res2[n_][1]:.3f}")
print("  種が違えば値は少し違う。差は標準誤差の数倍の範囲に入る。だから再現には、種、本数、乱数の作り方を記録する")

# 平均の為替で決まるオプション（仮定）
SEED_ASIAN = 20261216
N_ASIAN = 100_000
M_FIX = 12
print("仮定の「平均の為替で決まるオプション」: 額 2,000万ドル、行使価格 150円、満期までの12回の為替の平均 - 150円 がプラスなら、その分を受渡日に円で受け取る")
print(f"  単純化: 12回の時点は、満期までの期間（361/365年）を12等分した点（月末の代わり）。最後の点は T5 の満期と同じ")
print(f"  途中の時点の為替の平均（フォワード）は、今の為替 156.25円から満期のフォワード {FWD:.2f}円へ、金利の差で一定の割合で動くとする")
print(f"  ボラティリティは {sig:.4%} で一定（期間の構造は使わない）。種 {SEED_ASIAN}、本数 {N_ASIAN:,}、1本につき乱数 {M_FIX}個")
rng = random.Random(SEED_ASIAN)
dt = TAU / M_FIX
mu_per_t = math.log(FWD / SPOT) / TAU
sa1 = sa2 = se1 = se2 = 0.0
fwd_path = [SPOT * math.exp(mu_per_t * dt * i) for i in range(1, M_FIX + 1)]
for _ in range(N_ASIAN):
    lw = 0.0
    tot = 0.0
    last = 0.0
    for i in range(1, M_FIX + 1):
        lw += sig * math.sqrt(dt) * rng.gauss(0.0, 1.0)
        t = dt * i
        s_t = SPOT * math.exp(mu_per_t * t - 0.5 * sig * sig * t + lw)
        tot += s_t
        last = s_t
    avg = tot / M_FIX
    va_ = DF_JPY_1Y * max(avg - T5_STRIKE, 0.0) * T5_NOTIONAL
    ve_ = DF_JPY_1Y * max(last - T5_STRIKE, 0.0) * T5_NOTIONAL
    sa1 += va_
    sa2 += va_ * va_
    se1 += ve_
    se2 += ve_ * ve_
ma = sa1 / N_ASIAN
sea = math.sqrt((sa2 - N_ASIAN * ma * ma) / (N_ASIAN - 1)) / math.sqrt(N_ASIAN)
me = se1 / N_ASIAN
see = math.sqrt((se2 - N_ASIAN * me * me) / (N_ASIAN - 1)) / math.sqrt(N_ASIAN)
avg_fwd = sum(fwd_path) / M_FIX
print(f"  12回の時点のフォワードの平均: {avg_fwd:.2f}円（満期のフォワード {FWD:.2f}円より高い。今の為替から下がっていく途中の値を含むため）")
print(f"  結果: 平均の為替で決まるオプション {ma:.2f}（標準誤差 {sea:.3f}）")
print(f"  比べる: 同じ経路の最後の点で決まるオプション（T5 と同じ）{me:.2f}（標準誤差 {see:.3f}）、式の値 {bs_ref:.2f}")
print(f"  差: 平均で決まるほうが {me - ma:.2f} 安い（{ma / me:.1%}）")
print(f"  本質的な価値で比べると: 平均のほうは {DF_JPY_1Y * (avg_fwd - T5_STRIKE) * T5_NOTIONAL:.2f}、T5 は {intr:.2f}（平均のほうが高い）。"
      "それでも値段が安いのは、平均を取ると満期の値のばらつきが小さくなり、時間的な価値が減るから")

# ---------------------------------------------------------------
header("10. 金利のオプション：キャップレットとスワップション（③のカーブ）")


def black_equiv_vol(F, K, tau, df, target):
    return bisect(lambda v: black_call(F, K, v, tau, df), 1e-4, 5.0, target, tol=1e-12)


NOTIONAL_IR = 10_000
fwd3 = DF[1] / DF[2] - 1
K_CAP = 0.0150
print("(a) キャップレット（仮定）: 想定元本 10,000（T1 と同じ額）、3年目（2028-12-14〜2029-12-14）の TONA の後決め複利が 1.50% を超えた分を、")
print("    期間の終わり（2029-12-14）に受け取る。利息の期間は1年ちょうどと単純化。ノーマル・ボラティリティ 0.55%（行使価格によらず同じと単純化）")
print(f"  フォワードレート（③）= D2 / D3 - 1 = {DF[1]:.6f} / {DF[2]:.6f} - 1 = {fwd3:.4%}、支払いの割引の係数（3年）{DF[2]:.6f}")
print("  式（Bachelier。Q1 の式(1)）: 値段 = 想定元本 x 期間 x 割引の係数 x ((F - K) x N(d) + σn√T x n(d))、d = (F - K) / (σn√T)")
cap_vals = {}
for lab, T_opt in (("オプションの期間 = 期間の初め（2年）。前決めのキャップレットと同じ扱い", 2.0),
                   ("オプションの期間 = 期間の終わり（3年）。後決めは期間の終わりまで決まらない（C1）", 3.0),
                   ("参考: 期間に入ってから不確かさが直線的に減ると置いた場合（C1 の式(10)の考え方、q = 1）: 2 + 1/3 年", 2.0 + 1.0 / 3.0)):
    s_ = SIGMA_N_CAPLET * math.sqrt(T_opt)
    d_ = (fwd3 - K_CAP) / s_
    und = (fwd3 - K_CAP) * N(d_) + s_ * n_pdf(d_)
    val = NOTIONAL_IR * 1.0 * DF[2] * und
    cap_vals[T_opt] = val
    bvol = black_equiv_vol(fwd3, K_CAP, T_opt, DF[2], und * DF[2])
    print(f"  {lab}:")
    print(f"    σn√T = 0.55% x √{T_opt:.4f} = {s_:.4%}、d = ({fwd3:.4%} - {K_CAP:.2%}) / {s_:.4%} = {d_:.4f}、N(d) = {N(d_):.4f}、n(d) = {n_pdf(d_):.4f}")
    print(f"    値段 = 10,000 x {DF[2]:.6f} x ({fwd3 - K_CAP:+.4%} x {N(d_):.4f} + {s_:.4%} x {n_pdf(d_):.4f}) = 10,000 x {DF[2]:.6f} x {und:.6%} = {val:.2f}"
          f"（想定元本に対して {val / NOTIONAL_IR * 1e4:.1f}bp）")
    print(f"    同じ値段になる、変化率で示すボラティリティ（ブラックのモデル）: {bvol:.2%}（概算 σn / F = 0.55% / {fwd3:.4%} = {SIGMA_N_CAPLET / fwd3:.2%}）")
print(f"  期間の初めとした値と終わりとした値の差: {cap_vals[3.0] - cap_vals[2.0]:+.2f}（後決めのほうが高い。C1 の式(2): 期間に入る前は、後決めのキャップレットは前決めのもの以上）")
print("  本当の値はモデルの置き方（期間に入った後に不確かさがどう減るか）で、2年と3年の間のどこかになる。どう置いたかを記録する")

# スワップション
ann = sum(DF[1:6])
fswap = (DF[0] - DF[5]) / ann
print("(b) スワップション（仮定）: 1年後に始まる5年の固定払いのスワップ（毎年1回払い、2〜6年目に支払い）を、1年後に始める権利（ペイヤーズ）。想定元本 10,000")
print(f"  係数の合計（2〜6年）= {' + '.join(f'{d:.6f}' for d in DF[1:6])} = {ann:.6f}")
print(f"  フォワードのスワップ金利 = (1年の係数 - 6年の係数) / 係数の合計 = ({DF[0]:.6f} - {DF[5]:.6f}) / {ann:.6f} = {fswap:.4%}")
print("  式（R2 のノーマル・モデルの式、Q1 の式(1)）: 値段 = 想定元本 x 係数の合計 x ((F - K) x N(d) + σn√T x n(d))、T = 1年、σn = 0.60%")
for lab, K_ in (("行使の水準 = フォワード（ATM）", fswap), ("行使の水準 = フォワード + 0.25%", fswap + 0.0025)):
    s_ = SIGMA_N_SWAPTION * math.sqrt(1.0)
    d_ = (fswap - K_) / s_
    und = (fswap - K_) * N(d_) + s_ * n_pdf(d_)
    val = NOTIONAL_IR * ann * und
    bvol = black_equiv_vol(fswap, K_, 1.0, ann, ann * und)
    print(f"  {lab}（{K_:.4%}）: d = {d_:.4f}、値段 = 10,000 x {ann:.6f} x {und:.6%} = {val:.2f}（想定元本に対して {val / NOTIONAL_IR * 1e4:.1f}bp）")
    print(f"    同じ値段になるブラックのボラティリティ: {bvol:.2%}")
atm_simple = NOTIONAL_IR * ann * SIGMA_N_SWAPTION * math.sqrt(1.0 / (2 * math.pi))
print(f"  ATM の簡単な形（Q1 の式(2)）: 10,000 x {ann:.6f} x 0.60% x √(1 / 2π) = {atm_simple:.2f}（上の ATM の値と同じ）")
print("  ノーマル・ボラティリティを行使価格によらず同じ 0.60% としても、ブラックのボラティリティで言い表すと行使価格ごとに違う数になる")
print("  円の市場では、取引の値段をボラティリティでなく代金（想定元本に対する bp）で示す傾向がある（R1。筆者の見解）。上の bp の数がそれに当たる")
print("  ボラティリティ 0.60% は年あたり。正規分布なら1年後のフォワードのスワップ金利が ±0.60% の範囲に入る確率が約68%"
      f"（1日あたり 0.60% / √250 = {0.60 / math.sqrt(250):.3f}%。R1 の書き方）")
