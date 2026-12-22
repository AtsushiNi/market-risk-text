"""⑤「感応度、ヘッジ、損益の説明」の数値例。標準ライブラリだけ（math、statistics）。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円（ドルは百万ドル）。1ドルあたりの値段は円。

市場の値はすべて仮想のもので、実際の市場の値ではない（②③④と同じ）。
単純化（BRIEF.md の「単純化」）:
- 円のカーブは、半年の金利 0.85%（単利、②の仮定）と、1〜10年のスワップの釣り合う固定金利（③）から作る。
  点の間は割引の係数の対数を直線でつなぐ（③の4節の方法 B）。0年の係数は 1。
- ドルの金利は期間によらず 3.6%（単利）。ドルの金利は動かさない。
- 日数は 365 で割る。営業日の調整はしない（③の2節の T1、T2 と同じ）。
- 翌日（2026-12-15）の「市場が変わらない」とは、期間ごとの金利、今の為替、ボラティリティが前日と同じこと。
  T1、T2 の変動の側は、12-14 の1日分の金利が前日のカーブの1日の金利で決まったとする。
- T5 のボラティリティは ATM の 9.997%（④の5.2節）を使い、スマイルは使わない。
- 感応度は、市場の値を少し動かして時価を計算し直し、差を取って求める。
"""

import math
from statistics import NormalDist

N = NormalDist().cdf

# ---------------------------------------------------------------
# 仮想の市場（評価日 2026-12-14。②③④と同じ）
# ---------------------------------------------------------------
PAR = [0.0090, 0.0100, 0.0110, 0.0120, 0.0130,
       0.0138, 0.0145, 0.0152, 0.0158, 0.0165]   # 1〜10年
JPY_6M = 0.0085
SPOT = 156.25
USD_RATE = 0.036
SIGMA = None   # 下で④と同じ方法で求める
ATM_TENORS = [1 / 12, 0.25, 0.5, 1.0, 2.0]
ATM_VOLS = [0.090, 0.094, 0.097, 0.100, 0.103]
DAY = 1 / 365

# ②③④の値（一致を確かめる）
CH_VALUES = {"T1": 250.18, "T2": -180.10, "T3": 90.00, "T4": -39.95, "T5": -141.56}

PILLAR_NAMES = ["半年"] + [f"{i}年" for i in range(1, 11)]


def interp_vol_atm_B(t):
    ts, vs = ATM_TENORS, ATM_VOLS
    for i in range(1, len(ts)):
        if t <= ts[i]:
            t0, t1, v0, v1 = ts[i - 1], ts[i], vs[i - 1], vs[i]
            w = (t - t0) / (t1 - t0)
            var = v0 * v0 * t0 + w * (v1 * v1 * t1 - v0 * v0 * t0)
            return math.sqrt(var / t)


SIGMA = interp_vol_atm_B(361 / 365)


# ---------------------------------------------------------------
# カーブ
# ---------------------------------------------------------------
class Curve:
    def __init__(self, par, jpy6m):
        dfs, ann = [], 0.0
        for s in par:
            d = (1 - s * ann) / (1 + s)
            dfs.append(d)
            ann += d
        self.times = [0.0, 0.5] + [float(i) for i in range(1, 11)]
        self.dfs = [1.0, 1 / (1 + jpy6m * 0.5)] + dfs

    def df(self, t):
        if t <= 0:
            return 1.0
        ts, ds = self.times, self.dfs
        for i in range(1, len(ts)):
            if t <= ts[i] + 1e-12:
                w = (t - ts[i - 1]) / (ts[i] - ts[i - 1])
                return math.exp((1 - w) * math.log(ds[i - 1]) + w * math.log(ds[i]))
        raise ValueError("10年より先は扱わない")


def df_usd(t):
    return 1 / (1 + USD_RATE * t)


def black_call(F, K, sigma, tau, df):
    s = sigma * math.sqrt(tau)
    d1 = (math.log(F / K) + 0.5 * s * s) / s
    return df * (F * N(d1) - K * N(d1 - s))


class Market:
    def __init__(self, par=PAR, jpy6m=JPY_6M, spot=SPOT, sigma=None, days=0, prev_curve=None):
        self.par, self.jpy6m, self.spot = list(par), jpy6m, spot
        self.sigma = SIGMA if sigma is None else sigma
        self.days = days
        self.curve = Curve(self.par, jpy6m)
        # 経過した日の変動の金利の伸び（前日のカーブの1日の金利で決まる）
        base = prev_curve if prev_curve is not None else self.curve
        self.growth = 1 / base.df(DAY) if days > 0 else 1.0

    def copy(self, **kw):
        m = Market(kw.get("par", self.par), kw.get("jpy6m", self.jpy6m), kw.get("spot", self.spot),
                   kw.get("sigma", self.sigma), kw.get("days", self.days), kw.get("prev_curve", None))
        if "prev_curve" not in kw:
            m.growth = self.growth
        return m


def swap_value(m, notional, fixed, years, receive_fixed):
    s = m.days / 365
    D = m.curve.df
    fixed_pv = sum(notional * fixed * D(k - s) for k in range(1, years + 1))
    float_pv = notional * (m.growth - D(years - s))
    return fixed_pv - float_pv if receive_fixed else float_pv - fixed_pv


def value(trade, m):
    s = m.days / 365
    D = m.curve.df
    if trade == "T1":
        return swap_value(m, 10_000, 0.01826, 7, True)
    if trade == "T2":
        return swap_value(m, 8_000, 0.01866, 3, False)
    if trade == "T3":
        t = 1 - s
        return 32.0 * m.spot * df_usd(t) - 32.0 * 149.34 * D(t)
    if trade == "T4":
        t = 0.5 - s
        return -19.2 * m.spot * df_usd(t) + 19.2 * 152.05 * D(t)
    if trade == "T5":
        t = 1 - s
        F = m.spot * df_usd(t) / D(t)
        return -20.0 * black_call(F, 150.0, m.sigma, (361 - m.days) / 365, D(t))
    raise KeyError(trade)


TRADES = ["T1", "T2", "T3", "T4", "T5"]


def header(title):
    print()
    print(f"==== {title} ====")


def bump_par(m, i, bp):
    """i = 0 は半年、1〜10 は n年。bp だけ上げた市場を返す"""
    if i == 0:
        return m.copy(jpy6m=m.jpy6m + bp * 1e-4)
    par = list(m.par)
    par[i - 1] += bp * 1e-4
    return m.copy(par=par)


def bump_all(m, bp):
    return m.copy(par=[p + bp * 1e-4 for p in m.par], jpy6m=m.jpy6m + bp * 1e-4)


print("⑤「感応度、ヘッジ、損益の説明」数値例の出力（単位は断りがなければ百万円、ドルは百万ドル）")
print("市場の値はすべて仮想のもの（②③④と同じ）。評価日 2026-12-14（月）、翌日 2026-12-15（火）")

M0 = Market()

# ---------------------------------------------------------------
header("0. 前の章の時価の再現")
for t in TRADES:
    v = value(t, M0)
    ok = format(v, ".2f") == format(CH_VALUES[t], ".2f")
    print(f"  {t}: {v:+.2f}（前の章の値 {CH_VALUES[t]:+.2f} -> {'一致' if ok else '不一致'}）")
print(f"  T5 のボラティリティ（ATM、361日に合わせた値）: {SIGMA:.4%}")
tot0 = sum(value(t, M0) for t in TRADES)
print(f"  5取引の合計: {tot0:+.2f}")

# ---------------------------------------------------------------
header("1. 金利を 0.01%（1ベーシス・ポイント）上げたときの時価の変化：T1")
up = bump_all(M0, 1)
v0, v1 = value("T1", M0), value("T1", up)
print("すべての期間の金利（半年の金利と、1〜10年の釣り合う固定金利）を 0.01% ずつ上げ、カーブを作り直して計算し直す")
print(f"  T1 の時価: {v0:+.4f} -> {v1:+.4f}、変化 {v1 - v0:+.4f}")
print(f"  7年の割引の係数: {M0.curve.df(7):.6f} -> {up.curve.df(7):.6f}")
print(f"  目安: 想定元本 10,000 x 0.01% x 係数の合計(1〜7年) 6.6537 = {10_000 * 1e-4 * 6.6537:.4f}（受け取る固定の今の値が減る向き）")
dn = bump_all(M0, -1)
print(f"  0.01% 下げると: {value('T1', dn) - v0:+.4f}（上げたときと符号が逆で、大きさはほぼ同じ）")
for bp in [1, 10, 50, 100]:
    d = value("T1", bump_all(M0, bp)) - v0
    print(f"  {bp:>3}bp 上げ: 変化 {d:+.3f}、1bp あたり {d / bp:+.4f}")

# ---------------------------------------------------------------
header("2. 期間ごとの感応度（グリッド別。各点を 1bp ずつ上げる）")
gps = {t: [] for t in TRADES}
for i in range(11):
    mb = bump_par(M0, i, 1)
    for t in TRADES:
        gps[t].append(value(t, mb) - value(t, M0))
print("点 | " + " | ".join(TRADES) + " | 合計")
for i, name in enumerate(PILLAR_NAMES):
    row = [gps[t][i] for t in TRADES]
    print(f"  {name} | " + " | ".join(f"{x:+.4f}" for x in row) + f" | {sum(row):+.4f}")
print("各点の合計（期間ごとの感応度を足したもの）と、全部を同時に 1bp 上げたとき（平行）:")
par_all = {t: value(t, bump_all(M0, 1)) - value(t, M0) for t in TRADES}
for t in TRADES:
    print(f"  {t}: 足したもの {sum(gps[t]):+.4f}、平行 {par_all[t]:+.4f}")
s_g = sum(sum(gps[t]) for t in TRADES)
s_p = sum(par_all.values())
print(f"  5取引: 足したもの {s_g:+.4f}、平行 {s_p:+.4f}")
print("T1 と T2 を合わせた平行の感応度と、期間ごとの中身:")
print(f"  T1 + T2 の平行: {par_all['T1'] + par_all['T2']:+.4f}")
print("  " + "、".join(f"{PILLAR_NAMES[i]} {gps['T1'][i] + gps['T2'][i]:+.4f}" for i in range(11) if abs(gps['T1'][i] + gps['T2'][i]) > 5e-5))
# 平行でない動き：3年を上げ、7年を下げる
steep = M0.copy(par=[p + (2e-4 if i == 2 else (-2e-4 if i == 6 else 0)) for i, p in enumerate(PAR)])
d12 = value("T1", steep) + value("T2", steep) - value("T1", M0) - value("T2", M0)
print(f"例: 3年を +2bp、7年を -2bp（平行でない動き）にすると、T1 + T2 の時価の変化 {d12:+.4f}")
print(f"  期間ごとの感応度からの見積もり: 3年 {gps['T1'][3] + gps['T2'][3]:+.4f} x 2 + 7年 {gps['T1'][7] + gps['T2'][7]:+.4f} x (-2) = "
      f"{2 * (gps['T1'][3] + gps['T2'][3]) - 2 * (gps['T1'][7] + gps['T2'][7]):+.4f}")
print(f"  平行の感応度だけからの見積もり: 平均の動き 0bp x {par_all['T1'] + par_all['T2']:+.4f} = 0")
# 比べ方：ゼロレートを動かす場合（参考）
print("参考: 動かす金利の選び方で、期間ごとの感応度の形は変わる（釣り合う固定金利を動かすか、ゼロレートを動かすか）")


def bump_zero(m, k, bp):
    """k年（1〜7）のゼロレート（連続複利）だけを bp 上げたカーブで T1 を評価（その点の係数だけ変える）"""
    c = m.curve
    i = c.times.index(float(k))
    t = c.times[i]
    c2 = Curve(m.par, m.jpy6m)
    c2.dfs[i] = c.dfs[i] * math.exp(-bp * 1e-4 * t)
    mm = m.copy()
    mm.curve = c2
    return mm


z = [value("T1", bump_zero(M0, k, 1)) - value("T1", M0) for k in range(1, 8)]
print("  T1、ゼロレート（係数の点）を 1bp: " + "、".join(f"{k}年 {z[k - 1]:+.4f}" for k in range(1, 8)) + f"、合計 {sum(z):+.4f}")
print("  T1、釣り合う固定金利を 1bp: " + "、".join(f"{k}年 {gps['T1'][k]:+.4f}" for k in range(1, 8)) + f"、合計 {sum(gps['T1'][1:8]):+.4f}")

# ---------------------------------------------------------------
header("3. 為替とオプションの感応度（デルタ、ガンマ、ベガ、セータ）")


def fx_delta(t, m, h=0.01):
    return (value(t, m.copy(spot=m.spot + h)) - value(t, m.copy(spot=m.spot - h))) / (2 * h)


def fx_gamma(t, m, h=1.0):
    return (value(t, m.copy(spot=m.spot + h)) - 2 * value(t, m) + value(t, m.copy(spot=m.spot - h))) / (h * h)


def vega(t, m, h=0.001):
    return (value(t, m.copy(sigma=m.sigma + h)) - value(t, m.copy(sigma=m.sigma - h))) / (2 * h) * 0.01


def next_day(m):
    return Market(m.par, m.jpy6m, m.spot, m.sigma, days=m.days + 1, prev_curve=m.curve)


delta = {t: fx_delta(t, M0) for t in TRADES}
gamma = {t: fx_gamma(t, M0) for t in TRADES}
vg = {t: vega(t, M0) for t in TRADES}
M1u = next_day(M0)
theta = {t: value(t, M1u) - value(t, M0) for t in TRADES}
print("デルタ = 今の為替が 1円動いたときの時価の変化（百万円）。数字はドルの量（百万ドル）としても読める")
print("ガンマ = 今の為替が 1円動いたときのデルタの変化。ベガ = ボラティリティ 1ポイント（1%）あたりの時価の変化")
print("セータ = 市場が変わらずに1日たったときの時価の変化")
print("取引 | デルタ | ガンマ | ベガ | セータ")
for t in TRADES:
    print(f"  {t} | {delta[t]:+.4f} | {gamma[t]:+.5f} | {vg[t]:+.4f} | {theta[t]:+.4f}")
print(f"  合計 | {sum(delta.values()):+.4f} | {sum(gamma.values()):+.5f} | {sum(vg.values()):+.4f} | {sum(theta.values()):+.4f}")
# T3 の目安
print(f"T3 のデルタの目安: 3,200万ドル x ドルの1年の割引の係数 {df_usd(1):.6f} = {32 * df_usd(1):.4f}")
print(f"T4 のデルタの目安: -1,920万ドル x ドルの半年の割引の係数 {df_usd(0.5):.6f} = {-19.2 * df_usd(0.5):.4f}")
# T5 の式
D1 = M0.curve.df(1)
F = SPOT * df_usd(1) / D1
tau = 361 / 365
sd = SIGMA * math.sqrt(tau)
d1 = (math.log(F / 150) + 0.5 * sd * sd) / sd
print(f"T5 のデルタの式: -2,000万ドル x ドルの1年の割引の係数 x N(d1) = -20 x {df_usd(1):.6f} x {N(d1):.4f} = {-20 * df_usd(1) * N(d1):.4f}")
print(f"  （フォワード {F:.4f}円、d1 = {d1:.4f}）")
print("T5 のデルタは、今の為替によって変わる（ガンマ）:")
print("今の為替 | T5 の時価 | T5 のデルタ")
for sp in [146.25, 151.25, 156.25, 161.25, 166.25]:
    mm = M0.copy(spot=sp)
    print(f"  {sp:.2f}円 | {value('T5', mm):+.2f} | {fx_delta('T5', mm):+.4f}")
print("T5 のセータの中身（1日で値打ちが減る分）:")
print(f"  時価 {value('T5', M0):+.4f} -> 翌日 {value('T5', M1u):+.4f}、変化 {theta['T5']:+.4f}")

# ---------------------------------------------------------------
header("4. デルタヘッジ：T5 の為替の動きを、ドルを買う為替予約で打ち消す")
FWD0 = SPOT * df_usd(1) / M0.curve.df(1)
hf = -delta["T5"] / df_usd(1)


def hedge_value(m, amount=None):
    """受渡日 2027-12-14 にドルを買う為替予約（約定レートは 12-14 のフォワード）。銀行のドル買い"""
    a = hf if amount is None else amount
    t = 1 - m.days / 365
    return a * m.spot * df_usd(t) - a * FWD0 * m.curve.df(t)


print(f"銀行は T5 のデルタ {delta['T5']:+.4f} を打ち消すため、T5 と同じ受渡日（2027-12-14）にドルを買う為替予約を結ぶ")
print(f"  約定レートは今のフォワード {FWD0:.4f}円（結んだ時の時価は {hedge_value(M0):+.4f}）")
print(f"  量 = -T5 のデルタ / ドルの1年の割引の係数 = {-delta['T5']:.4f} / {df_usd(1):.6f} = {hf:.4f} 百万ドル（約{hf * 100:.0f}万ドル）")
print(f"  = 2,000万ドル x N(d1) {N(d1):.4f} = {20 * N(d1):.4f}")
print(f"  予約のデルタ {fx_delta('T5', M0) * 0 + (hedge_value(M0.copy(spot=SPOT + 0.01)) - hedge_value(M0.copy(spot=SPOT - 0.01))) / 0.02:+.4f}（T5 と打ち消し合う）")
print("為替が一瞬で動いたとき（日はたたない）:")
print("動き | T5 の時価の変化 | 為替予約の時価の変化 | 合計 | ガンマからの見積もり (1/2) x ガンマ x 動き^2")
for ds in [-5, -1, 1, 5]:
    mm = M0.copy(spot=SPOT + ds)
    dv = value("T5", mm) - value("T5", M0)
    hp = hedge_value(mm) - hedge_value(M0)
    print(f"  {ds:+d}円 | {dv:+.4f} | {hp:+.4f} | {dv + hp:+.4f} | {0.5 * gamma['T5'] * ds * ds:+.4f}")
print("ヘッジしない場合（T5 だけ）とデルタだけの見積もり:")
for ds in [-5, -1, 1, 5]:
    dv = value("T5", M0.copy(spot=SPOT + ds)) - value("T5", M0)
    print(f"  {ds:+d}円: 実際 {dv:+.4f}、デルタだけ {delta['T5'] * ds:+.4f}、デルタとガンマ {delta['T5'] * ds + 0.5 * gamma['T5'] * ds * ds:+.4f}")
M1u_ = next_day(M0)
th_h = hedge_value(M1u_) - hedge_value(M0)
print("1日たったとき（市場は変わらない）:")
print(f"  T5 のセータ {theta['T5']:+.4f}、為替予約のセータ {th_h:+.4f}、合計 {theta['T5'] + th_h:+.4f}")
# T5 のセータの中身
mm = M0.copy()
F0 = FWD0
D1_ = M0.curve.df(1)
v_tau = -20.0 * black_call(F0, 150.0, SIGMA, 360 / 365, D1_)
print(f"  T5 のセータの中身: 満期までの期間だけ1日縮める（フォワードと割引は同じ）と {v_tau - value('T5', M0):+.4f}、"
      f"残り（フォワードが今の為替に1日分近づく、割引が1日分減る）{theta['T5'] - (v_tau - value('T5', M0)):+.4f}")
print("1日たって為替が動いたとき（ヘッジは同じ）:")
for ds in [0, -1, 1, -2, 2]:
    m1 = next_day(M0).copy(spot=SPOT + ds)
    dv = value("T5", m1) - value("T5", M0)
    hp = hedge_value(m1) - hedge_value(M0)
    print(f"  {ds:+d}円: T5 {dv:+.4f}、為替予約 {hp:+.4f}、合計 {dv + hp:+.4f}")
th_tot = theta["T5"] + th_h
be = math.sqrt(2 * th_tot / -gamma["T5"])
print(f"損益がほぼ0になる1日の動き: (1/2) x |ガンマ| x 動き^2 = ヘッジ込みのセータ -> 動き = sqrt(2 x {th_tot:.4f} / {-gamma['T5']:.5f}) = {be:.2f}円")
print(f"  年あたりのボラティリティ {SIGMA:.3%} を1日に直すと: 156.25 x {SIGMA:.5f} x sqrt(1/365) = {SPOT * SIGMA * math.sqrt(1 / 365):.2f}円")
mm5 = M0.copy(spot=SPOT + 5)
d5 = fx_delta("T5", mm5)
h5 = (hedge_value(mm5.copy(spot=SPOT + 5.01)) - hedge_value(mm5.copy(spot=SPOT + 4.99))) / 0.02
print(f"為替が +5円動いた後: T5 のデルタ {d5:+.4f}、為替予約のデルタ {h5:+.4f}、合計 {d5 + h5:+.4f}。"
      f"ヘッジを保つには、予約で {-(d5 + h5) / df_usd(1):+.4f} 百万ドル買い足す")

# ---------------------------------------------------------------
header("5. 損益の説明：12-14 から 12-15 への時価の変化を、感応度で説明する")
moves_bp = [1, 1, 1, 2, 2, 3, 3, 4, 4, 4, 4]   # 半年、1〜10年
dS = 1.00
dsig = 0.003
print("12-15 の市場（仮想）: 今の為替 156.25 -> 157.25円（+1.00円）、ボラティリティ +0.30ポイント、")
print("  円の金利（bp）: " + "、".join(f"{PILLAR_NAMES[i]} +{moves_bp[i]}" for i in range(11)) + "、ドルの金利は変わらない")
M1 = Market([p + moves_bp[i + 1] * 1e-4 for i, p in enumerate(PAR)], JPY_6M + moves_bp[0] * 1e-4,
            SPOT + dS, SIGMA + dsig, days=1, prev_curve=M0.curve)
print("取引 | 12-14 の時価 | 12-15 の時価 | 変化（計算し直した値）")
full = {}
for t in TRADES:
    a, b = value(t, M0), value(t, M1)
    full[t] = b - a
    print(f"  {t} | {a:+.2f} | {b:+.2f} | {b - a:+.4f}")
print(f"  合計 | {sum(value(t, M0) for t in TRADES):+.2f} | {sum(value(t, M1) for t in TRADES):+.2f} | {sum(full.values()):+.4f}")
print("感応度による説明（12-14 に計算した感応度 x 動き）:")
print("取引 | 1日の経過（セータ） | 円の金利（期間ごと） | 為替（デルタ） | 為替（ガンマ） | ボラティリティ（ベガ） | 説明の合計 | 計算し直した変化 | 説明できない残り")
tot = [0.0] * 8
for t in TRADES:
    ir = sum(gps[t][i] * moves_bp[i] for i in range(11))
    dl = delta[t] * dS
    gm = 0.5 * gamma[t] * dS * dS
    vv = vg[t] * dsig * 100
    th = theta[t]
    ex = th + ir + dl + gm + vv
    res = full[t] - ex
    vals = [th, ir, dl, gm, vv, ex, full[t], res]
    tot = [x + y for x, y in zip(tot, vals)]
    print(f"  {t} | " + " | ".join(f"{x:+.4f}" for x in vals))
print("  合計 | " + " | ".join(f"{x:+.4f}" for x in tot))
print("平行の感応度だけで金利の動きを説明した場合（全期間の平均の動き）:")
avg = sum(moves_bp) / len(moves_bp)
for t in ["T1", "T2"]:
    ir = sum(gps[t][i] * moves_bp[i] for i in range(11))
    print(f"  {t}: 期間ごと {ir:+.4f}、平行 {par_all[t]:+.4f} x 平均 {avg:.2f}bp = {par_all[t] * avg:+.4f}、外れ（平行 - 期間ごと）{par_all[t] * avg - ir:+.4f}")
print(f"  1日の変動の金利（12-14 のカーブの1日分、単利の年率）: {(1 / M0.curve.df(DAY) - 1) * 365:.4%}")
ir5 = sum(gps["T5"][i] * moves_bp[i] for i in range(11))
ng = theta["T5"] + ir5 + delta["T5"] * dS + vg["T5"] * dsig * 100
print(f"T5 でガンマを入れない場合: 説明の合計 {ng:+.4f}、残り {full['T5'] - ng:+.4f}")
# 大きく動いた日
M1b = Market([p + moves_bp[i + 1] * 1e-4 for i, p in enumerate(PAR)], JPY_6M + moves_bp[0] * 1e-4,
             SPOT + 5.0, SIGMA + 0.02, days=1, prev_curve=M0.curve)
dv = value("T5", M1b) - value("T5", M0)
ex = theta["T5"] + ir5 + delta["T5"] * 5 + 0.5 * gamma["T5"] * 25 + vg["T5"] * 2
print(f"大きく動いた日（仮定: 為替 +5円、ボラティリティ +2ポイント、円の金利は12-15 と同じ動き）の T5: 計算し直した変化 {dv:+.4f}、説明 {ex:+.4f}、残り {dv - ex:+.4f}")
vanna = ((vega("T5", M0.copy(spot=SPOT + 0.5)) - vega("T5", M0.copy(spot=SPOT - 0.5))))
print(f"  残りの主な理由: 為替が動くとベガも変わる（為替 +1円でベガ {vanna:+.4f} の変化）。為替とボラティリティが同時に大きく動くと、別々の感応度の和では足りない")

# ---------------------------------------------------------------
header("6. 時価は正しいか：独立した検証と評価の調整")
sig_ind = 0.1020
v_desk = value("T5", M0)
v_ind = value("T5", M0.copy(sigma=sig_ind))
print(f"フロントが使ったボラティリティ {SIGMA:.3%}、ミドルが別の入手先（仮定）から集めた値 {sig_ind:.2%}")
print(f"  T5 の時価: フロント {v_desk:+.2f}、ミドルの値で計算し直すと {v_ind:+.2f}、差 {v_ind - v_desk:+.2f}")
print(f"  ベガからの見積もり: {vg['T5']:+.4f} x {(sig_ind - SIGMA) * 100:.3f} = {vg['T5'] * (sig_ind - SIGMA) * 100:+.2f}")
half_vol = 0.0025
res_t5 = abs(vg["T5"]) * half_vol * 100
print(f"気配の幅の調整（仮定: ボラティリティの買いと売りの気配の幅 0.50ポイント、半分 {half_vol * 100:.2f}）: ")
print(f"  T5 を手じまうには、売ったコールを買い戻す。買う側の気配は真ん中より {half_vol * 100:.2f} ポイント高い -> |ベガ| {abs(vg['T5']):.4f} x {half_vol * 100:.2f} = {res_t5:.2f}")
half_bp = 0.25
res_t1 = abs(gps["T1"][7]) * half_bp
print(f"  T1（仮定: 7年のスワップの気配の幅 0.5bp、半分 {half_bp}bp）: |7年の感応度| {abs(gps['T1'][7]):.4f} x {half_bp} = {res_t1:.2f}")

# ---------------------------------------------------------------
header("7. 付録のコードの確認値")
print(f"  T1 の平行の感応度 {par_all['T1']:+.4f}、T5 のデルタ {delta['T5']:+.4f}、ガンマ {gamma['T5']:+.5f}、ベガ {vg['T5']:+.4f}、セータ {theta['T5']:+.4f}")
