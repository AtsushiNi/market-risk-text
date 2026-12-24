"""⑬「資本と与信枠」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。

⑥の時価と⑩の EE（⑩の examples.py を読み込む。約25秒）を使う。市場の値は、すべて仮想のもの。
規制の値は、バーゼル基準 CRE52（SA-CCR、2023年1月1日適用版）、LEV30、MAR50（BA-CVA の簡便な形）による。
設定（BRIEF.md の「設定」。すべてこの章で置いた仮の値）:
- B社は格付けのない事業会社（製造業）。銀行Aの Tier1 は 8,000、自己資本は 10,000。
- B社への貸出 1,200、B社の子会社 C社への貸出 500。
"""

import contextlib
import importlib.util
import io
import math
import pathlib
from statistics import NormalDist

_p = pathlib.Path(__file__).resolve().parent.parent / "10" / "examples.py"
_spec = importlib.util.spec_from_file_location("ch10_examples", _p)
ex10 = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex10)
ex6 = ex10.ex6
V0 = ex6.V0
TR = ex6.TRADES
D0 = ex6.M0.curve
Phi = NormalDist().cdf
ALPHA = 1.4


def header(t):
    print()
    print(f"== {t}")


def sd(S, E):
    return (math.exp(-0.05 * S) - math.exp(-0.05 * E)) / 0.05


# 取引の条件（残りの年数）
IR = {"T1": (10_000, 7.0, -1), "T2": (8_000, 3.0, +1)}          # 想定元本、残り、δ（固定受け -1、固定払い +1）
SPOT = ex6.SPOT
F1 = SPOT / (1 + ex6.USD_RATE * 1.0) / D0.df(1.0)                  # T5 の受渡日までの予約の値段
T5_T = 361 / 365
sig = 0.15
d1 = (math.log(F1 / 150.0) + 0.5 * sig * sig * T5_T) / (sig * math.sqrt(T5_T))
DELTA5 = -Phi(d1)                                                  # 売ったコールの監督上のデルタ
FX = {"T3": (32.0 * SPOT, 1.0, +1), "T4": (19.2 * SPOT, 0.5, -1), "T5": (20.0 * SPOT, 1.0, DELTA5)}


def mf_unc(m):
    return math.sqrt(min(m, 1.0))


def addons(trades, mf=None):
    """資産クラスごとのアドオン。mf を与えると、すべての取引にその満期係数を使う（担保あり）"""
    b = {1: 0.0, 2: 0.0, 3: 0.0}
    rows = {}
    for t in trades:
        if t in IR:
            n, m, dl = IR[t]
            d = n * sd(0, m)
            f = mf if mf is not None else mf_unc(m)
            D = d * dl * f
            b[1 if m < 1 else (2 if m <= 5 else 3)] += D
            rows[t] = (d, dl, f, D)
    D1, D2, D3 = b[1], b[2], b[3]
    en = math.sqrt(max(D1 * D1 + D2 * D2 + D3 * D3 + 1.4 * D1 * D2 + 1.4 * D2 * D3 + 0.6 * D1 * D3, 0.0))
    a_ir = en * 0.005
    fx_sum = 0.0
    for t in trades:
        if t in FX:
            n, m, dl = FX[t]
            f = mf if mf is not None else mf_unc(m)
            D = n * dl * f
            fx_sum += D
            rows[t] = (n, dl, f, D)
    a_fx = abs(fx_sum) * 0.04
    return a_ir, a_fx, en, fx_sum, rows


def mult(v_c, addon):
    if addon <= 0:
        return 1.0
    return min(1.0, 0.05 + 0.95 * math.exp(v_c / (2 * 0.95 * addon)))


def ead_unc(trades):
    v = sum(V0[t] for t in trades)
    a_ir, a_fx, *_ = addons(trades)
    a = a_ir + a_fx
    rc = max(v, 0.0)
    m = mult(v, a)
    return ALPHA * (rc + m * a), rc, a, m


header("0. 今日の5取引（相手はすべて B社。⑥と同じ時価）")
for t in TR:
    print(f"  {t}: {V0[t]:+.2f}")
print(f"  合計 V = {sum(V0.values()):+.2f}")

header("1. SA-CCR：5取引を1つのネッティングセット（担保なし）")
a_ir, a_fx, en, fx_sum, rows = addons(TR)
print("  取引 | d（調整した想定元本） | δ | MF | D（実効想定元本）")
for t in TR:
    d, dl, f, D = rows[t]
    print(f"  {t} | {d:,.1f} | {dl:+.4f} | {f:.4f} | {D:+,.1f}")
print(f"  監督上のデュレーション: 7年 {sd(0, 7):.4f}、3年 {sd(0, 3):.4f}")
print(f"  T5 の監督上のデルタ: 予約の値段 {F1:.2f}円、行使価格 150円、σ 15%、T {T5_T:.4f}年 -> δ {DELTA5:.4f}")
print(f"  円の金利: 5年超 {rows['T1'][3]:+,.1f}、1〜5年 {rows['T2'][3]:+,.1f} -> 実効想定元本 {en:,.1f}、アドオン（0.5%）{a_ir:.2f}")
print(f"  ドル円: D の合計 {fx_sum:+,.1f}、アドオン（4%）{a_fx:.2f}")
A5 = a_ir + a_fx
E5, rc5, _, m5 = ead_unc(TR)
print(f"  合計アドオン {A5:.2f}。RC = max(V, 0) = {rc5:.2f}。乗数 = {m5:.4f}（V がマイナスなので1より小さい）")
print(f"  EAD = 1.4 × (RC + 乗数 × アドオン) = {E5:.2f}")
E4, rc4, a4, m4 = ead_unc(TR[:4])
print(f"  参考：T1〜T4 だけ（見本の章と同じ）: RC {rc4:.2f}、アドオン {a4:.2f}、乗数 {m4:.4f}、EAD {E4:.2f}")

header("2. ネッティングがないとき（取引ごとに別のネッティングセット）")
tot = 0.0
print("  取引 | RC | アドオン | 乗数 | EAD")
for t in TR:
    e, rc, a, m = ead_unc([t])
    tot += e
    print(f"  {t} | {rc:.2f} | {a:.2f} | {m:.4f} | {e:.2f}")
print(f"  合計 {tot:.2f}。まとめると {E5:.2f}（{E5 / tot:.0%}）")

header("3. ⑩のシミュレーションと比べる")
eepe = 97.44
print(f"  ⑩の実効 EPE（1年間）{eepe:.2f} × α 1.4 = {ALPHA * eepe:.2f}（内部モデル方式の EAD の形）")
print(f"  SA-CCR の EAD {E5:.2f}")

header("4. 担保あり（閾値0、最低の受け渡し額10、毎日の VM、MPOR 10営業日）")
mf_c = 1.5 * math.sqrt(10 / 250)
a_ir_c, a_fx_c, *_ = addons(TR, mf=mf_c)
A_c = a_ir_c + a_fx_c
v = sum(V0.values())
C = v                       # 銀行Aが VM 21.43 を差し入れている（C は銀行Aが持つ担保の正味。差し入れはマイナス）
TH, MTA, NICA = 0.0, 10.0, 0.0
rc_c = max(v - C, TH + MTA - NICA, 0.0)
m_c = mult(v - C, A_c)
E_c = ALPHA * (rc_c + m_c * A_c)
print(f"  MF = 1.5 × √(10/250) = {mf_c:.4f}。合計アドオン {A_c:.2f}（担保なし {A5:.2f}）")
print(f"  銀行Aが VM {-C:.2f} を差し入れている。V − C = {v - C:.2f}。RC = max(V − C, TH + MTA − NICA, 0) = {rc_c:.2f}、乗数 {m_c:.4f}")
print(f"  EAD = {E_c:.2f}（担保なしの {E5:.2f} が上限）")
mf_20 = 1.5 * math.sqrt(20 / 250)
A20 = sum(addons(TR, mf=mf_20)[:2])
print(f"  MPOR が20営業日なら MF {mf_20:.4f}、アドオン {A20:.2f}、EAD {ALPHA * (rc_c + mult(0, A20) * A20):.2f}")
for th in (100.0, 500.0):
    rc_t = max(v - C, th + MTA - NICA, 0.0)
    e_t = ALPHA * (rc_t + A_c)
    print(f"  閾値 {th:.0f}（VM の受け渡しは同じとする）: RC {rc_t:.2f}、上限の前の EAD {e_t:.2f} -> EAD {min(e_t, E5):.2f}")

header("5. リスク・アセットと資本（取引相手の信用リスク）")
RW_B = 1.00
rwa = E5 * RW_B
print(f"  B社は格付けのない事業会社とし、リスク・ウェイト {RW_B:.0%}: リスク・アセット {rwa:.2f}、最低の資本（8%）{rwa * 0.08:.2f}")
print(f"  担保ありなら: リスク・アセット {E_c * RW_B:.2f}、資本 {E_c * RW_B * 0.08:.2f}")

header("6. CVA の資本（BA-CVA の簡便な形）")
notional = {"T1": 10_000, "T2": 8_000, "T3": FX["T3"][0], "T4": FX["T4"][0], "T5": FX["T5"][0]}
mat = {"T1": 7.0, "T2": 3.0, "T3": 1.0, "T4": 0.5, "T5": 1.0}
M = sum(notional[t] * mat[t] for t in TR) / sum(notional.values())
DF = (1 - math.exp(-0.05 * M)) / (0.05 * M)
RW_CVA = 0.07           # 製造業など（Basic materials, energy, industrials）、格付けなし（HY と NR）
scva = (1 / ALPHA) * RW_CVA * M * E5 * DF
k = scva                # 相手が1つだけなので、K = SCVA
cap_cva = 0.65 * k
print(f"  実効満期 M（想定元本で重みを付けた残りの年数）{M:.3f}年、割引の係数 DF {DF:.4f}、リスク・ウェイト {RW_CVA:.1%}")
print(f"  SCVA = (1/1.4) × RW × M × EAD × DF = {scva:.2f}。相手が1つなので K = {k:.2f}")
print(f"  CVA の資本 = 0.65 × K = {cap_cva:.2f}、リスク・アセット {cap_cva * 12.5:.2f}")
print(f"  参考：⑫の会計の CVA 11.17（担保なし）")
print(f"  取引相手の信用リスクの資本 {rwa * 0.08:.2f} と CVA の資本 {cap_cva:.2f} の合計 {rwa * 0.08 + cap_cva:.2f}")

header("7. レバレッジ比率のエクスポージャ（LEV30）")
lev_unc = ALPHA * (max(v, 0.0) + 1.0 * A5)
print(f"  担保なし: RC {max(v, 0.0):.2f}、乗数は1に固定 -> 1.4 × (RC + アドオン {A5:.2f}) = {lev_unc:.2f}（SA-CCR は {E5:.2f}）")
rc_l = max(v + (-C), 0.0)      # 差し入れた現金の VM を足し戻す
lev_c = ALPHA * (rc_l + 1.0 * A_c)
print(f"  担保あり（現金の VM 21.43 を差し入れ）: RC = max(V + 差し入れた VM, 0) = {rc_l:.2f}、閾値の項はない -> {lev_c:.2f}（SA-CCR は {E_c:.2f}）")

header("8. 与信枠と大口信用供与（仮の数）")
TIER1, OWN = 8_000.0, 10_000.0
loan_b, loan_c = 1_200.0, 500.0
print(f"  B社へのエクスポージャ: 貸出 {loan_b:.0f} + デリバティブの EAD {E5:.2f} = {loan_b + E5:.2f}")
print(f"  B社のグループ（子会社 C社を合わせる）: {loan_b + E5 + loan_c:.2f}")
g = loan_b + E5 + loan_c
print(f"  国際基準（Tier1 {TIER1:.0f} の25% = {TIER1 * 0.25:.0f}、10%以上は報告 = {TIER1 * 0.10:.0f}）: グループの合計は Tier1 の {g / TIER1:.1%}")
print(f"  日本の銀行法（自己資本 {OWN:.0f} の25% = {OWN * 0.25:.0f}）: 自己資本の {g / OWN:.1%}")
print("  与信枠の使用量をどの尺度で測るかで、数が変わる（今日の値、⑩の PFE、EAD）:")
pfe_peak = max(ex10.PFE_ALL.values())
print(f"    今日のエクスポージャ（ネッティング後）{max(v, 0):.2f}、ネッティングなし {sum(max(V0[t], 0) for t in TR):.2f}、⑩の PFE 95% の最大 {pfe_peak:.2f}、SA-CCR の EAD {E5:.2f}")
