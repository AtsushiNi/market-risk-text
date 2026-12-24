"""⑥の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import io
import math
import pathlib

with contextlib.redirect_stdout(io.StringIO()):   # examples.py は読み込むと出力を印字するので、ここでは捨てる
    import examples as ex

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def yen(v, nd=2):
    return f"{v:+.{nd}f}".replace("-", "−")


def num(v, nd=0):
    return f"{v:.{nd}f}".replace("-", "−")


# ---- 図1：ヒストリカル法の損益の分布（3節）
pls = ex.pls
var, es = ex.VAR99, ex.ES975
bins = {}
for v in pls:
    b = math.floor(v / 5) * 5
    bins[b] = bins.get(b, 0) + 1
lo, hi = -45, 30
L, R, T, B = 40, 350, 14, 200
ymax = 70
X = lambda v: L + (v - lo) / (hi - lo) * (R - L)
Y = lambda c: B - c / ymax * (B - T)
body = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(c):.1f}" y2="{Y(c):.1f}"/>'
               f'<text x="4" y="{Y(c) + 4:.1f}">{c}</text>' for c in (20, 40, 60))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>'
for b in range(lo, hi, 5):
    c = bins.get(b, 0)
    if not c:
        continue
    tail = b + 5 <= -25   # 悪い方から3日（VaR の線より左）
    cls = 'class="pt"' if tail else 'class="lg" opacity="0.35"'
    h = max(B - Y(c), 1.5)
    body += f'<rect {cls} x="{X(b) + 1:.1f}" y="{B - h:.1f}" width="{X(b + 5) - X(b) - 2:.1f}" height="{h:.1f}"/>'
    if tail:
        body += f'<text class="em" x="{X(b + 2.5):.1f}" y="{B - h - 5:.1f}" text-anchor="middle">{c}</text>'
body += "".join(f'<text x="{X(v):.1f}" y="{B + 18}" text-anchor="middle">{num(v)}</text>' for v in (-40, -20, 0, 20))
xv = X(-var)
body += (f'<line class="gd" x1="{xv:.1f}" x2="{xv:.1f}" y1="{T + 18}" y2="{B}"/>'
         f'<text class="em" x="{xv + 4:.1f}" y="{T + 30}">VaR {var:.2f}</text>'
         f'<text class="lg" x="{xv - 5:.1f}" y="{Y(17):.1f}" text-anchor="end">悪い方</text>'
         f'<text class="lg" x="{xv - 5:.1f}" y="{Y(17) + 16:.1f}" text-anchor="end">から3日</text>')
label = (f"横軸は今日の取引に過去の1日の動きを当てた損益（百万円、5刻み）、縦軸は日数。250日のうち、"
         f"0の近くに多くが集まり、損の側に長く伸びる。最も悪い日は {yen(min(pls))}。"
         f"悪い方から3番目の {yen(-var)} を VaR とした。")
svg = f'<svg class="chart" viewBox="0 0 360 228" role="img" aria-label="{label}">{body}</svg>'
save("hs_hist", svg,
     f"図　ヒストリカル法の250日分の損益。過去250営業日の各日の動きを、12月14日の5取引に当てて計算し直した。"
     f"色を付けた3本が悪い方から3日（{', '.join(yen(v) for v in sorted(pls)[:3])}）で、3番目の損 {var:.2f} を99%の VaR とした。"
     f"97.5%の ES（悪い方から6.25日分の平均）は {es:.2f}。過去の値動きは仮想のもの。")

# ---- 図2：デルタだけの見積もりと、計算し直した損益（4節）。ドル円の3取引、為替だけを動かす
pcts = [-3 + 0.25 * i for i in range(25)]
full, lin = [], []
for p in pcts:
    x = [0.0] * ex.NF
    x[ex.I_FX] = math.log(1 + p / 100)
    full.append(ex.pl(x, ["T3", "T4", "T5"]))
    lin.append(ex.S[ex.I_FX] * p)
L, R, T, B = 46, 350, 14, 196
x0, x1, v0, v1 = -3.0, 3.0, -10.5, 5.0
X = lambda p: L + (p - x0) / (x1 - x0) * (R - L)
Y = lambda v: T + (v1 - v) / (v1 - v0) * (B - T)
body = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="4" y="{Y(v) + 4:.1f}">{num(v)}</text>' for v in (-8, -4, 4))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/><text x="4" y="{Y(0) + 4:.1f}">0</text>'
body += "".join(f'<text x="{X(p):.1f}" y="{B + 18}" text-anchor="middle">{"+" if p > 0 else ""}{num(p)}%</text>' for p in (-3, -2, -1, 0, 1, 2, 3))
body += f'<polyline class="ln" points="{" ".join(f"{X(p):.1f},{Y(v):.1f}" for p, v in zip(pcts, full))}"/>'
body += f'<polyline class="ln2" points="{X(-3):.1f},{Y(lin[0]):.1f} {X(3):.1f},{Y(lin[-1]):.1f}"/>'
fm3, fp3 = full[0], full[-1]
body += (f'<circle class="pt" cx="{X(-3):.1f}" cy="{Y(fm3):.1f}" r="4"/><circle class="pt" cx="{X(3):.1f}" cy="{Y(fp3):.1f}" r="4"/>'
         f'<text class="em" x="{X(-3) + 8:.1f}" y="{Y(fm3) + 4:.1f}">計算し直し {yen(fm3)}</text>'
         f'<text class="em" x="{X(3) - 6:.1f}" y="{Y(fp3) + 18:.1f}" text-anchor="end">{yen(fp3)}</text>'
         f'<text class="lg" x="{X(3) - 6:.1f}" y="{Y(lin[-1]) - 8:.1f}" text-anchor="end">デルタだけ {yen(lin[-1])}</text>'
         f'<text class="lg" x="{X(-3) + 4:.1f}" y="{Y(lin[0]) + 18:.1f}">{yen(lin[0])}</text>')
label = (f"横軸は為替の動き（−3%〜+3%）、縦軸はドル円の3取引（T3、T4、T5）の損益（百万円）。"
         f"デルタだけの見積もりは右上がりの直線で、−3%で{yen(lin[0])}、+3%で{yen(lin[-1])}。"
         f"計算し直した損益は下に曲がり、−3%で{yen(fm3)}、+3%で{yen(fp3)}。")
svg = f'<svg class="chart" viewBox="0 0 360 226" role="img" aria-label="{label}">{body}</svg>'
save("delta_vs_full", svg,
     f"図　為替だけを動かしたときの、ドル円の3取引（T3、T4、T5）の損益。点線は感応度（デルタ、1%あたり {yen(ex.S[ex.I_FX])}）を掛けただけの見積もり、"
     f"実線は時価を計算し直した値。T5 のガンマで下に曲がり、大きく動くとどちら向きでも見積もりより悪くなる。"
     f"分散共分散法は点線の側で計算している。")

# ---- 図3：窓の終わりの日ごとの VaR（6節）
roll = ex.roll
ends = [ex.DATES[s + 250] for s in range(len(roll))]
L, R, T, B = 40, 350, 14, 196
v0, v1 = 15.0, 55.0
X = lambda i: L + i / (len(roll) - 1) * (R - L)
Y = lambda v: T + (v1 - v) / (v1 - v0) * (B - T)
body = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="4" y="{Y(v) + 4:.1f}">{v:.0f}</text>' for v in (20, 30, 40, 50))
ticks = [i for i, d in enumerate(ends) if d.day <= 7 and d.month in (1, 4, 7, 10) and (i == 0 or ends[i - 1].month != d.month)]
body += "".join(f'<text x="{X(i):.1f}" y="{B + 18}" text-anchor="middle">{ends[i].year % 100}年{ends[i].month}月</text>' for i in ticks)
body += f'<polyline class="ln" points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(roll))}"/>'
di = ex.di
body += (f'<circle class="pt" cx="{X(0):.1f}" cy="{Y(roll[0]):.1f}" r="4"/>'
         f'<text class="em" x="{X(0) + 8:.1f}" y="{Y(roll[0]) - 6:.1f}">{roll[0]:.2f}（荒れた1年）</text>'
         f'<circle class="pt" cx="{X(len(roll) - 1):.1f}" cy="{Y(roll[-1]):.1f}" r="4"/>'
         f'<text class="em" x="{X(len(roll) - 1) - 6:.1f}" y="{Y(roll[-1]) + 20:.1f}" text-anchor="end">今日の窓 {roll[-1]:.2f}</text>'
         f'<text class="lg" x="{X(di) - 12:.1f}" y="{Y(roll[di - 1]) - 8:.1f}" text-anchor="end">荒れた日が抜けて下がる</text>')
label = (f"横軸は250日の窓の終わりの日（2025年12月29日〜2026年12月14日）、縦軸はその窓の動きを今日の取引に当てた99%の VaR（百万円）。"
         f"荒れた1年の {roll[0]:.2f} から、荒れた日が窓から抜けるにつれて階段のように下がり、2026年9月21日に {roll[di]:.2f} になって、今日まで変わらない。")
svg = f'<svg class="chart" viewBox="0 0 360 226" role="img" aria-label="{label}">{body}</svg>'
save("rolling_var", svg,
     f"図　250日の窓を1日ずつずらし、それぞれの窓の動きを12月14日の5取引に当てた99%の VaR。取引も今日の市場も同じで、変わるのは窓だけ。"
     f"荒れた日が窓から抜けるたびに、階段のように下がる。{ends[di].month}月{ends[di].day}日には、1日で {roll[di - 1]:.2f} から {roll[di]:.2f} に下がった。"
     f"その日に実際に出していた VaR ではない。過去の値動きは仮想のもの。")
