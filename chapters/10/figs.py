"""⑩の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力。約1分）"""
import contextlib
import importlib.util
import io
import pathlib

# examples.py は⑥の examples.py を同じ名前で読み込むので、⑩の方は別の名前で読み込む。印字は捨てる
_spec = importlib.util.spec_from_file_location("ch10_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


M = ex.MONTHS
L, R, T, B = 40, 350, 14, 220
X = lambda m: L + m / 84 * (R - L)


def axes(vmax, ticks):
    Y = lambda v: B - v / vmax * (B - T)
    s = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="4" y="{Y(v) + 4:.1f}">{v}</text>'
                for v in ticks if v)
    s += f'<line class="zr" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/><text x="4" y="{B + 4}">0</text>'
    s += "".join(f'<text x="{X(m):.1f}" y="{B + 18}" text-anchor="middle">{m // 12}年</text>' for m in (0, 12, 24, 36, 48, 60, 72, 84))
    return Y, s


def line(cls, vals, Y):
    pts = [(0, 0.0)] + [(m, vals[m]) for m in M]
    return f'<polyline {cls} points="{" ".join(f"{X(m):.1f},{Y(v):.1f}" for m, v in pts)}"/>'


# ---- 図1：EE と PFE 95%（3節）
Y, body = axes(600, (100, 200, 300, 400, 500, 600))
for m, lab, yy in ((6, "T4", T + 10), (12, "T3、T5", T + 10), (36, "T2", T + 10)):
    body += f'<line class="gd" x1="{X(m):.1f}" x2="{X(m):.1f}" y1="{T}" y2="{B}"/><text x="{X(m) + 3:.1f}" y="{yy}">{lab}</text>'
body += line('class="ln2"', ex.PFE_ALL, Y) + line('class="ln"', ex.EE_ALL, Y)
mpk = max(M, key=lambda m: ex.PFE_ALL[m])
body += f'<text class="lg" x="{X(60):.1f}" y="{Y(ex.PFE_ALL[60]) - 8:.1f}">PFE 95%</text>'
body += f'<text class="em" x="{X(60):.1f}" y="{Y(ex.EE_ALL[60]) - 8:.1f}">EE</text>'
label = (f"5取引を1つのネッティングセットにしたときの、月ごとの EE と PFE 95%。EE は1か月 {ex.EE_ALL[1]:.2f}、6か月 {ex.EE_ALL[6]:.2f}、"
         f"11か月 {ex.EE_ALL[11]:.2f}、12か月 {ex.EE_ALL[12]:.2f}。PFE 95% は{mpk}か月で最大 {ex.PFE_ALL[mpk]:.2f}。"
         "6か月、12か月、36か月で、取引の満期による段差がある。")
svg = f'<svg class="chart" viewBox="0 0 360 246" role="img" aria-label="{label}">{body}</svg>'
save("ee_pfe", svg,
     f"図　5取引を1つのネッティングセットにしたときの EE（実線）と PFE 95%（点線）。"
     f"PFE は{mpk}か月後に最大 {ex.PFE_ALL[mpk]:.2f}。点の縦線は、上に書いた取引の満期。満期の月と、T1 の毎年の支払日（4年後、5年後、6年後の下がり）で、線に段差ができる。最後の1年は平らで、7年後に T1 の満期で0になる。")

# ---- 図2：担保の条件ごとの EE（4節）
curves = {}
for name, col in ex.CASES:
    curves[name] = {m: ex.ee(ex.profile(ex.ALL, round(m / 12, 6), col)) for m in M}
Y, body = axes(300, (100, 200, 300))
style = {"担保なし": 'class="ln"', "閾値0、MPOR 10日": 'class="ln2"',
         "閾値0、MPOR 20日": 'class="ln2" opacity="0.5"', "閾値100、MPOR 10日": 'class="ln" opacity="0.4"'}
for name, _ in ex.CASES:
    body += line(style[name], curves[name], Y)
for j, (name, _) in enumerate(ex.CASES):     # 凡例は軸の下に2列で置く
    lx, ly = 40 + (j % 2) * 160, B + 40 + (j // 2) * 20
    body += f'<line {style[name]} x1="{lx}" x2="{lx + 26}" y1="{ly - 4}" y2="{ly - 4}"/><text class="lg" x="{lx + 32}" y="{ly}">{name}</text>'
label = ("担保の条件ごとの EE の月ごとの線。" + "、".join(f"{n}：1年後 {curves[n][12]:.2f}" for n, _ in ex.CASES) +
         "。担保があると、EE は時間とともに積み上がらない。")
svg = f'<svg class="chart" viewBox="0 0 360 290" role="img" aria-label="{label}">{body}</svg>'
save("collateral", svg,
     "図　担保（VM）の条件ごとの EE。担保なしでは EE が時間とともに積み上がるが、担保があると、"
     "残るのは MPOR の間の動きだけになり、低い所にとどまる。MPOR を延ばすと、閾値を置くと、その分だけ上がる。")
