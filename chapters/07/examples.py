"""⑦「検証、ストレステスト、限度」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。

⑥の計算（chapters/06/examples.py）を読み込んで使う。市場の値と過去の値動きは、すべて仮想のもの。
単純化（BRIEF.md の「単純化」）:
- バックテストは「取引を12月14日の5取引のまま持ち続けた」として行う。各日の VaR は、その日までの250日の
  動きを12月14日の5取引に当てたもの。各日の損益は、その日の動きを12月14日の5取引に当てたもの（仮の損益）。
- ⑥の500日の前に、落ち着いた250日を仮想で足す（古い方の1年のバックテストのため）。
"""

import contextlib
import io
import math
import pathlib
import random
import sys
from statistics import NormalDist

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "06"))
with contextlib.redirect_stdout(io.StringIO()):
    import examples as ex6

pl, CHANGES, HS, DATES, NF = ex6.pl, ex6.CHANGES, ex6.HS, ex6.DATES, ex6.NF
I_FX, I_USD, I_VOL = ex6.I_FX, ex6.I_USD, ex6.I_VOL
ND = ex6.ND
q3 = lambda v: ex6.quantile_loss(v, 0.99, "3番目")


def header(t):
    print()
    print(f"==== {t} ====")


print("⑦「検証、ストレステスト、限度」数値例の出力（単位は断りがなければ百万円）")
print("市場の値と過去の値動きは、すべて仮想のもの（⑥と同じ）。評価日 2026-12-14（月）")

header("0. ⑥の値の再現")
print(f"  99% の VaR（直近250日、悪い方から3番目）: {ex6.VAR99:.2f}、97.5% の ES {ex6.ES975:.2f}、ストレス VaR {q3([HS[k] for k in ex6.OLDER]):.2f}")

# ---------------------------------------------------------------
# ⑥の500日の前に、落ち着いた250日を足す（⑥と同じ作り方、荒れた時期なし）
rng = random.Random(7)


def t4():
    z = rng.gauss(0, 1)
    c = sum(rng.gauss(0, 1) ** 2 for _ in range(4))
    return z / math.sqrt(c / 4) / math.sqrt(2.0)


PRE = []
vol_level = 10.0
for k in range(250):
    zl, zs, zf, zv, zu = (t4() for _ in range(5))
    level, slope = 1.6 * zl, 0.7 * zs
    fx = 0.0055 * (0.95 * zf - 0.31 * zl)
    usd = 3.0 * (0.3 * zf + 0.954 * zu)
    dv = 0.04 * (10.0 - vol_level) + 0.17 * (-0.55 * zf + 0.835 * zv)
    vol_level += dv
    x = []
    for tau in ex6.PILLARS:
        w = 0.5 + 0.5 * min(tau, 7.0) / 7.0
        x.append(level * w + slope * (tau - 4) / 6 + 0.3 * rng.gauss(0, 1) + 0.06 * max(0.0, 1.5 - tau / 4))
    x += [fx, usd, dv]
    PRE.append(x)
PRE_PL = [pl(x) for x in PRE]
ALL_PL = PRE_PL + [HS[k] for k in range(ND)]       # 750日。番号 250 以降が⑥の番号 0 以降
ALL_DATES = ex6.make_dates(ex6.DATES[0] - __import__("datetime").timedelta(days=1), 250) + DATES[1:]


def var_on(i, conf=0.99):
    """全体の番号 i の日の VaR（その前の250日から。悪い方から3番目、97.5% なら7番目）"""
    w = ALL_PL[i - 250:i]
    s = sorted(w)
    return -s[2] if conf == 0.99 else -s[6]


header("1. バックテスト：直近の1年（2025-12-30〜2026-12-14）")


def backtest(idx, conf=0.99):
    hits = []
    for i in idx:
        v = var_on(i, conf)
        if ALL_PL[i] < -v:
            hits.append((ALL_DATES[i], ALL_PL[i], v))
    return hits


REC = list(range(500, 750))
OLD = list(range(250, 500))
h_rec = backtest(REC)
print(f"  日数 {len(REC)}、99% の VaR を超えて損をした日（超過）: {len(h_rec)} 日（期待される数 2.5日）")
for d, p, v in h_rec:
    print(f"    {d}: 損益 {p:+.2f}、その日の VaR {v:.2f}")
h_rec975 = backtest(REC, 0.975)
print(f"  97.5% の VaR では超過 {len(h_rec975)} 日（期待される数 6.25日）")
vs = [var_on(i) for i in REC]
print(f"  この1年の VaR: 最大 {max(vs):.2f}、最小 {min(vs):.2f}、平均 {sum(vs) / len(vs):.2f}")

header("2. バックテスト：古い方の1年（荒れた時期を含む。2025-01-14〜2025-12-29）")
h_old = backtest(OLD)
print(f"  日数 {len(OLD)}、超過 {len(h_old)} 日")
for d, p, v in h_old:
    print(f"    {d}: 損益 {p:+.2f}、その日の VaR {v:.2f}")
vs_o = [var_on(i) for i in OLD]
print(f"  この1年の VaR: 最初の日 {vs_o[0]:.2f}、最大 {max(vs_o):.2f}、最後の日 {vs_o[-1]:.2f}")
print(f"  荒れた時期の初め（{ex6.DATES[ex6.STRESS[0] + 1]}）の VaR {var_on(250 + ex6.STRESS[0]):.2f}")
# 超過が最初の何日に集まるか
first = [d for d, _, _ in h_old]
print(f"  最初の超過 {first[0] if first else '-'}、最後の超過 {first[-1] if first else '-'}")
# 荒れた時期の最初の60日のうちの超過
s0 = ex6.DATES[ex6.STRESS[0] + 1]
import datetime as dt
cut = s0 + dt.timedelta(days=90)
print(f"  荒れた時期が始まってから約3か月（〜{cut}）の超過: {sum(1 for d in first if s0 <= d <= cut)} 日")

header("3. 信号の色（バーゼルの内部モデル方式のバックテスト。250日、99%）")
# 2項分布：超過の確率が1%のとき、250日で k 回以上になる確率
def binom_ge(k, n=250, p=0.01):
    return 1 - sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k))


PLUS = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.40, 6: 0.50, 7: 0.65, 8: 0.75, 9: 0.85}
print("  超過の数 | 色 | 掛け目への上乗せ | 正しいモデルでもその数以上になる確率")
for k in [0, 2, 4, 5, 7, 9, 10, 15]:
    col = "緑" if k <= 4 else ("黄" if k <= 9 else "赤")
    plus = PLUS.get(k, 1.0)
    print(f"  {k:>2} | {col} | +{plus:.2f}（掛け目 {3 + plus:.2f}） | {binom_ge(k) * 100:.2f}%")
for name, h in [("直近の1年", h_rec), ("古い方の1年", h_old)]:
    k = len(h)
    col = "緑" if k <= 4 else ("黄" if k <= 9 else "赤")
    print(f"  {name}: 超過 {k} 日 -> {col}")
# 正しいモデルでも黄色になる確率、間違ったモデル（本当の超過の確率が2%）が緑に残る確率
p_ok_y = binom_ge(5)
p_bad_g = 1 - binom_ge(5, p=0.02)
print(f"  正しいモデル（超過の確率1%）が黄色以上になる確率: {p_ok_y * 100:.1f}%")
print(f"  本当は2%の日に超える（VaR が小さすぎる）モデルが緑にとどまる確率: {p_bad_g * 100:.1f}%")

header("4. ストレステスト：今日の5取引にシナリオを当てる")


def scen(rates=None, fx_pct=0.0, vol_pt=0.0, usd_bp=0.0):
    x = [0.0] * NF
    if rates is not None:
        for i in range(11):
            x[i] = rates[i]
    x[I_FX] = math.log(1 + fx_pct / 100)
    x[I_VOL] = vol_pt
    x[I_USD] = usd_bp
    return x


def by_trade(x):
    return ex6.pl_by_trade(x)


# (a) 過去のシナリオ：⑥の500日のうち、10日間の動きを足して最も悪い期間
best = None
for e in range(9, ND):
    x = [sum(CHANGES[k][i] for k in range(e - 9, e + 1)) for i in range(NF)]
    v = pl(x)
    if best is None or v < best[0]:
        best = (v, e, x)
v, e, x = best
print(f"  (a) 過去で最も悪い10日間（{DATES[e - 9 + 1]}〜{DATES[e + 1]}）の動きを当てる: {v:+.2f}")
print(f"      動き: 3年 {x[3]:+.1f}bp、7年 {x[7]:+.1f}bp、為替 {x[I_FX] * 100:+.2f}%、ボラ {x[I_VOL]:+.2f}pt、ドルの金利 {x[I_USD]:+.1f}bp")
tr = by_trade(x)
print("      取引ごと: " + "、".join(f"{t} {tr[t]:+.2f}" for t in ex6.TRADES))
worst1 = min(range(ND), key=lambda k: HS[k])
print(f"  参考: 500日で最も悪い1日 {DATES[worst1 + 1]}: {HS[worst1]:+.2f}")

SC = {
    "S1 円の金利が平行に +100bp": scen(rates=[100.0] * 11),
    "S2 短い期間ほど大きく上がる（半年 +50bp 〜 10年 +15bp）": scen(rates=[50, 46, 42, 38, 34, 30, 26, 22, 19, 17, 15]),
    "S3 急な円高（ドル円 −15%、ボラ +6pt、ドルの金利 −50bp）": scen(fx_pct=-15, vol_pt=6, usd_bp=-50),
    "S4 急な円安（ドル円 +10%、ボラ +3pt）": scen(fx_pct=10, vol_pt=3),
    "S5 S2 と S3 が同時に起きる": None,
}
s5 = [a + b for a, b in zip(SC["S2 短い期間ほど大きく上がる（半年 +50bp 〜 10年 +15bp）"], SC["S3 急な円高（ドル円 −15%、ボラ +6pt、ドルの金利 −50bp）"])]
s5[I_FX] = math.log(0.85)
SC["S5 S2 と S3 が同時に起きる"] = s5
print("  (b) 仮のシナリオ（取引ごとと合計）:")
for name, x in SC.items():
    tr = by_trade(x)
    print(f"    {name}: 合計 {sum(tr.values()):+.2f}（" + "、".join(f"{t} {tr[t]:+.2f}" for t in ex6.TRADES) + "）")
# 感応度だけの見積もりとの比べ（S3）
S = ex6.S
x = SC["S3 急な円高（ドル円 −15%、ボラ +6pt、ドルの金利 −50bp）"]
lin = S[I_FX] * (-15) + S[I_VOL] * 6 + S[I_USD] * (-50)
print(f"  S3 を感応度だけで見積もると {lin:+.2f}（計算し直すと {pl(x):+.2f}）")
# T5 の今の値と、S3 / S4 での時価
for name in ["S3 急な円高（ドル円 −15%、ボラ +6pt、ドルの金利 −50bp）", "S4 急な円安（ドル円 +10%、ボラ +3pt）"]:
    ms = ex6.shocked(ex6.M0, SC[name])
    print(f"    {name[:2]} での T5 の時価 {ex6.value('T5', ms):+.2f}（今日 {ex6.V0['T5']:+.2f}）、ドル円 {ms.spot:.2f}円、ボラ {ms.sigma * 100:.2f}%")

# (c) 逆のストレステスト
def solve(f, target, lo, hi):
    for _ in range(80):
        mid = (lo + hi) / 2
        if (f(mid) - target) * (f(lo) - target) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


target = -100.0
bp = solve(lambda b: pl(scen(rates=[b] * 11)), target, 0, 1000)
print(f"  (c) 逆のストレステスト: 損が 100 になる円の金利の平行の上昇 {bp:.1f}bp")
f_up = solve(lambda p: pl(scen(fx_pct=p)), -50.0, 0, 60)
f_dn = solve(lambda p: pl(scen(fx_pct=-p)), -50.0, 0, 60)
print(f"      損が 50 になる為替の動き（ほかは止める）: 円安 +{f_up:.1f}%（{156.25 * (1 + f_up / 100):.2f}円）、円高 −{f_dn:.1f}%（{156.25 * (1 - f_dn / 100):.2f}円）")
v_up = solve(lambda p: pl(scen(vol_pt=p)), -50.0, 0, 50)
print(f"      損が 50 になるボラティリティの上昇（ほかは止める）: +{v_up:.2f}pt")

header("5. 限度：今日の使用量")
par_all = pl(scen(rates=[1.0] * 11))
grid = [S[i] for i in range(11)]
imax = max(range(11), key=lambda i: abs(grid[i]))
LIM = [
    ("VaR（99%、1日）", ex6.VAR99, 40.0, ""),
    ("円の金利の感応度（平行、1bp あたり）", abs(par_all), 10.0, f"（値 {par_all:+.2f}）"),
    ("円の金利の感応度（期間ごと、1bp あたり、最も大きい点）", abs(grid[imax]), 5.0, f"（{ex6.PILLAR_NAMES[imax]} {grid[imax]:+.2f}）"),
    ("為替のデルタ（1% あたり）", abs(S[I_FX]), 20.0, f"（値 {S[I_FX]:+.2f}）"),
    ("ベガ（1ポイントあたり）", abs(S[I_VOL]), 15.0, f"（値 {S[I_VOL]:+.2f}）"),
]
for name, use, lim, note in LIM:
    print(f"  {name}: 使用 {use:.2f}{note} / 限度 {lim:.0f} -> {use / lim * 100:.0f}%{'  超過' if use > lim else ''}")
# 2年と3年など、ほかの点
print("  期間ごとの感応度（1bp あたり）: " + "、".join(f"{ex6.PILLAR_NAMES[i]} {grid[i]:+.2f}" for i in range(11) if abs(grid[i]) > 0.05))
# 超過を解く：7年で固定を払う金利スワップを足す
need = (abs(grid[7]) - 5.0)
print(f"  7年の超過を解くには、7年の感応度を {need:.2f} 以上減らす。7年で固定を払うスワップを足せば、平行の感応度も同じだけ小さくなる")
# 窓に荒れた時期を含む間の VaR と限度
roll = ex6.roll
over = [ex6.DATES[s + 250] for s, v in enumerate(roll) if v > 40.0]
print(f"  VaR が限度 40 を超えていた窓の終わりの日: {over[0]} 〜 {over[-1]}（{len(over)} 日）")

header("6. 損切りの限度：積み上がった損")
def drawdown(pls_list, dates_list, n=20):
    worst = (0, None)
    for e in range(n - 1, len(pls_list)):
        s = sum(pls_list[e - n + 1:e + 1])
        if s < worst[0]:
            worst = (s, dates_list[e])
    return worst


rec_pl = [ALL_PL[i] for i in REC]
old_pl = [ALL_PL[i] for i in OLD]
w20r = drawdown(rec_pl, [ALL_DATES[i] for i in REC])
w20o = drawdown(old_pl, [ALL_DATES[i] for i in OLD])
print(f"  20営業日の損益の合計の最悪: 直近の1年 {w20r[0]:+.2f}（{w20r[1]} まで）、古い方の1年 {w20o[0]:+.2f}（{w20o[1]} まで）")
print(f"  損切りの限度を「20営業日で −60」とすると、古い方の1年では {'達する' if w20o[0] < -60 else '達しない'}、直近の1年では {'達する' if w20r[0] < -60 else '達しない'}")
# 達した日
for n_lim in [-60.0]:
    for e in range(19, len(old_pl)):
        if sum(old_pl[e - 19:e + 1]) < n_lim:
            print(f"  古い方の1年で最初に −60 を下回った日: {ALL_DATES[OLD[e]]}（20営業日の合計 {sum(old_pl[e - 19:e + 1]):+.2f}）")
            break

header("7. モデルの検証：T5 の値段を別の方法で計算する")
m = ex6.M0
D1 = m.curve.df(1)
F = m.spot * m.df_usd(1) / D1
tau = 361 / 365
bs = -20.0 * ex6.black_call(F, 150.0, m.sigma, tau, D1)


def crr(n):
    dtau = tau / n
    u = math.exp(m.sigma * math.sqrt(dtau))
    d = 1 / u
    p = (1 - d) / (u - d)   # フォワードで組む（フォワードは期待値で動かない）
    vals = [max(F * u ** j * d ** (n - j) - 150.0, 0.0) for j in range(n + 1)]
    for _ in range(n):
        vals = [p * vals[j + 1] + (1 - p) * vals[j] for j in range(len(vals) - 1)]
    return -20.0 * D1 * vals[0]


print(f"  式（ブラックの式、④と同じ）: {bs:.4f}")
for n in [50, 200, 1000]:
    print(f"  2項（{n}期間、別に組んだ計算）: {crr(n):.4f}（差 {crr(n) - bs:+.4f}）")
wrong = -20.0 * ex6.black_call(m.spot, 150.0, m.sigma, tau, D1)
print(f"  誤りの例：フォワードの代わりに今の為替 {m.spot:.2f} を式に入れた場合: {wrong:.4f}（差 {wrong - bs:+.2f}）")
print(f"  フォワード {F:.4f}、今の為替 {m.spot:.2f}")
wrong2 = -20.0 * ex6.black_call(F, 150.0, m.sigma, 361 / 360, D1)
print(f"  誤りの例：期間を 361/360 で数えた場合: {wrong2:.4f}（差 {wrong2 - bs:+.4f}）")

header("8. 市場の流動性：手じまいの費用（⑤の6節の値）")
print("  気配の幅の半分で手じまう費用: T5 はボラティリティ 0.25 ポイント x ベガ 11.74 = 2.94、T1 は 0.25bp x 7年の感応度 6.68 = 1.67（⑤）")
for days in [1, 5, 10, 20]:
    print(f"  T5 だけの1日の VaR {ex6.alone['T5']:.2f} を、手じまいに {days} 日かかるとして √{days} 倍: {ex6.alone['T5'] * math.sqrt(days):.2f}")
