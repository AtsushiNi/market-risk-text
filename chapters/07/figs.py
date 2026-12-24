"""⑦の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import importlib.util
import io
import pathlib

# examples.py は⑥の examples.py を同じ名前で読み込むので、⑦の方は別の名前で読み込む。印字は捨てる
_spec = importlib.util.spec_from_file_location("ch07_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def yen(v, nd=2):
    return f"{v:+.{nd}f}".replace("-", "−")


# ---- 図1：古い方の1年の、毎日の損益と、その日の VaR（1.4節）
idx = ex.OLD
pls = [ex.ALL_PL[i] for i in idx]
vars_ = [ex.var_on(i) for i in idx]
dates = [ex.ALL_DATES[i] for i in idx]
L, R, T, B = 44, 350, 14, 200
v0, v1 = -100.0, 100.0
X = lambda k: L + k / (len(idx) - 1) * (R - L)
Y = lambda v: T + (v1 - v) / (v1 - v0) * (B - T)
body = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="4" y="{Y(v) + 4:.1f}">{v:.0f}</text>'.replace("-", "−") for v in (-80, -40, 40, 80))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/><text x="4" y="{Y(0) + 4:.1f}">0</text>'
ticks = [k for k, d in enumerate(dates) if d.month in (1, 4, 7, 10) and (k == 0 or dates[k - 1].month != d.month)]
body += "".join(f'<text x="{X(k):.1f}" y="{B + 18}" text-anchor="middle">{dates[k].month}月</text>' for k in ticks)
s0, s1 = ex.ex6.STRESS[0], ex.ex6.STRESS[-1]
ks0, ks1 = s0 + 1, s1 + 1                    # ⑥の番号 k の動きは、全体の番号 250+k の日。古い方の1年の中では k
body += f'<rect x="{X(ks0):.1f}" y="{T}" width="{X(ks1) - X(ks0):.1f}" height="{B - T}" fill="currentColor" opacity="0.06"/>'
body += f'<text class="lg" x="{(X(ks0) + X(ks1)) / 2:.1f}" y="{T + 14}" text-anchor="middle">荒れた時期</text>'
hit = {d for d, _, _ in ex.h_old}
body += "".join(f'<circle class="lg" opacity="0.35" cx="{X(k):.1f}" cy="{Y(p):.1f}" r="1.6"/>'
                for k, p in enumerate(pls) if dates[k] not in hit)
body += f'<polyline class="ln" points="{" ".join(f"{X(k):.1f},{Y(-v):.1f}" for k, v in enumerate(vars_))}"/>'
for k, p in enumerate(pls):
    if dates[k] in hit:
        body += f'<circle class="pt" cx="{X(k):.1f}" cy="{Y(p):.1f}" r="4"/>'
kw = min(range(len(pls)), key=lambda k: pls[k])
body += (f'<text class="em" x="{X(kw) - 8:.1f}" y="{Y(pls[kw]) + 4:.1f}" text-anchor="end">{dates[kw].month}月{dates[kw].day}日 {yen(pls[kw])}</text>'
         f'<text class="em" x="{X(8):.1f}" y="{Y(-vars_[0]) + 18:.1f}">−VaR の線</text>')
label = (f"横軸は2025年1月14日から12月29日までの250日、縦軸はその日の損益（百万円）。線はその日の VaR を負にしたもの。"
         f"線より下に出た超過の日は{len(hit)}日で、うち5日が4月下旬から10月上旬の荒れた時期にある。最も大きい超過は {dates[kw].month}月{dates[kw].day}日の {yen(pls[kw])}。")
svg = f'<svg class="chart" viewBox="0 0 360 228" role="img" aria-label="{label}">{body}</svg>'
save("backtest_old", svg,
     f"図　古い方の1年の、毎日の損益（点）と、その日の99%の VaR（線。損の側に描いた）。色の濃い点が、VaR を超えて損をした{len(hit)}日。"
     f"荒れた時期に入ってから VaR が追いつくまでの間に、超過が続けて出ている。過去の値動きは仮想のもの。")

# ---- 図2：シナリオごとの損益（3.1節、3.2節）
names = {"S1": "S1 金利 平行 +100bp", "S2": "S2 短い期間ほど上がる", "S3": "S3 急な円高",
         "S4": "S4 急な円安", "S5": "S5 S2 と S3 が同時に"}
rows = [("過去で最も悪い10日間", ex.best[0])] + [(names[k[:2]], ex.pl(x)) for k, x in ex.SC.items()]
rows.append(("参考：VaR（99%、1日）", -ex.ex6.VAR99))
L, R, T = 172, 350, 8
H = 26
v0 = -560.0
X = lambda v: R - v / v0 * (R - L)
B = T + H * len(rows)
body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{B}"/>'
               f'<text x="{X(v):.1f}" y="{B + 16}" text-anchor="middle">{v:.0f}</text>'.replace("-", "−") for v in (-400, -200))
body += f'<line class="zr" x1="{R}" x2="{R}" y1="{T}" y2="{B}"/><text x="{R}" y="{B + 16}" text-anchor="middle">0</text>'
for j, (n, v) in enumerate(rows):
    y = T + j * H
    cls = 'class="lg" opacity="0.35"' if j in (0, len(rows) - 1) else 'class="pt"'
    body += (f'<text x="4" y="{y + 17}">{n}</text>'
             f'<rect {cls} x="{X(v):.1f}" y="{y + 5}" width="{R - X(v):.1f}" height="{H - 10}"/>'
             f'<text class="em" x="{X(v) - 4:.1f}" y="{y + 17}" text-anchor="end">{yen(v)}</text>')
label = "シナリオごとの5取引の損益（百万円）。" + "、".join(f"{n} {yen(v)}" for n, v in rows) + "。"
svg = f'<svg class="chart" viewBox="0 0 360 {B + 24}" role="img" aria-label="{label}">{body}</svg>'
save("scenarios", svg,
     f"図　今日の5取引に、過去の10日間と5つの仮のシナリオを当てた損益。一番下は比べるための1日の VaR。"
     f"どれも VaR を大きく超え、とくに円の金利が平行に上がる S1 が最も大きい。シナリオはこの章で仮に置いたもの。")
