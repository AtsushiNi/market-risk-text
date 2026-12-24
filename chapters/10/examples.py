"""⑩「エクスポージャ、ネッティング、担保」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。時価は銀行Aから見た値。相手は5件とも B社（②）。

⑥の計算（chapters/06/examples.py）を読み込んで使う。市場の値と値動きは、すべて仮想のもの。
単純化（BRIEF.md の「単純化」）:
- 将来の市場は、⑥の直近250日の動きの分散と相関（円の金利11点と為替）を、時間に比例して伸ばして作る。
  円の金利の動きの平均は0で、カーブの形は「今日の期間ごとの金利 + 動き」。為替は、将来の平均が今日の
  予約の値段（フォワード）になるように動かす。ドルの金利とボラティリティは今日の値のまま。
- 変動の側の次の支払いは、前の支払日のカーブの1年の金利で決まるとみなす（後決めの複利を単純にした）。
- 担保は現金の VM だけ。双方向で、閾値は両者同じ、最低の受け渡し額は0。MPOR の間の定期の支払いと満期の決済は
  払われ、担保もそれに合わせて戻るとみなす（担保の額を、時点 t に残っている取引の、支払いを除いた時価で決める）。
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

TR = ex6.TRADES
V0 = ex6.V0
N = NormalDist().cdf


def header(t):
    print()
    print(f"== {t}")


header("0. 今日の5取引（B社との取引。⑥と同じ時価）")
for t in TR:
    print(f"  {t}: {V0[t]:+.2f}")
pos = sum(v for v in V0.values() if v > 0)
neg = sum(v for v in V0.values() if v < 0)
net = sum(V0.values())
net4 = sum(V0[t] for t in TR[:4])
print(f"  プラスの時価の合計（銀行が受け取る側）: {pos:+.2f}（T1 と T3）")
print(f"  マイナスの時価の合計（銀行が払う側）: {neg:+.2f}（T2、T4、T5）")
print(f"  差し引き（5取引）: {net:+.2f}")
print(f"  参考：T1〜T4 だけの差し引き: {net4:+.2f}")

header("1. 今日の B社が倒れたら（今日のエクスポージャ）")
print(f"  ばらばらに扱われ、差し引きできないと: 失いうる額 {pos:.2f}、払う額 {-neg:.2f}")
print(f"  一括清算できると: 差し引き {net:+.2f} -> 失いうる額 {max(net, 0):.2f}（銀行が {-net:.2f} を払う側）")
for rec in (0.4,):
    print(f"  回収できる割合を {rec * 100:.0f}% とすると、ばらばらのときの損 {pos * (1 - rec):.2f}")
print(f"  T1〜T4 だけなら: ばらばら {sum(V0[t] for t in TR[:4] if V0[t] > 0):.2f}、一括清算 {max(net4, 0):.2f}")

# ---------------------------------------------------------------- 将来の市場を作る
IDX = list(range(11)) + [ex6.I_FX]           # 円の金利11点（bp）と為替（%）
C = [[ex6.COV[i][j] * 250 for j in IDX] for i in IDX]   # 1年あたり
Lc = ex6.cholesky(C)
K = len(IDX)
D0 = ex6.M0.curve
USD = ex6.USD_RATE
SIG = ex6.SIGMA5
T5_EXP = 361 / 365
MP10, MP20 = 10 / 250, 20 / 250

header("2. 将来の市場の作り方（⑥の直近250日から）")
sd = [math.sqrt(C[i][i]) for i in range(K)]
print(f"  1年あたりの動きの標準偏差: 円 1年 {sd[1]:.1f}bp、3年 {sd[3]:.1f}bp、7年 {sd[7]:.1f}bp、為替 {sd[11]:.2f}%")
print(f"  3年と7年の相関 {C[3][7] / sd[3] / sd[7]:.2f}、7年と為替の相関 {C[7][11] / sd[7] / sd[11]:.2f}")

MONTHS = list(range(1, 85))                 # 1か月後〜84か月後（7年後）
POINTS = sorted({round(m / 12 - d, 6) for m in MONTHS for d in (0.0, MP10, MP20)} | {float(k) for k in range(1, 8)})


def curve_at(x):
    return ex6.Curve([p + x[i + 1] * 1e-4 for i, p in enumerate(ex6.PAR)], ex6.JPY_6M + x[0] * 1e-4)


def swap_t(cv, t, p_reset, notional, fixed, years, receive):
    if t >= years:
        return 0.0
    D = cv.df
    k = math.floor(t + 1e-9)
    fx = sum(notional * fixed * D(j - t) for j in range(k + 1, years + 1))
    fl = notional * (D(k + 1 - t) / p_reset[k] - D(years - t))
    return fx - fl if receive else fl - fx


def values_at(t, x, p_reset):
    """時点 t（年）で、動き x のときの5取引の時価。支払日（整数の年）なら、その日のカーブで次の変動の金利を決める"""
    cv = curve_at(x)
    if t > 0 and abs(t - round(t)) < 1e-9:
        p_reset[round(t)] = cv.df(1)
    D = cv.df
    S = ex6.SPOT / (1 + USD * t) / D0.df(t) * math.exp(x[11] / 100 - 0.5 * C[11][11] * 1e-4 * t)
    v = {}
    v["T1"] = swap_t(cv, t, p_reset, 10_000, 0.01826, 7, True)
    v["T2"] = swap_t(cv, t, p_reset, 8_000, 0.01866, 3, False)
    v["T3"] = 32.0 * S / (1 + USD * (1 - t)) - 32.0 * 149.34 * D(1 - t) if t < 1 else 0.0
    v["T4"] = -19.2 * S / (1 + USD * (0.5 - t)) + 19.2 * 152.05 * D(0.5 - t) if t < 0.5 else 0.0
    if t < T5_EXP:
        F = S / (1 + USD * (1 - t)) / D(1 - t)
        v["T5"] = -20.0 * ex6.black_call(F, 150.0, SIG, T5_EXP - t, D(1 - t))
    else:
        v["T5"] = 0.0
    return v, cv


# 今日（t=0）で⑥と同じ値になることの確認
v_chk, _ = values_at(0.0, [0.0] * K, {0: D0.df(1)})
assert all(abs(v_chk[t] - V0[t]) < 1e-6 for t in TR), v_chk


def simulate(n, seed):
    rng = random.Random(seed)
    paths = []
    for _ in range(n):
        x = [0.0] * K
        p_reset = {0: D0.df(1)}
        prev = 0.0
        rec = {}
        for t in POINTS:
            dt = t - prev
            z = [rng.gauss(0, 1) for _ in range(K)]
            for i in range(K):
                x[i] += math.sqrt(dt) * sum(Lc[i][j] * z[j] for j in range(i + 1))
            prev = t
            v, cv = values_at(t, x, p_reset)
            rec[t] = v
        rec["p"] = dict(p_reset)
        paths.append(rec)
    return paths


NP = 2000
PATHS = simulate(NP, 10)


def q(vals, p):
    s = sorted(vals)
    return s[min(len(s) - 1, int(math.ceil(p * len(s))) - 1)]


MAT = {"T1": 7.0, "T2": 3.0, "T3": 1.0, "T4": 0.5, "T5": 1.0}
SWAPS = {"T1": (10_000, 0.01826, 1), "T2": (8_000, 0.01866, -1)}


def pay_between(rec, k, a, b):
    """取引 k の、時点 a より後、b 以前の定期の支払い（銀行が受け取る向きを +）"""
    if k not in SWAPS:
        return 0.0
    n, c, sgn = SWAPS[k]
    tot = 0.0
    for j in range(1, int(MAT[k]) + 1):
        if a < j <= b + 1e-9:
            tot += sgn * n * (c - (1 / rec["p"][j - 1] - 1))
    return tot


def profile(trades, t, collateral=None):
    """ネッティングセット trades の、時点 t のエクスポージャ（経路ごと）"""
    out = []
    for rec in PATHS:
        v = sum(rec[t][k] for k in trades)
        if collateral:
            th, mpor = collateral
            tp = round(t - mpor, 6)
            alive = [k for k in trades if MAT[k] > t + 1e-9]
            vp = sum(rec[tp][k] - pay_between(rec, k, tp, t) for k in alive)
            c = vp - th if vp > th else (vp + th if vp < -th else 0.0)
            v -= c
        out.append(max(v, 0.0))
    return out


def ee(e):
    return sum(e) / len(e)


SHOW = [1, 3, 6, 9, 11, 12, 18, 24, 36, 48, 60, 72, 83]
ALL = TR

header("3. 将来のエクスポージャ：5取引を1つのネッティングセットにしたとき（経路 2000本、種10）")
print("  月 | 平均の時価 | EE（エクスポージャの平均） | PFE 95% | エクスポージャが0より大きい経路の割合")
for m in SHOW:
    t = round(m / 12, 6)
    vals = [sum(r[t][k] for k in ALL) for r in PATHS]
    e = [max(v, 0) for v in vals]
    print(f"  {m:>2} | {sum(vals) / NP:+8.2f} | {ee(e):7.2f} | {q(e, 0.95):7.2f} | {sum(1 for v in e if v > 0) / NP * 100:5.1f}%")
EE_ALL = {m: ee(profile(ALL, round(m / 12, 6))) for m in MONTHS}
PFE_ALL = {m: q(profile(ALL, round(m / 12, 6)), 0.95) for m in MONTHS}
mpk = max(MONTHS, key=lambda m: PFE_ALL[m])
print(f"  PFE 95% が最も大きい月: {mpk}か月後 {PFE_ALL[mpk]:.2f}")
epe1 = sum(EE_ALL[m] for m in range(1, 13)) / 12
epe7 = sum(EE_ALL[m] for m in MONTHS) / len(MONTHS)
eff, run = [], 0.0
for m in range(1, 13):
    run = max(run, EE_ALL[m])
    eff.append(run)
print(f"  EPE（1年間の EE の平均）: {epe1:.2f}、7年間の平均: {epe7:.2f}")
print(f"  参考：実効 EPE（1年間、EE を下がらないようにして平均）: {sum(eff) / 12:.2f}")

header("4. 取引ごとに見る（それぞれを別のネッティングセットにしたとき）")
print("  月 | " + " | ".join(f"{k} の EE" for k in TR) + " | 合計 | 5取引をまとめた EE")
for m in SHOW:
    t = round(m / 12, 6)
    es = [ee(profile([k], t)) for k in TR]
    print(f"  {m:>2} | " + " | ".join(f"{v:7.2f}" for v in es) + f" | {sum(es):7.2f} | {EE_ALL[m]:7.2f}")
sep1 = {k: sum(ee(profile([k], round(m / 12, 6))) for m in range(1, 13)) / 12 for k in TR}
print("  1年間の EPE（取引ごと）: " + "、".join(f"{k} {sep1[k]:.2f}" for k in TR) + f"、合計 {sum(sep1.values()):.2f}")
print(f"  まとめると {epe1:.2f}（合計の {epe1 / sum(sep1.values()) * 100:.0f}%）")
pfe_sep = {k: max(q(profile([k], round(m / 12, 6)), 0.95) for m in MONTHS) for k in TR}
print("  PFE 95% の最大（取引ごと）: " + "、".join(f"{k} {pfe_sep[k]:.2f}" for k in TR))
# T5 は銀行が売ったオプション
mx5 = max(max(r[t]["T5"] for t in POINTS) for r in PATHS)
print(f"  T5 の時価の最大（全経路、全時点）: {mx5:+.2f} -> T5 単独のエクスポージャはいつも0")

header("5. ネッティングセットの記録を誤ると（T3 が別の基本契約の下にあると記録された）")
rest = ["T1", "T2", "T4", "T5"]
print("  月 | 正しい（5取引で1つ） | 誤り（4取引 + T3 単独） | 差")
for m in [1, 3, 6, 9, 11, 24]:
    t = round(m / 12, 6)
    a = EE_ALL[m]
    b = ee(profile(rest, t)) + ee(profile(["T3"], t))
    print(f"  {m:>2} | {a:7.2f} | {b:7.2f} | {b - a:+7.2f}")
b1 = sum(ee(profile(rest, round(m / 12, 6))) + ee(profile(["T3"], round(m / 12, 6))) for m in range(1, 13)) / 12
print(f"  1年間の EPE: 正しい {epe1:.2f}、誤り {b1:.2f}")
print(f"  今日の値: 正しい {max(net, 0):.2f}、誤り {max(net - V0['T3'], 0) + max(V0['T3'], 0):.2f}")

header("6. 担保（VM）を受け渡すとき")
CASES = [("担保なし", None), ("閾値0、MPOR 10日", (0.0, MP10)), ("閾値0、MPOR 20日", (0.0, MP20)),
         ("閾値100、MPOR 10日", (100.0, MP10))]
print("  場合 | 1か月 | 6か月 | 1年 | 3年 | 5年 の EE | 1年間の EPE | PFE 95% の最大")
RES = {}
for name, col in CASES:
    row = []
    for m in [1, 6, 12, 36, 60]:
        row.append(ee(profile(ALL, round(m / 12, 6), col)))
    e1 = sum(ee(profile(ALL, round(m / 12, 6), col)) for m in range(1, 13)) / 12
    pk = max(q(profile(ALL, round(m / 12, 6), col), 0.95) for m in MONTHS)
    RES[name] = (e1, pk)
    print(f"  {name} | " + " | ".join(f"{v:6.2f}" for v in row) + f" | {e1:6.2f} | {pk:6.2f}")
r10 = RES["閾値0、MPOR 10日"]
r20 = RES["閾値0、MPOR 20日"]
print(f"  MPOR を 10日から20日にすると、EPE は {r20[0] / r10[0]:.2f}倍（√2 = {math.sqrt(2):.2f}）")
print(f"  閾値0・MPOR 10日の EPE は、担保なしの {r10[0] / RES['担保なし'][0] * 100:.0f}%")
# 1つの経路の様子（担保の動き）
path = PATHS[0]
print("  経路1本の例（閾値0、MPOR 10日）: 月 | 時価 | 10日前の時価（= 持っている担保） | 担保の後のエクスポージャ")
for m in [3, 6, 12, 24]:
    t = round(m / 12, 6)
    v = sum(path[t][k] for k in ALL)
    tp = round(t - MP10, 6)
    vp = sum(path[tp][k] - pay_between(path, k, tp, t) for k in ALL if MAT[k] > t + 1e-9)
    print(f"    {m:>2} | {v:+8.2f} | {vp:+8.2f} | {max(v - vp, 0):6.2f}")

header("7. 乱数の種を変えると（モンテカルロの誤差）")
save = PATHS
PATHS = simulate(NP, 11)
e1b = sum(ee(profile(ALL, round(m / 12, 6))) for m in range(1, 13)) / 12
pkb = max(q(profile(ALL, round(m / 12, 6)), 0.95) for m in MONTHS)
print(f"  種10: EPE {epe1:.2f}、PFE 最大 {PFE_ALL[mpk]:.2f}  /  種11: EPE {e1b:.2f}、PFE 最大 {pkb:.2f}")
PATHS = save

header("8. 付録のコード用：T3 だけの、半年後の EE（為替だけが動き、金利は今日のまま）")
s = sd[11] / 100                      # 為替の1年あたりの標準偏差（対数）
t = 0.5
# 半年後の T3 の時価 = a × S − b（S は半年後の為替。カーブは今日の形のまま、残り半年で割り引く）
a = 32.0 / (1 + USD * 0.5)
b = 32.0 * 149.34 * D0.df(0.5)
F05 = ex6.SPOT / (1 + USD * 0.5) / D0.df(0.5)      # 半年後の為替の平均（半年先の予約の値段）
print(f"  為替の1年あたりの標準偏差 {s * 100:.5f}%、半年後の為替の平均 {F05:.2f}円、半年後の時価 = {a:.4f} × 為替 − {b:.2f}")
rng = random.Random(1)
n = 100_000
tot, vals = 0.0, []
for _ in range(n):
    S = F05 * math.exp(s * math.sqrt(t) * rng.gauss(0, 1) - 0.5 * s * s * t)
    v = max(a * S - b, 0.0)
    tot += v
    vals.append(v)
print(f"  シミュレーション（10万本、種1）: EE {tot / n:.2f}、PFE 95% {q(vals, 0.95):.2f}")
# 式で：S が対数正規なら、E[max(aS − b, 0)] はブラックの式の形になる
sig = s * math.sqrt(t)
d1 = (math.log(a * F05 / b) + sig * sig / 2) / sig
d2 = d1 - sig
exact = a * F05 * N(d1) - b * N(d2)
print(f"  式で出すと: EE {exact:.2f}")
