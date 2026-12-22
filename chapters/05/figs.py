"""⑤の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import io
import pathlib

with contextlib.redirect_stdout(io.StringIO()):   # examples.py は読み込むと出力を印字するので、ここでは捨てる
    import examples as ex

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def yen(v, nd=2):
    return f"{v:+.{nd}f}".replace("-", "−")


# ---- 図1：期間ごとの感応度（2節）。T1 と T2 を点ごとの棒で
names = ex.PILLAR_NAMES[:8]          # 半年〜7年（8年以降は0）
g1 = ex.gps["T1"][:8]
g2 = ex.gps["T2"][:8]
L, R, T, B = 46, 350, 16, 220
y0, y1 = -8.0, 3.0
Y = lambda v: T + (y1 - v) / (y1 - y0) * (B - T)
w = (R - L) / len(names)
body = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="4" y="{Y(v) + 4:.1f}">{yen(v, 0) if v else "0"}</text>' for v in (-6, -4, -2, 2))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>'
for i, (n, a, b) in enumerate(zip(names, g1, g2)):
    x = L + i * w
    for j, (v, cls) in enumerate([(a, "pt"), (b, "lg")]):
        top, bot = (Y(v), Y(0)) if v > 0 else (Y(0), Y(v))
        h = max(bot - top, 0.6)
        body += f'<rect class="{cls}" x="{x + 6 + j * (w / 2 - 4):.1f}" y="{top:.1f}" width="{w / 2 - 8:.1f}" height="{h:.1f}"/>'
    body += f'<text x="{x + w / 2:.1f}" y="{B + 18}" text-anchor="middle">{n}</text>'
body += (f'<text class="em" x="{L + 7 * w - 2:.1f}" y="{Y(-4.5):.1f}" text-anchor="end">T1 の7年 {yen(g1[7])}</text>'
         f'<text class="lg" x="{L + 3 * w + w / 2:.1f}" y="{Y(g2[3]) - 6:.1f}" text-anchor="middle">T2 の3年 {yen(g2[3])}</text>'
         f'<rect class="pt" x="{L + 8}" y="{Y(-2.6):.1f}" width="12" height="12"/><text class="lg" x="{L + 26}" y="{Y(-2.6) + 11:.1f}">T1（固定を受け取る）</text>'
         f'<rect class="lg" x="{L + 8}" y="{Y(-3.6):.1f}" width="12" height="12"/><text class="lg" x="{L + 26}" y="{Y(-3.6) + 11:.1f}">T2（固定を払う）</text>')
label = ("横軸は動かす点（半年〜7年）、縦軸は1bp 上げたときの時価の変化（百万円）。T1 は7年に "
         f"{yen(g1[7])}、1〜6年はどれも0.03未満。T2 は3年に {yen(g2[3])}、1年と2年に0.02未満。8年以降はどちらも0。")
svg = f'<svg class="chart" viewBox="0 0 360 248" role="img" aria-label="{label}">{body}</svg>'
both = ex.par_all["T1"] + ex.par_all["T2"]
save("grid",
     svg,
     f"図　T1 と T2 の期間ごとの感応度。点を1つずつ1bp 上げて、時価を計算し直した変化。"
     f"T1 は7年、T2 は3年に集まる。2つを足した平行の感応度は {yen(both)} だが、"
     f"中身は3年の上向きと7年の下向きに分かれている。8年以降の点は、どちらの取引にも効かない。市場の値は仮想のもの。")

# ---- 図2：T5 のデルタは今の為替で変わる（3節）
spots = [146.25 + i * 0.5 for i in range(41)]
deltas = [ex.fx_delta("T5", ex.M0.copy(spot=s)) for s in spots]
L, R, T, B = 50, 350, 14, 196
x0, x1, d0, d1 = 146.25, 166.25, -16.0, -5.0
X = lambda s: L + (s - x0) / (x1 - x0) * (R - L)
Y = lambda v: T + (d1 - v) / (d1 - d0) * (B - T)
grid = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="4" y="{Y(v) + 4:.1f}">{yen(v, 0)}</text>' for v in (-14, -12, -10, -8))
xt = "".join(f'<text x="{X(s):.1f}" y="{B + 18}" text-anchor="middle">{s:.2f}</text>' for s in (146.25, 151.25, 156.25, 161.25, 166.25))
line = " ".join(f"{X(s):.1f},{Y(v):.1f}" for s, v in zip(spots, deltas))
d_now = ex.delta["T5"]
g = ex.gamma["T5"]
tang = " ".join(f"{X(s):.1f},{Y(d_now + g * (s - ex.SPOT)):.1f}" for s in (151.25, 161.25))
pts = [(s, ex.fx_delta("T5", ex.M0.copy(spot=s))) for s in (146.25, 156.25, 166.25)]
dots = "".join(f'<circle class="pt" cx="{X(s):.1f}" cy="{Y(v):.1f}" r="4"/>' for s, v in pts)
txt = (f'<text class="em" x="{X(156.25) + 8:.1f}" y="{Y(d_now) - 8:.1f}">今 {yen(d_now)}</text>'
       f'<text class="lg" x="{X(146.25) + 10:.1f}" y="{Y(pts[0][1]) - 4:.1f}">{yen(pts[0][1])}</text>'
       f'<text class="lg" x="{X(166.25) - 6:.1f}" y="{Y(pts[2][1]) - 10:.1f}" text-anchor="end">{yen(pts[2][1])}</text>'
       f'<text class="lg" x="{X(158.5):.1f}" y="{Y(-9.0):.1f}">傾き＝ガンマ {yen(g, 3)}</text>')
label = (f"横軸は今の為替（146.25〜166.25円）、縦軸は銀行から見た T5 のデルタ（百万円／円）。"
         f"146.25円で{yen(pts[0][1])}、156.25円で{yen(d_now)}、166.25円で{yen(pts[2][1])}。"
         f"円安になるほどマイナスが大きくなる。今の点での傾きがガンマ {g:+.3f}。")
svg = (f'<svg class="chart" viewBox="0 0 360 226" role="img" aria-label="{label}">{grid}{xt}'
       f'<polyline class="ln" points="{line}"/><polyline class="ln2" points="{tang}"/>{dots}{txt}</svg>')
save("t5_delta", svg,
     f"図　銀行から見た T5 のデルタ（今の為替が1円動いたときの時価の変化）を、今の為替を変えて計算し直したもの。"
     f"ほかの市場の値は12月14日のまま。円安になるほど B社が行使しそうになり、銀行のマイナスが大きくなる。"
     f"点線は今の点での傾きで、これがガンマ。市場の値は仮想のもの。")

# ---- 図3：損益の内訳（5節）
parts = [
    ("1日の経過（セータ）", sum(ex.theta.values())),
    ("円の金利", sum(sum(ex.gps[t][i] * ex.moves_bp[i] for i in range(11)) for t in ex.TRADES)),
    ("為替（デルタ）", sum(ex.delta[t] * ex.dS for t in ex.TRADES)),
    ("為替（ガンマ）", sum(0.5 * ex.gamma[t] * ex.dS ** 2 for t in ex.TRADES)),
    ("ボラティリティ（ベガ）", sum(ex.vg[t] * ex.dsig * 100 for t in ex.TRADES)),
]
expl = sum(v for _, v in parts)
actual = sum(ex.full.values())
parts.append(("説明できない残り", actual - expl))
scale = 100 / 22.0   # 百万円あたりの % 幅
items = ""
for lab, v in parts:
    wpct = min(abs(v) * scale, 100)
    style = ""
    items += (f'<li><span class="d">{yen(v)}</span><span class="e">{lab}'
              f'<span class="bar" style="width:{wpct:.1f}%;{style}"></span></span></li>')
items += f'<li class="hit"><span class="d">{yen(actual)}</span><span class="e">計算し直した変化（5取引の合計）</span></li>'
save("pl_explain", f'<ol class="tl">{items}</ol>',
     f"図　12月14日から15日までの5取引の時価の変化 {yen(actual)} を、前日に計算した感応度と市場の動きで分けたもの。"
     f"棒の長さは額の大きさで、符号は左の数で示した。金利の動きが最も大きく効き、"
     f"為替のデルタは5取引でほとんど打ち消し合っている。説明できない残りは {yen(actual - expl)}。市場の値は仮想のもの。")
print("ok")
