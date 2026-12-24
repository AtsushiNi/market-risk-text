"""⑥「VaR と ES」の数値例。標準ライブラリだけ（math、random、statistics、datetime）。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円（ドルは百万ドル）。

市場の値はすべて仮想のもので、実際の市場の値ではない（②〜⑤と同じ）。過去の値動きも、
このスクリプトが乱数の種を決めて作った仮想のもの。何度実行しても同じ値になる。
単純化（BRIEF.md の「単純化」）:
- 時価の計算は⑤と同じ（円のカーブは半年の金利と1〜10年の釣り合う固定金利から作り、方法 B でつなぐ）。
- ⑤と違い、ドルの金利（期間によらず1つ、単利）も動かす。
- ボラティリティのリスクファクターは「1年の ATM」1つ。T5 のボラティリティ（9.997%）は、
  1年の ATM と同じ幅（ポイント）だけ動くとする。スマイルは使わない。
- シナリオは今日の市場に一瞬で当てる（1日たつ分のセータは入れない）。
- 営業日は月〜金。祝日は除かない。
"""

import math
import random
import datetime as dt
from statistics import NormalDist, mean, pstdev

N = NormalDist().cdf
Z99 = NormalDist().inv_cdf(0.99)
Z975 = NormalDist().inv_cdf(0.975)

# ---------------------------------------------------------------
# 今日の市場（評価日 2026-12-14。②〜⑤と同じ）
# ---------------------------------------------------------------
PAR = [0.0090, 0.0100, 0.0110, 0.0120, 0.0130,
       0.0138, 0.0145, 0.0152, 0.0158, 0.0165]   # 1〜10年
JPY_6M = 0.0085
SPOT = 156.25
USD_RATE = 0.036
ATM1Y = 0.100
ATM_TENORS = [1 / 12, 0.25, 0.5, 1.0, 2.0]
ATM_VOLS = [0.090, 0.094, 0.097, 0.100, 0.103]
CH_VALUES = {"T1": 250.18, "T2": -180.10, "T3": 90.00, "T4": -39.95, "T5": -141.56}
TRADES = ["T1", "T2", "T3", "T4", "T5"]
PILLARS = [0.5] + [float(i) for i in range(1, 11)]
PILLAR_NAMES = ["半年"] + [f"{i}年" for i in range(1, 11)]
FACTORS = [f"円 {n}" for n in PILLAR_NAMES] + ["ドル円の為替", "ドルの金利", "ボラティリティ"]
NF = len(FACTORS)   # 14
I_FX, I_USD, I_VOL = 11, 12, 13


def interp_vol_atm_B(t):
    ts, vs = ATM_TENORS, ATM_VOLS
    for i in range(1, len(ts)):
        if t <= ts[i]:
            t0, t1, v0, v1 = ts[i - 1], ts[i], vs[i - 1], vs[i]
            w = (t - t0) / (t1 - t0)
            var = v0 * v0 * t0 + w * (v1 * v1 * t1 - v0 * v0 * t0)
            return math.sqrt(var / t)


SIGMA5 = interp_vol_atm_B(361 / 365)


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


def black_call(F, K, sigma, tau, df):
    s = sigma * math.sqrt(tau)
    d1 = (math.log(F / K) + 0.5 * s * s) / s
    return df * (F * N(d1) - K * N(d1 - s))


class Market:
    def __init__(self, par=PAR, jpy6m=JPY_6M, spot=SPOT, usd=USD_RATE, sigma=SIGMA5):
        self.par, self.jpy6m, self.spot, self.usd, self.sigma = list(par), jpy6m, spot, usd, sigma
        self.curve = Curve(self.par, jpy6m)

    def df_usd(self, t):
        return 1 / (1 + self.usd * t)


def swap_value(m, notional, fixed, years, receive_fixed):
    D = m.curve.df
    fixed_pv = sum(notional * fixed * D(k) for k in range(1, years + 1))
    float_pv = notional * (1 - D(years))
    return fixed_pv - float_pv if receive_fixed else float_pv - fixed_pv


def value(trade, m):
    D = m.curve.df
    if trade == "T1":
        return swap_value(m, 10_000, 0.01826, 7, True)
    if trade == "T2":
        return swap_value(m, 8_000, 0.01866, 3, False)
    if trade == "T3":
        return 32.0 * m.spot * m.df_usd(1) - 32.0 * 149.34 * D(1)
    if trade == "T4":
        return -19.2 * m.spot * m.df_usd(0.5) + 19.2 * 152.05 * D(0.5)
    if trade == "T5":
        F = m.spot * m.df_usd(1) / D(1)
        return -20.0 * black_call(F, 150.0, m.sigma, 361 / 365, D(1))
    raise KeyError(trade)


M0 = Market()
V0 = {t: value(t, M0) for t in TRADES}


def shocked(m, x):
    """x は14個のリスクファクターの動き。金利は bp、為替は対数の変化（相対）、ボラティリティはポイント。"""
    return Market(par=[p + x[i + 1] * 1e-4 for i, p in enumerate(m.par)],
                  jpy6m=m.jpy6m + x[0] * 1e-4,
                  spot=m.spot * math.exp(x[I_FX]),
                  usd=m.usd + x[I_USD] * 1e-4,
                  sigma=m.sigma + x[I_VOL] * 0.01)


def pl(x, trades=TRADES):
    ms = shocked(M0, x)
    return sum(value(t, ms) - V0[t] for t in trades)


def pl_by_trade(x):
    ms = shocked(M0, x)
    return {t: value(t, ms) - V0[t] for t in TRADES}


def header(title):
    print()
    print(f"==== {title} ====")


# ---------------------------------------------------------------
# 仮想の過去の値動き（500日分の変化。2年分）
# ---------------------------------------------------------------
def make_dates(end, n):
    ds, d = [], end
    while len(ds) < n:
        if d.weekday() < 5:
            ds.append(d)
        d -= dt.timedelta(days=1)
    return ds[::-1]


ND = 500
DATES = make_dates(dt.date(2026, 12, 14), ND + 1)   # 501日の終値。変化は500個
rng = random.Random(15)


def t4():
    """自由度4の t 分布を、分散1にそろえたもの（正規分布より大きな動きが出やすい）"""
    z = rng.gauss(0, 1)
    c = sum(rng.gauss(0, 1) ** 2 for _ in range(4))
    return z / math.sqrt(c / 4) / math.sqrt(2.0)


# 荒れた時期（古い方の1年の中）。変化の番号で 70〜189（120日）
STRESS = range(70, 190)

CHANGES = []   # 各日の14個の変化
vol_level, vol_path = 10.0, []
for k in range(ND):
    s = 3.0 if k in STRESS else 1.0
    # 共通の要因を作る（相関を持たせる）
    zl, zs, zf, zv, zu = (t4() for _ in range(5))
    level = 1.6 * s * zl
    slope = 0.7 * s * zs
    fx = 0.0055 * s * (0.95 * zf - 0.31 * zl)                       # 円の金利が上がると円高（ドル円が下がる）
    usd = 3.0 * s * (0.3 * zf + 0.954 * zu)                          # ドルの金利が上がるとドル高
    # ボラティリティは水準に引き戻される（荒れた時期は 14% に向かう）
    target = 14.0 if k in STRESS else 10.0
    dv = 0.04 * (target - vol_level) + 0.17 * s * (-0.55 * zf + 0.835 * zv)   # 円高のときボラティリティが上がる
    vol_level += dv
    x = []
    for j, tau in enumerate(PILLARS):
        w = 0.5 + 0.5 * min(tau, 7.0) / 7.0
        drift = 0.06 * max(0.0, 1.5 - tau / 4)                       # 短い期間ほど少しずつ上がってきた
        x.append(level * w + slope * (tau - 4) / 6 + 0.3 * rng.gauss(0, 1) + drift)
    x += [fx, usd, dv]
    CHANGES.append(x)

# 為替は2年で一方向に大きく動かないよう、変化の平均を引く（形は変えない）
_m = mean(c[I_FX] for c in CHANGES)
for c in CHANGES:
    c[I_FX] -= _m

# 終値の列（今日から逆にたどる）
LEVELS = [None] * (ND + 1)
LEVELS[ND] = [JPY_6M * 1e4] + [p * 1e4 for p in PAR] + [math.log(SPOT), USD_RATE * 1e4, ATM1Y * 100]
for k in range(ND - 1, -1, -1):
    LEVELS[k] = [LEVELS[k + 1][i] - CHANGES[k][i] for i in range(NF)]

RECENT = list(range(ND - 250, ND))   # 直近250日の変化
OLDER = list(range(0, 250))


def quantile_loss(pls, conf, rule):
    """pls は損益の並び（損はマイナス）。VaR を損の大きさ（プラスの数）で返す"""
    s = sorted(pls)
    n = len(s)
    k = n * (1 - conf)        # 250日・99%なら2.5
    if rule == "2番目":
        return -s[1]
    if rule == "3番目":
        return -s[2]
    if rule == "補間":
        lo = math.floor(k)
        w = k - lo
        return -((1 - w) * s[lo - 1] + w * s[lo])
    raise KeyError(rule)


def es_loss(pls, conf):
    """悪い方から n(1-conf) 日分の平均（端は割合で入れる）"""
    s = sorted(pls)
    k = len(s) * (1 - conf)
    whole = math.floor(k)
    tot = sum(s[:whole]) + (k - whole) * s[whole]
    return -tot / k


def fmt(v):
    return f"{v:+.2f}"


print("⑥「VaR と ES」数値例の出力（単位は断りがなければ百万円）")
print("市場の値と過去の値動きは、すべて仮想のもの。評価日 2026-12-14（月）")

# ---------------------------------------------------------------
header("0. 今日の時価（⑤と同じ値）")
for t in TRADES:
    ok = format(V0[t], ".2f") == format(CH_VALUES[t], ".2f")
    print(f"  {t}: {V0[t]:+.2f}（{'一致' if ok else '不一致'}）")
print(f"  5取引の合計: {sum(V0.values()):+.2f}")

# ---------------------------------------------------------------
header("1. 過去の値動き（仮想）の概要")
print(f"  終値の日数 {ND + 1}（{DATES[0]} 〜 {DATES[-1]}）、変化の数 {ND}")
print(f"  直近250日の変化: {DATES[ND - 250 + 1]} 〜 {DATES[ND]}（の各日の前日からの変化）")
print(f"  古い方の250日: {DATES[1]} 〜 {DATES[250]}")
print(f"  荒れた時期（仮想）: {DATES[STRESS[0] + 1]} 〜 {DATES[STRESS[-1] + 1]}")
print("1日の変化の標準偏差（金利は bp、為替は %、ボラティリティはポイント）:")
for name, idx in [("直近250日", RECENT), ("古い方の250日", OLDER)]:
    sd = [pstdev([CHANGES[k][i] for k in idx]) for i in range(NF)]
    print(f"  {name}: 半年 {sd[0]:.2f}、3年 {sd[3]:.2f}、7年 {sd[7]:.2f}、10年 {sd[10]:.2f}、"
          f"為替 {sd[I_FX] * 100:.3f}%、ドルの金利 {sd[I_USD]:.2f}、ボラティリティ {sd[I_VOL]:.3f}")
lv = LEVELS
print(f"  半年の金利の水準: 2年前 {lv[0][0] / 100:.3f}%、1年前 {lv[250][0] / 100:.3f}%、今日 {lv[ND][0] / 100:.3f}%")
print(f"  7年の金利の水準: 2年前 {lv[0][7] / 100:.3f}%、1年前 {lv[250][7] / 100:.3f}%、今日 {lv[ND][7] / 100:.3f}%")
print(f"  1年の ATM のボラティリティ: 2年前 {lv[0][I_VOL]:.2f}%、1年前 {lv[250][I_VOL]:.2f}%、今日 {lv[ND][I_VOL]:.2f}%")
print(f"  荒れた時期の1年の ATM のボラティリティの最高: {max(lv[k][I_VOL] for k in range(ND + 1)):.2f}%")

# 相関（直近250日）
def corr(a, b):
    ma, mb = mean(a), mean(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / len(a)
    return cov / (pstdev(a) * pstdev(b))


col = lambda i, idx: [CHANGES[k][i] for k in idx]
print("相関（直近250日）:")
print(f"  円 3年と7年 {corr(col(3, RECENT), col(7, RECENT)):+.2f}、円 7年と為替 {corr(col(7, RECENT), col(I_FX, RECENT)):+.2f}、"
      f"為替とボラティリティ {corr(col(I_FX, RECENT), col(I_VOL, RECENT)):+.2f}、為替とドルの金利 {corr(col(I_FX, RECENT), col(I_USD, RECENT)):+.2f}")

# ---------------------------------------------------------------
header("2. リスクファクターと、取引ごとにどれに反応するか")
print(f"  リスクファクターは {NF} 個: " + "、".join(FACTORS))
print("  動きの測り方: 円とドルの金利は差（bp）、為替は比（対数の変化）、ボラティリティは差（ポイント）")
base = [0.0] * NF
print("  取引ごとの、1単位の動き（金利 1bp、為替 1%、ボラティリティ 1ポイント）への時価の変化（計算し直し）:")
SENS = {}
for i, f in enumerate(FACTORS):
    x = [0.0] * NF
    h = 0.01 if i == I_FX else 1.0
    x[i] = h
    up = pl_by_trade(x)
    x[i] = -h
    dn = pl_by_trade(x)
    SENS[i] = {t: (up[t] - dn[t]) / 2 for t in TRADES}
for i, f in enumerate(FACTORS):
    row = SENS[i]
    if max(abs(v) for v in row.values()) < 0.005:
        continue
    print(f"  {f}: " + "、".join(f"{t} {row[t]:+.3f}" for t in TRADES if abs(row[t]) >= 0.0005)
          + f"、合計 {sum(row.values()):+.3f}")
print("  相対の変化と差の変化（日本のマイナス金利の時期の話）:")
r_old, r_now = 0.05, 0.85
print(f"  例: 半年の金利が 0.05% から 0.06% に上がった日。差では +1bp。比では +{(0.06 / 0.05 - 1) * 100:.0f}%。"
      f"比のまま今日の {r_now:.2f}% に当てると +{r_now * (0.06 / 0.05 - 1) * 100:.1f}bp")
print("  金利が 0 やマイナスだと、比は計算できないか、向きが逆になる")

# ---------------------------------------------------------------
header("3. ヒストリカル法：直近250日の変化を今日の取引に当てる")
HS = {k: pl(CHANGES[k]) for k in range(ND)}
HS_T = {k: pl_by_trade(CHANGES[k]) for k in range(ND)}
pls = [HS[k] for k in RECENT]
srt = sorted(RECENT, key=lambda k: HS[k])
print(f"  シナリオ 250 個。損益の平均 {mean(pls):+.2f}、標準偏差 {pstdev(pls):.2f}、"
      f"最も悪い {min(pls):+.2f}、最も良い {max(pls):+.2f}")
print("  悪い方から10日（日付は過去の値動きの日。損益は今日の取引にその動きを当てたもの）:")
for r, k in enumerate(srt[:10], 1):
    x = CHANGES[k]
    tr = HS_T[k]
    print(f"   {r:>2}. {DATES[k + 1]} 損益 {HS[k]:+.2f}（T1 {tr['T1']:+.2f}、T2 {tr['T2']:+.2f}、"
          f"為替の3取引 {tr['T3'] + tr['T4'] + tr['T5']:+.2f}） 動き: 3年 {x[3]:+.1f}bp、7年 {x[7]:+.1f}bp、"
          f"為替 {x[I_FX] * 100:+.2f}%、ボラ {x[I_VOL]:+.2f}pt、ドル金利 {x[I_USD]:+.1f}bp")
print("  99% の VaR（250日のうち悪い方から 2.5番目。決め方で値が変わる）:")
for rule in ["2番目", "3番目", "補間"]:
    print(f"    {rule}: {quantile_loss(pls, 0.99, rule):.2f}")
VAR99 = quantile_loss(pls, 0.99, "3番目")
ES975 = es_loss(pls, 0.975)
print(f"  この章で使う決め方: 悪い方から3番目 -> VaR {VAR99:.2f}")
print(f"  97.5% の ES（悪い方から 6.25日分の平均）: {ES975:.2f}")
print(f"  99% の ES（悪い方から 2.5日分の平均）: {es_loss(pls, 0.99):.2f}")
print(f"  参考: 97.5% の VaR（3番目と同じ決め方で、悪い方から7番目）: {-sorted(pls)[6]:.2f}")
print("  損益の分布（図用。5刻みの区間ごとの日数）:")
bins = {}
for v in pls:
    b = math.floor(v / 5) * 5
    bins[b] = bins.get(b, 0) + 1
print("   " + "、".join(f"[{b},{b + 5}) {bins[b]}" for b in sorted(bins)))
print("  損益の並び（図用。小さい順）: " + " ".join(f"{v:.2f}" for v in sorted(pls)))

# 取引ごと、リスクの種類ごと
print("取引ごとに単独で測った VaR（3番目）と、合わせた VaR:")
alone = {}
for t in TRADES:
    alone[t] = quantile_loss([HS_T[k][t] for k in RECENT], 0.99, "3番目")
    print(f"  {t} だけ: {alone[t]:.2f}")
print(f"  単独の合計: {sum(alone.values()):.2f}、5取引を合わせた VaR: {VAR99:.2f}")
t12 = quantile_loss([HS_T[k]['T1'] + HS_T[k]['T2'] for k in RECENT], 0.99, "3番目")
fx3 = quantile_loss([HS_T[k]['T3'] + HS_T[k]['T4'] + HS_T[k]['T5'] for k in RECENT], 0.99, "3番目")
print(f"  T1 + T2（円の金利スワップ）: {t12:.2f}、T3 + T4 + T5（ドル円の3取引）: {fx3:.2f}")


def only(x, keep):
    return [v if i in keep else 0.0 for i, v in enumerate(x)]


IRJ = set(range(11))
print("リスクファクターの種類ごと（ほかのファクターを止めて当てる）:")
cls = {"円の金利": IRJ, "為替": {I_FX}, "ドルの金利": {I_USD}, "ボラティリティ": {I_VOL}}
cv = {}
for name, keep in cls.items():
    cv[name] = quantile_loss([pl(only(CHANGES[k], keep)) for k in RECENT], 0.99, "3番目")
    print(f"  {name}だけ: {cv[name]:.2f}")
print(f"  種類ごとの合計: {sum(cv.values()):.2f}、すべて同時: {VAR99:.2f}")

# ---------------------------------------------------------------
header("4. 分散共分散法（感応度と、変化の標準偏差・相関から）")
# 感応度：1bp、為替1%（比）、ボラ1pt あたり。ファクターの単位をそろえる
S = [sum(SENS[i].values()) for i in range(NF)]
X = [[CHANGES[k][i] / (0.01 if i == I_FX else 1.0) for i in range(NF)] for k in RECENT]   # 為替は %
mu = [mean(c) for c in zip(*X)]
COV = [[sum((r[i] - mu[i]) * (r[j] - mu[j]) for r in X) / len(X) for j in range(NF)] for i in range(NF)]
var_p = sum(S[i] * COV[i][j] * S[j] for i in range(NF) for j in range(NF))
sig = math.sqrt(var_p)
print(f"  ポートフォリオの1日の損益の標準偏差: {sig:.2f}")
print(f"  99% の VaR = 2.326 x 標準偏差 = {Z99 * sig:.2f}（ヒストリカル法 {VAR99:.2f}）")
print(f"  97.5% の ES（正規分布なら 2.338 x 標準偏差）= {NormalDist().pdf(Z975) / 0.025 * sig:.2f}")
# 相関を無視したら
indep = math.sqrt(sum((S[i] ** 2) * COV[i][i] for i in range(NF)))
sumabs = sum(abs(S[i]) * math.sqrt(COV[i][i]) for i in range(NF))
signed = abs(sum(S[i] * math.sqrt(COV[i][i]) for i in range(NF)))
print(f"  相関をすべて 0 とした場合: {Z99 * indep:.2f}、相関をすべて +1 とした場合: {Z99 * signed:.2f}、"
      f"打ち消しをまったく認めない場合（感応度 x 標準偏差の絶対値の和）: {Z99 * sumabs:.2f}")
# T1 + T2 の金利の部分
def sub_var(idx_set, trades):
    s = [sum(SENS[i][t] for t in trades) if i in idx_set else 0.0 for i in range(NF)]
    return Z99 * math.sqrt(sum(s[i] * COV[i][j] * s[j] for i in range(NF) for j in range(NF)))


print(f"  T1 + T2: {sub_var(IRJ, ['T1', 'T2']):.2f}（ヒストリカル法 {t12:.2f}）")
print(f"  T3 + T4 + T5: {sub_var(set(range(NF)), ['T3', 'T4', 'T5']):.2f}（ヒストリカル法 {fx3:.2f}）")
t5_hs = alone["T5"]
print(f"  T5 だけ: {sub_var(set(range(NF)), ['T5']):.2f}（ヒストリカル法 {t5_hs:.2f}）")
# 為替が大きく動いた日：デルタだけの見積もりと計算し直し
print("  為替だけが動いた場合の、ドル円の3取引の損益（デルタだけの見積もり と 計算し直し）:")
for pct in [-3, -2, -1, 1, 2, 3]:
    x = [0.0] * NF
    x[I_FX] = math.log(1 + pct / 100)
    full = pl(x, ["T3", "T4", "T5"])
    lin = S[I_FX] * pct
    print(f"    {pct:+d}%（{SPOT * (1 + pct / 100):.2f}円）: デルタだけ {lin:+.2f}、計算し直し {full:+.2f}")
# 為替の部分だけ（為替とボラだけ動かしたときのヒストリカル法と分散共分散法）
fxv_hs = quantile_loss([pl(only(CHANGES[k], {I_FX})) for k in RECENT], 0.99, "3番目")
fxv_vc = Z99 * abs(S[I_FX]) * math.sqrt(COV[I_FX][I_FX])
print(f"  為替だけの VaR: 分散共分散法 {fxv_vc:.2f}、ヒストリカル法 {fxv_hs:.2f}")
# 太い裾
fxr = [CHANGES[k][I_FX] for k in RECENT]
sdx = pstdev(fxr)
sdp = pstdev(pls)
print(f"  直近250日のヒストリカル法の損益で、標準偏差 {sdp:.2f} の 2.326倍（{Z99 * sdp:.2f}）を超えて損をした日: "
      f"{sum(1 for v in pls if v < -Z99 * sdp)} 日（正規分布なら 2.5日）、3倍（{3 * sdp:.2f}）を超えた日: "
      f"{sum(1 for v in pls if v < -3 * sdp)} 日（正規分布なら 0.3日）")
allfx = [CHANGES[k][I_FX] for k in range(ND)]
print(f"  500日では、為替の1日の変化の最大の下げ {min(allfx) * 100:+.2f}%、最大の上げ {max(allfx) * 100:+.2f}%")

# ---------------------------------------------------------------
header("5. モンテカルロ法（正規分布で動きを作り、計算し直す）")
# コレスキー分解
def cholesky(A):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(A[i][i] - s) if i == j else (A[i][j] - s) / L[j][j]
    return L


L = cholesky(COV)


def mc(n, seed):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        z = [r.gauss(0, 1) for _ in range(NF)]
        x = [sum(L[i][k] * z[k] for k in range(i + 1)) for i in range(NF)]
        x[I_FX] *= 0.01
        out.append(pl(x))
    return out


NMC = 10_000
mc1 = mc(NMC, 1)
mc2 = mc(NMC, 2)
for name, v in [("種1", mc1), ("種2", mc2)]:
    s = sorted(v)
    var = -s[int(NMC * 0.01) - 1]
    print(f"  {name}（{NMC:,}本）: 99% の VaR（悪い方から100番目）{var:.2f}、97.5% の ES {es_loss(v, 0.975):.2f}")
print(f"  分散共分散法 {Z99 * sig:.2f}、ヒストリカル法 {VAR99:.2f}")
# T5 だけ
r = random.Random(4)
t5v = []
for _ in range(NMC):
    z = [r.gauss(0, 1) for _ in range(NF)]
    x = [sum(L[i][k] * z[k] for k in range(i + 1)) for i in range(NF)]
    x[I_FX] *= 0.01
    t5v.append(pl(x, ["T5"]))
print(f"  T5 だけ（種4）: VaR {-sorted(t5v)[99]:.2f}（分散共分散法 {sub_var(set(range(NF)), ['T5']):.2f}、ヒストリカル法 {t5_hs:.2f}）")
print(f"  計算の回数: ヒストリカル法は250回、モンテカルロ法は {NMC:,}回の計算し直し（5取引それぞれ）")

# ---------------------------------------------------------------
header("6. 保有期間：10日の VaR")
ten = []
for e in range(ND - 250 + 9, ND):
    x = [sum(CHANGES[k][i] for k in range(e - 9, e + 1)) for i in range(NF)]
    ten.append(pl(x))
print(f"  直近250日の中で重なる10日の変化: {len(ten)} 個")
print(f"  10日の変化を当てたヒストリカル法の VaR（悪い方から3番目）: {quantile_loss(ten, 0.99, '3番目'):.2f}、"
      f"（補間）{quantile_loss(ten, 0.99, '補間'):.2f}")
print(f"  1日の VaR x √10: {VAR99 * math.sqrt(10):.2f}（√10 = {math.sqrt(10):.4f}）")
print(f"  分散共分散法の √10 倍: {Z99 * sig * math.sqrt(10):.2f}")
# 10日に重ならない区切り
nonover = []
for e in range(ND - 1, ND - 251, -10):
    x = [sum(CHANGES[k][i] for k in range(e - 9, e + 1)) for i in range(NF)]
    nonover.append(pl(x))
print(f"  重ならない10日の区切りだと、250日で {len(nonover)} 個しかない。最も悪い {min(nonover):+.2f}")
print("  1日の変化に10日分の大きさを当てると、T5 のガンマで、√10 倍より損が大きくなる:")
for pct in [-1, -math.sqrt(10)]:
    x = [0.0] * NF
    x[I_FX] = math.log(1 + pct / 100)
    print(f"    為替 {pct:+.2f}%: 5取引 {pl(x):+.3f}")

# ---------------------------------------------------------------
header("7. ストレス VaR：荒れた1年の変化を当てる")
pls_old = [HS[k] for k in OLDER]
print(f"  古い方の250日（荒れた時期を含む）: VaR {quantile_loss(pls_old, 0.99, '3番目'):.2f}、ES {es_loss(pls_old, 0.975):.2f}")
print(f"  直近250日: VaR {VAR99:.2f}、ES {ES975:.2f}")
# 250日の窓を1日ずつずらして、VaR が最も大きい窓を探す
best = None
roll = []
for st in range(0, ND - 250 + 1):
    v = quantile_loss([HS[k] for k in range(st, st + 250)], 0.99, "3番目")
    roll.append(v)
    if best is None or v > best[1]:
        best = (st, v)
st, v = best
print(f"  窓を1日ずつずらして探すと、最も大きい窓: {DATES[st + 1]} 〜 {DATES[st + 250]}、VaR {v:.2f}、"
      f"ES {es_loss([HS[k] for k in range(st, st + 250)], 0.975):.2f}")
print(f"  VaR が最も小さい窓: {min(roll):.2f}")
print("  窓ごとの VaR（図用。窓の終わりの日、10日おき）: " +
      " ".join(f"{DATES[s + 250]}:{roll[s]:.2f}" for s in range(0, len(roll), 10)))
# VaR が最も大きく下がった日
drops = [(roll[i] - roll[i - 1], i) for i in range(1, len(roll))]
dmin, di = min(drops)
left = di - 1           # 窓から抜けた変化の番号
print(f"  窓の終わりを1日進めたときに VaR が最も下がった日: {DATES[di + 250]} を終わりとする窓で {roll[di - 1]:.2f} -> {roll[di]:.2f}")
print(f"    そのとき窓から抜けた日 {DATES[left + 1]}（荒れた時期の日。今日の取引に当てた損益 {HS[left]:+.2f}）、"
      f"入った日 {DATES[di + 250]}（損益 {HS[di + 249]:+.2f}）")
# 窓から抜ける日：直近の窓で最も悪い日が、窓から抜けたら
kw = srt[0]
print(f"  直近250日で最も悪い日 {DATES[kw + 1]}（損益 {HS[kw]:+.2f}）は、{kw - RECENT[0] + 1} 営業日後に窓から抜ける（今日まで {ND - 1 - kw} 営業日たった）")

# ---------------------------------------------------------------
header("8. 市場データの管理：欠損の埋め方と、打ち間違い")
# (a) 7年の値が20日間取れず、前日の値で埋めた（変化が0になる）
kg = next(k for k in srt[:3] if k + 6 < ND)   # 悪い方から3日のうち、後に6日以上あるもの
gap = range(kg - 4, kg + 6)
print(f"  (a) 7年の金利が {DATES[gap[0] + 1]} 〜 {DATES[gap[-1] + 1]} の10日間取れなかった場合")


def var_with(mod):
    v = [pl(mod(k)) for k in RECENT]
    return f"{quantile_loss(v, 0.99, '3番目'):.2f}（ES {es_loss(v, 0.975):.2f}、悪い方から3日 " + ", ".join(f"{u:.2f}" for u in sorted(v)[:3]) + "）"


def stale(k):
    x = list(CHANGES[k])
    if k in gap:
        x[7] = 0.0
    if k == gap[-1] + 1:   # 取れるようになった日に20日分の変化がまとめて出る
        x[7] = sum(CHANGES[j][7] for j in gap) + CHANGES[k][7]
    return x


def interp(k):
    x = list(CHANGES[k])
    if k in gap:
        x[7] = (x[6] + x[8]) / 2
    if k == gap[-1] + 1:
        x[7] = CHANGES[k][7] + sum(CHANGES[j][7] - (CHANGES[j][6] + CHANGES[j][8]) / 2 for j in gap)
    return x


print(f"     本当の値: VaR {var_with(lambda k: CHANGES[k])}")
print(f"     前の日の値で埋めた: VaR {var_with(stale)}（埋めた10日は7年の変化が0。戻った日に "
      f"{sum(CHANGES[j][7] for j in gap) + CHANGES[gap[-1] + 1][7]:+.1f}bp がまとめて出る）")
print(f"     隣の6年と8年の平均で埋めた: VaR {var_with(interp)}")
st_pl = pl(stale(gap[-1] + 1))
print(f"     戻った日のシナリオの損益: 前の日の値で埋めた場合 {st_pl:+.2f}（本当は {HS[gap[-1] + 1]:+.2f}）")
print(f"     埋めた期間の中の悪い日 {DATES[kg + 1]} の損益: 前の日の値で埋めた場合 {pl(stale(kg)):+.2f}（本当は {HS[kg]:+.2f}）")
# (b) 打ち間違い：ある日のドル円の終値の10の位を間違えて記録
kk = next(k for k in range(ND - 30, ND - 200, -1) if k not in srt[:10] and k + 1 not in srt[:10])
true_close = math.exp(LEVELS[kk + 1][I_FX])
wrong = round(true_close, 2) + 10.0
print(f"  (b) {DATES[kk + 1]} のドル円の終値 {true_close:.2f} を、10の位を間違えて {wrong:.2f} と記録した場合")
prev_close = math.exp(LEVELS[kk][I_FX])
next_close = math.exp(LEVELS[kk + 2][I_FX])


def typo(k):
    x = list(CHANGES[k])
    if k == kk:
        x[I_FX] = math.log(wrong / prev_close)
    if k == kk + 1:
        x[I_FX] = math.log(next_close / wrong)
    return x


print(f"     その日の変化 {math.log(wrong / prev_close) * 100:+.2f}%、翌日の変化 {math.log(next_close / wrong) * 100:+.2f}%")
print(f"     2つのシナリオの損益: {pl(typo(kk)):+.2f}、{pl(typo(kk + 1)):+.2f}")
print(f"     VaR: 本当の値 {VAR99:.2f} -> 打ち間違いのまま {var_with(typo)}")
print(f"     為替の1日の変化の標準偏差（直近250日）{sdx * 100:.2f}% に対し、その日の変化は {abs(math.log(wrong / prev_close)) / sdx:.1f} 倍")

# ---------------------------------------------------------------
header("9. 付録のコードの確かめ用")
worst = sorted(pls)[:10]
print("  悪い方から10日の損益: " + ", ".join(f"{v:.2f}" for v in worst))
print(f"  -> VaR（3番目）{-worst[2]:.2f}、VaR（補間）{quantile_loss(pls, 0.99, '補間'):.2f}、97.5% の ES {ES975:.2f}")
print("  分散共分散法の入力（為替のデルタは1%あたり、ボラティリティは1ポイントあたり）:")
print("  感応度: " + "、".join(f"{FACTORS[i]} {S[i]:+.3f}" for i in range(NF)))
s3, s7 = S[3], S[7]
sd3, sd7 = math.sqrt(COV[3][3]), math.sqrt(COV[7][7])
r37 = COV[3][7] / (sd3 * sd7)
sig2 = math.sqrt((s3 * sd3) ** 2 + (s7 * sd7) ** 2 + 2 * r37 * (s3 * sd3) * (s7 * sd7))
print("  2つのファクターだけの分散共分散法（T1 + T2 の3年と7年。付録のコード）:")
print(f"    感応度 3年 {s3:+.4f}、7年 {s7:+.4f}（1bp あたり）、標準偏差 3年 {sd3:.4f}bp、7年 {sd7:.4f}bp、相関 {r37:+.4f}")
print(f"    標準偏差 {sig2:.4f}、99% の VaR {Z99 * sig2:.2f}（14個のファクターを使った T1 + T2 の値 {sub_var(IRJ, ['T1', 'T2']):.2f}）")
print(f"    相関を 0 にすると {Z99 * math.sqrt((s3 * sd3) ** 2 + (s7 * sd7) ** 2):.2f}")
