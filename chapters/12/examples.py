"""⑫「CVA と xVA」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt（⑩のシミュレーションを使うので約30秒かかる）
単位は、断りがなければ百万円。

⑩の計算（chapters/10/examples.py。2000本 × 84か月の経路）を読み込んで使う。市場の値と値動きは、すべて仮想のもの。
設定（BRIEF.md の「設定」。すべてこの章で置いた仮の値）:
- B社の信用スプレッド 1.00%（年、期間によらず一定）、回収率 40%。
- 銀行A自身の信用スプレッド 0.50%、回収率 40%。銀行Aの資金の調達コストの上乗せ（無担保で借りるときの、
  基準の金利への上乗せ）0.40%。
- 倒産の確率は、スプレッドから「1年あたりの倒産の強さ λ = スプレッド ÷ (1 − 回収率)」として出す。
"""

import contextlib
import importlib.util
import io
import math
import pathlib
import random

_p = pathlib.Path(__file__).resolve().parent.parent / "10" / "examples.py"
_spec = importlib.util.spec_from_file_location("ch10_examples", _p)
ex10 = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex10)
ex6 = ex10.ex6
D0 = ex6.M0.curve
MONTHS = ex10.MONTHS
TR = ex6.TRADES


def header(t):
    print()
    print(f"== {t}")


S_B, R_B = 0.0100, 0.40
S_A, R_A = 0.0050, 0.40
S_F = 0.0040
LAM_B = S_B / (1 - R_B)
LAM_A = S_A / (1 - R_A)
DT = 1 / 12

header("0. 信用スプレッドから倒産の確率へ（仮の値）")
print(f"  B社: スプレッド {S_B:.2%}、回収率 {R_B:.0%} -> 倒産の強さ λ {LAM_B:.4%}（1年あたり）")
for y in (1, 3, 5, 7):
    print(f"    {y}年以内に倒産する確率 {1 - math.exp(-LAM_B * y):.2%}")
print(f"  銀行A: スプレッド {S_A:.2%} -> λ {LAM_A:.4%}、7年以内 {1 - math.exp(-LAM_A * 7):.2%}")


def ee_profile(col=None):
    return {m: ex10.ee(ex10.profile(TR, round(m / 12, 6), col)) for m in MONTHS}


def ene_profile():
    """負のエクスポージャの平均（銀行Aが倒れたときに B社が失う側）"""
    out = {}
    for m in MONTHS:
        t = round(m / 12, 6)
        vals = [sum(r[t][k] for k in TR) for r in ex10.PATHS]
        out[m] = sum(min(v, 0.0) for v in vals) / len(vals)
    return out


def pd_between(lam, m):
    return math.exp(-lam * (m - 1) / 12) - math.exp(-lam * m / 12)


def cva_from(ee, lam, rec, survive_other=None):
    tot, rows = 0.0, {}
    for m in MONTHS:
        t = m / 12
        dpd = pd_between(lam, m)
        s_other = math.exp(-survive_other * t) if survive_other else 1.0
        c = (1 - rec) * ee[m] * dpd * D0.df(t) * s_other
        tot += c
        rows[m] = c
    return tot, rows


EE = ee_profile()
ENE = ene_profile()

header("1. CVA：B社との5取引（担保なし、⑩の EE）")
cva, rows = cva_from(EE, LAM_B, R_B)
print(f"  CVA = (1 − 回収率) × Σ EE(t) × その月に倒産する確率 × 割引 = {cva:.2f}")
for y in range(1, 8):
    part = sum(rows[m] for m in MONTHS if (y - 1) * 12 < m <= y * 12)
    print(f"    {y}年目の分: {part:.2f}")
first = sum(rows[m] for m in range(1, 13))
print(f"  1年目の分の割合 {first / cva:.0%}")
# 目安の式：CVA ≈ EPE（全期間の平均）× スプレッド × 期間
epe_all = sum(EE[m] * D0.df(m / 12) for m in MONTHS) / len(MONTHS)
print(f"  目安：割り引いた EE の平均 {epe_all:.2f} × スプレッド {S_B:.2%} × 7年 = {epe_all * S_B * 7:.2f}")
# スプレッドを変えると
for s in (0.005, 0.02, 0.05):
    c, _ = cva_from(EE, s / (1 - R_B), R_B)
    print(f"  B社のスプレッドが {s:.1%} なら CVA {c:.2f}")
# 取引ごと（別々のネッティングセット）
sep = {}
for k in TR:
    e = {m: ex10.ee(ex10.profile([k], round(m / 12, 6))) for m in MONTHS}
    sep[k] = cva_from(e, LAM_B, R_B)[0]
print("  取引ごとに別々なら: " + "、".join(f"{k} {v:.2f}" for k, v in sep.items()) + f"、合計 {sum(sep.values()):.2f}")

header("2. 担保（VM）があると")
for name, col in [("閾値0、MPOR 10日", (0.0, ex10.MP10)), ("閾値100、MPOR 10日", (100.0, ex10.MP10))]:
    e = ee_profile(col)
    c, _ = cva_from(e, LAM_B, R_B)
    print(f"  {name}: CVA {c:.2f}（担保なし {cva:.2f} の {c / cva:.0%}）")

header("3. 新しい取引を足すと CVA はどう変わるか（増分の CVA）")
# 銀行Aが固定を払う 5年 5,000、固定 1.30%（今日の釣り合う金利）のスワップを B社と結ぶ。
# ⑩と同じ種で経路を作り直し、その上でこのスワップの時価も計算する
N_NEW, K_NEW, Y_NEW = 5_000, ex6.PAR[4], 5


print(f"  足す取引: 銀行Aが固定 {K_NEW:.2%} を払う {Y_NEW}年のスワップ、想定元本 {N_NEW:,}（今日の時価 0）")


def simulate_with_new(n, seed):
    rng = random.Random(seed)
    K = ex10.K
    paths = []
    for _ in range(n):
        x = [0.0] * K
        p_reset = {0: D0.df(1)}
        prev = 0.0
        rec = {}
        for t in ex10.POINTS:
            dt = t - prev
            z = [rng.gauss(0, 1) for _ in range(K)]
            for i in range(K):
                x[i] += math.sqrt(dt) * sum(ex10.Lc[i][j] * z[j] for j in range(i + 1))
            prev = t
            v, cv = ex10.values_at(t, x, p_reset)
            v["NEW"] = ex10.swap_t(cv, t, p_reset, N_NEW, K_NEW, Y_NEW, False)
            rec[t] = v
        paths.append(rec)
    return paths


P2 = simulate_with_new(ex10.NP, 10)   # ⑩と同じ種なので、同じ経路
chk = sum(P2[0][round(6 / 12, 6)][k] for k in TR) - sum(ex10.PATHS[0][round(6 / 12, 6)][k] for k in TR)
assert abs(chk) < 1e-9


def ee_on(paths, trades):
    return {m: sum(max(sum(r[round(m / 12, 6)][k] for k in trades), 0.0) for r in paths) / len(paths) for m in MONTHS}


e_new_alone = ee_on(P2, ["NEW"])
e_with = ee_on(P2, TR + ["NEW"])
c_alone = cva_from(e_new_alone, LAM_B, R_B)[0]
c_with = cva_from(e_with, LAM_B, R_B)[0]
print(f"  足す取引だけの CVA {c_alone:.2f}")
print(f"  5取引の CVA {cva:.2f} -> 6取引では {c_with:.2f}。増分 {c_with - cva:+.2f}")
print("  この取引は T1 の金利のリスクを打ち消す向きなので、同じネッティングセットに入れると CVA が下がる")

header("4. 誤方向リスク（B社が倒れやすいときに、エクスポージャも大きい）")
# 経路ごとの倒産の強さを、1年後の5取引の時価（標準化）に合わせて変える。平均の倒産の確率はそろえる
t1 = round(1.0, 6)
v1 = [sum(r[t1][k] for k in TR) for r in ex10.PATHS]
mu = sum(v1) / len(v1)
sd = math.sqrt(sum((v - mu) ** 2 for v in v1) / len(v1))
zs = [(v - mu) / sd for v in v1]
for beta, name in [(0.0, "関係なし"), (0.5, "誤方向（時価が高いほど倒れやすい）"), (-0.5, "正方向（時価が高いほど倒れにくい）")]:
    w = [math.exp(beta * z) for z in zs]
    wbar = sum(w) / len(w)
    w = [x / wbar for x in w]       # 平均を1にそろえる
    tot = 0.0
    for m in MONTHS:
        t = round(m / 12, 6)
        dpd = pd_between(LAM_B, m)
        e = sum(max(sum(r[t][k] for k in TR), 0.0) * w[i] for i, r in enumerate(ex10.PATHS)) / len(ex10.PATHS)
        tot += (1 - R_B) * e * dpd * D0.df(m / 12)
    print(f"  {name}（β {beta:+.1f}）: CVA {tot:.2f}")

header("5. DVA：銀行A自身が倒れる側")
dva, _ = cva_from({m: -ENE[m] for m in MONTHS}, LAM_A, R_A)
print(f"  ENE（負のエクスポージャの平均）の例: 1か月 {ENE[1]:.2f}、6か月 {ENE[6]:.2f}、1年 {ENE[12]:.2f}、3年 {ENE[36]:.2f}")
print(f"  DVA = (1 − 銀行Aの回収率) × Σ (−ENE) × 銀行Aがその月に倒産する確率 × 割引 = {dva:.2f}")
print(f"  双方向の値段の調整: −CVA + DVA = {-cva + dva:+.2f}")
s_up = 0.0100
dva2, _ = cva_from({m: -ENE[m] for m in MONTHS}, s_up / (1 - R_A), R_A)
print(f"  銀行Aのスプレッドが {S_A:.2%} から {s_up:.2%} に広がると DVA は {dva:.2f} -> {dva2:.2f}（{dva2 - dva:+.2f}、自分の信用が悪くなると利益が出る形）")

header("6. FVA：担保のない取引の資金のコスト")
# B社とは担保なし、打ち消しの取引（⑪の H1、H2 など）は担保あり、とすると、B社との時価がプラスの分は、
# 打ち消しの側で担保を差し入れるためにお金を借りる必要がある（マイナスの分は、担保を受け取って使える）
fca = sum(EE[m] * S_F * DT * D0.df(m / 12) for m in MONTHS)
fba = sum(-ENE[m] * S_F * DT * D0.df(m / 12) for m in MONTHS)
print(f"  資金のコスト（FCA）= Σ EE × 上乗せ {S_F:.2%} × 期間 × 割引 = {fca:.2f}")
print(f"  資金の便益（FBA）= Σ (−ENE) × 上乗せ × 期間 × 割引 = {fba:.2f}")
print(f"  FVA（コスト − 便益）= {fca - fba:.2f}")

header("7. MVA：当初証拠金の資金のコスト（⑪の清算機関の IM を使う）")
IM0 = 103.78
# 仮定：打ち消しの取引の IM は、残りの期間とともにまっすぐ減り、7年で0になる
mva = sum(IM0 * (1 - m / 84) * S_F * DT * D0.df(m / 12) for m in MONTHS)
print(f"  今日の IM {IM0:.2f}（⑪の3.）が7年でまっすぐ0まで減るとすると、MVA = Σ IM × 上乗せ × 期間 × 割引 = {mva:.2f}")

header("8. まとめ：B社との取引の値段に乗る調整（銀行Aから見て、引く額をプラスで書く）")
items = [("CVA", cva), ("DVA（差し引く）", -dva), ("FVA", fca - fba), ("MVA", mva)]
for n, v in items:
    print(f"  {n}: {v:+.2f}")
print(f"  合計 {sum(v for _, v in items):+.2f}（KVA は⑬の資本を使うので、ここでは数を出さない）")
print(f"  参考：5取引の時価の合計 {sum(ex6.V0.values()):+.2f}")

header("9. 付録のコード用：EE を一定とした CVA")
ee_c, years = 100.0, 5
c = sum((1 - R_B) * ee_c * (math.exp(-LAM_B * (m - 1) / 12) - math.exp(-LAM_B * m / 12)) * D0.df(m / 12) for m in range(1, years * 12 + 1))
print(f"  EE がずっと {ee_c:.0f}、{years}年、B社のスプレッド {S_B:.2%}、回収率 {R_B:.0%}: CVA {c:.4f}")
print(f"  目安（EE × スプレッド × 期間、割引なし）: {ee_c * S_B * years:.4f}")
print("  割引の係数（③の円のカーブ。間の月は、この点の間で対数を直線で補う）: " + ", ".join(f"{t}年 {D0.df(t):.8f}" for t in (0.5, 1, 2, 3, 4, 5)))
