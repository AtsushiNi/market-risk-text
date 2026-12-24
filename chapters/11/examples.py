"""⑪「中央清算と証拠金」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。

⑥の計算（chapters/06/examples.py）を読み込んで使う。市場の値と値動きは、すべて仮想のもの。
設定（BRIEF.md の「設定」）:
- 銀行Aは、B社との T1、T2 の金利のリスクを、ほかの銀行との逆向きのスワップで打ち消す。
  H1：T1 の逆（銀行Aが固定 1.826% を払う、10,000、残り7年）、H2：T2 の逆（銀行Aが固定 1.866% を受け取る、8,000、残り3年）。
  単純にするため、T1、T2 と同じ日に同じ固定金利で結んだとする。だから時価は T1、T2 のちょうど逆。
- 相手の銀行（D1、D2）とは清算機関を通さない場合と、2本とも清算機関（CCP）を通す場合を比べる。
- 当初証拠金（IM）のモデルは、⑥の500日（荒れた時期を含む）の、重なる10日（CCP は5日）の動きを今日の取引に当てた損益の
  99% の所。CCP の5日は、この章で置いた仮の値。
- 清算機関の参加者、清算基金、損失の額は、この章で置いた仮の値。
"""

import contextlib
import io
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "06"))
with contextlib.redirect_stdout(io.StringIO()):
    import examples as ex6

V0 = ex6.V0
CH = ex6.CHANGES
ND = ex6.ND
NF = ex6.NF


def header(t):
    print()
    print(f"== {t}")


# 打ち消しの取引の損益は、T1、T2 のちょうど逆
def pl_h(x, hs):
    return -sum(ex6.pl(x, [h.replace("H", "T")]) for h in hs)


VH = {"H1": -V0["T1"], "H2": -V0["T2"]}

header("0. 打ち消しの取引（銀行Aから見た時価）")
for h, v in VH.items():
    print(f"  {h}: {v:+.2f}")
print(f"  合計 {sum(VH.values()):+.2f}。T1 + T2 は {V0['T1'] + V0['T2']:+.2f}")
s7 = sum(ex6.SENS[7].values())
print(f"  感応度（1bp あたり）: T1+T2 の7年 {ex6.SENS[7]['T1'] + ex6.SENS[7]['T2']:+.4f}、3年 {ex6.SENS[3]['T1'] + ex6.SENS[3]['T2']:+.4f}。H1+H2 はその逆")

header("1. 規制の標準の表で出す IM（清算機関を通さない場合）")
# BCBS-IOSCO の表：金利 0〜2年 1%、2〜5年 2%、5年超 4%
def rate(years):
    return 0.01 if years <= 2 else (0.02 if years <= 5 else 0.04)


gross = {"H1": 10_000 * rate(7), "H2": 8_000 * rate(3)}
print(f"  想定元本に掛ける率: H1（7年） {rate(7):.0%} -> {gross['H1']:.0f}、H2（3年） {rate(3):.0%} -> {gross['H2']:.0f}")


def net_std(trades, side):
    """side=+1: 銀行Aが受け取る IM（相手の側の倒産に備える）。-1: 相手が受け取る IM"""
    g = sum(gross[t] for t in trades)
    vals = [side * VH[t] for t in trades]
    rc_net = max(sum(vals), 0.0)
    rc_gross = sum(max(v, 0.0) for v in vals)
    ngr = rc_net / rc_gross if rc_gross > 0 else 0.0
    return 0.4 * g + 0.6 * ngr * g, g, ngr


print(f"  H1 を D1、H2 を D2 と別々に結ぶと、1取引ずつで打ち消しがないので、表の総額のまま（NGR を1とする）。"
      f"IM は双方向に差し入れる: 銀行Aと D1 がそれぞれ {gross['H1']:.0f}、銀行Aと D2 がそれぞれ {gross['H2']:.0f}。銀行Aが差し入れる合計 {gross['H1'] + gross['H2']:.0f}")
for side, who in [(-1, "銀行Aが差し入れる"), (+1, "銀行Aが受け取る")]:
    v, g, ngr = net_std(["H1", "H2"], side)
    print(f"  H1 と H2 を同じ相手と結ぶと（総額 {g:.0f}）: {who} IM {v:.1f}（NGR {ngr:.2f}）")
print("  式: 正味の IM = 0.4 × 総額 + 0.6 × NGR × 総額。NGR = 差し引き後の再構築コスト ÷ 差し引き前の再構築コスト")

header("2. モデルで出す IM（99%、10日、荒れた時期を含む500日）")


def windows(n):
    out = []
    for e in range(n - 1, ND):
        out.append([sum(CH[k][i] for k in range(e - n + 1, e + 1)) for i in range(NF)])
    return out


W10 = windows(10)
W5 = windows(5)


def q_loss(pls, p=0.99):
    s = sorted(pls)
    k = int(math.floor((1 - p) * len(s)))   # 悪い方から数えた番号（0 から）
    return -s[k]


PL10 = {h: [pl_h(x, [h]) for x in W10] for h in VH}
PL5 = {h: [pl_h(x, [h]) for x in W5] for h in VH}
print(f"  10日の動き {len(W10)} 個、5日の動き {len(W5)} 個（悪い方から {int((1 - 0.99) * len(W10)) + 1} 番目を 99% の所とする）")
im = {}
for name, hs in [("H1 だけ", ["H1"]), ("H2 だけ", ["H2"]), ("H1 と H2", ["H1", "H2"])]:
    a_loss = [sum(PL10[h][i] for h in hs) for i in range(len(W10))]
    # 銀行Aが受け取る IM：相手が倒れたとき、銀行Aの側の時価が上がる分（相手から見た損）に備える -> 銀行Aの得の99%
    rec = q_loss([-v for v in a_loss])
    post = q_loss(a_loss)
    im[name] = (rec, post)
    print(f"  {name}: 銀行Aが受け取る {rec:.2f}、銀行Aが差し入れる {post:.2f}")
print(f"  清算機関を通さず、H1 を D1、H2 を D2 と結ぶと、銀行Aが差し入れる IM の合計: {im['H1 だけ'][1] + im['H2 だけ'][1]:.2f}")
print(f"  2本を同じ相手（または同じ清算機関）にまとめると: {im['H1 と H2'][1]:.2f}")

header("3. 清算機関（CCP）に預ける IM（99%、5日。2本をまとめる）")
a5 = [PL5["H1"][i] + PL5["H2"][i] for i in range(len(W5))]
ccp_im = q_loss(a5)
print(f"  銀行Aが CCP に預ける IM: {ccp_im:.2f}")
print(f"  参考：10日なら {im['H1 と H2'][1]:.2f}。√2 で割ると {im['H1 と H2'][1] / math.sqrt(2):.2f}")
# 清算機関の向こう側：D1、D2 も CCP と取引。CCP はいつも買いと売りが釣り合う
print("  CCP から見ると: 銀行Aとの H1、H2 の反対側に、D1、D2 との取引がある。CCP の持ち高は差し引き0")

header("4. 変動証拠金（VM）とお金の出入り：B社との取引には担保がない場合")
# 毎日の H1+H2 の損益 = 毎日の VM の受け払い（銀行Aから見て、マイナスは払う）
daily = [pl_h(CH[k], ["H1", "H2"]) for k in range(ND)]
cum, worst, wst = 0.0, 0.0, None
best21 = None
for e in range(20, ND):
    s = sum(daily[e - 20:e + 1])
    if best21 is None or s < best21[0]:
        best21 = (s, e)
s, e = best21
print(f"  21営業日（約1か月）で最も大きい VM の支払い: {-s:.2f}（{ex6.DATES[e - 20 + 1]}〜{ex6.DATES[e + 1]}）")
print(f"  同じ期間の T1+T2 の時価の動き: {-s:+.2f}（B社からは担保を受け取らないので、お金は入らない）")
d1 = min(range(ND), key=lambda k: daily[k])
print(f"  1日で最も大きい VM の支払い: {-daily[d1]:.2f}（{ex6.DATES[d1 + 1]}）")
# 直近24か月（500日）で、30日の正味の担保の出入りの最大（LCR の過去の見方に近い）
mx = max(abs(sum(daily[e - 20:e + 1])) for e in range(20, ND))
print(f"  500日のうち、21営業日の正味の出入りの大きさの最大: {mx:.2f}")

header("5. 清算機関の損失の負担の順序（仮の数）")
MEM = {"A": (60.0, 15.0), "D1": (80.0, 20.0), "D2": (70.0, 18.0), "D3": (50.0, 12.0), "D4": (40.0, 10.0)}   # (IM, 清算基金の拠出)
SKIN = 10.0
loss = 140.0
print("  参加者（IM、清算基金の拠出）: " + "、".join(f"{k} ({v[0]:.0f}、{v[1]:.0f})" for k, v in MEM.items()))
print(f"  CCP 自身の資本の拠出 {SKIN:.0f}。D1 が倒れ、手じまいの損 {loss:.0f}")
rest = loss
steps = []
for name, amt in [("D1 の IM", MEM["D1"][0]), ("D1 の清算基金", MEM["D1"][1]), ("CCP 自身の資本", SKIN)]:
    use = min(rest, amt)
    steps.append((name, use, amt))
    rest -= use
others = {k: v[1] for k, v in MEM.items() if k != "D1"}
tot_o = sum(others.values())
use = min(rest, tot_o)
steps.append(("ほかの参加者の清算基金", use, tot_o))
rest -= use
for name, u, amt in steps:
    print(f"    {name}: {u:.0f} を使う（あるのは {amt:.0f}）")
share = {k: use * v / tot_o for k, v in others.items()}
print("    ほかの参加者の清算基金の負担（拠出に比例）: " + "、".join(f"{k} {v:.2f}" for k, v in share.items()))
print(f"    残り {rest:.0f}")
for L2 in (200.0,):
    r = L2 - MEM["D1"][0] - MEM["D1"][1] - SKIN - tot_o
    print(f"  損が {L2:.0f} なら、清算基金を使い切ってなお {max(r, 0):.0f} 足りない -> 参加者に追加の負担を求める段階へ")

header("6. 清算基金の大きさ：最も大きい2社の倒産に備える（カバー2、仮の数）")
STRESS = {"A": 25.0, "D1": 48.0, "D2": 41.0, "D3": 20.0, "D4": 9.0}   # 極端な市場で、IM を超えて出る損
top2 = sorted(STRESS.values(), reverse=True)[:2]
print("  極端な市場で、IM を超えて出る損: " + "、".join(f"{k} {v:.0f}" for k, v in STRESS.items()))
print(f"  最も大きい2社（D1、D2）の合計 {sum(top2):.0f} -> 清算基金はこれ以上にする。1社だけなら {top2[0]:.0f}")
tot_s = sum(STRESS.values())
print("  拠出を損の大きさに比例させると: " + "、".join(f"{k} {sum(top2) * v / tot_s:.2f}" for k, v in STRESS.items()))
