"""⑧の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import importlib.util
import io
import pathlib

# examples.py は⑥の examples.py を同じ名前で読み込むので、⑧の方は別の名前で読み込む。印字は捨てる
_spec = importlib.util.spec_from_file_location("ch08_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def sg(v, nd=2):
    return f"{v:+.{nd}f}".replace("-", "−")


# ---- 図1：⑤⑥の点の感応度を、規制の期間の点に配り直す（4.3節）
src = {tau: sum(ex.SENS[i].values()) for i, tau in enumerate(ex.ex6.PILLARS)}
reg = dict(ex.jpy_bp)
L, R = 96, 350
Xt = lambda t: L + (t - 2) / 8 * (R - L)       # 2年〜10年だけを描く
v0, v1 = -7.5, 3.0
def band(top, bottom):
    return lambda v: top + (v1 - v) / (v1 - v0) * (bottom - top)
Y1, Y2 = band(14, 104), band(160, 250)
body = ""
for Y, data, cls, t1, t2 in ((Y1, src, 'class="lg" opacity="0.45"', "⑤⑥の点", "（1年ごと）"),
                              (Y2, reg, 'class="pt"', "規制の点", "（3、5、10年）")):
    body += f'<line class="zr" x1="{L}" x2="{R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>'
    body += f'<text class="lg" x="4" y="{Y(0) - 4:.1f}">{t1}</text><text x="4" y="{Y(0) + 14:.1f}">{t2}</text>'
    for t, v in data.items():
        if abs(v) < 0.5:
            continue
        y0, y1 = sorted((Y(0), Y(v)))
        body += f'<rect {cls} x="{Xt(t) - 8:.1f}" y="{y0:.1f}" width="16" height="{max(y1 - y0, 1):.1f}"/>'
        body += f'<text class="em" x="{Xt(t) + (0 if v < 0 else 12):.1f}" y="{(y1 + 15) if v < 0 else (y0 + 10):.1f}" text-anchor="{"middle" if v < 0 else "start"}">{sg(v)}</text>'
body += "".join(f'<text x="{Xt(t):.1f}" y="{Y2(v0) + 22:.1f}" text-anchor="middle">{t:g}年</text>' for t in (3, 5, 7, 10))
y7 = Y1(src[7.0]) + 22
for t, w in ((5, "60%"), (10, "40%")):
    body += (f'<line class="ln2" x1="{Xt(7):.1f}" y1="{y7:.1f}" x2="{Xt(t):.1f}" y2="{Y2(0) - 4:.1f}"/>'
             f'<text class="lg" x="{(Xt(7) + Xt(t)) / 2 + (-8 if t == 5 else 8):.1f}" y="{(y7 + Y2(0)) / 2:.1f}" text-anchor="{"end" if t == 5 else "start"}">{w}</text>')
label = (f"上は⑤⑥の点ごとの円の感応度（1bp あたり、5取引の合計）。3年 {sg(src[3.0])}、7年 {sg(src[7.0])} が大きい。"
         f"下は規制の点に配り直したもの。7年の分を5年に60%、10年に40%配り、5年 {sg(reg[5])}、10年 {sg(reg[10])} になる。")
svg = f'<svg class="chart" viewBox="0 0 360 {Y2(v0) + 30:.0f}" role="img" aria-label="{label}">{body}</svg>'
save("mapping", svg,
     f"図　円の金利の感応度（1bp あたり、5取引の合計）を、規制の期間の点に配り直す。規制の点にない7年の {sg(src[7.0], 4)} は、"
     f"近い2つの点（5年と10年）に、近い方ほど多く配る。小さい点（半年、1年、2年、4〜6年）は図では省いた。")

# ---- 図2：標準的方式と内部モデル方式の内訳（5.5節）
g_low = ex.girr_delta("低")
sa = [("金利のデルタ", g_low), ("為替のデルタ", ex.fx_delta), ("ベガ", ex.fx_vega), ("曲がり", ex.fx_curv)]
im = [("IMCC", ex.imcc), ("上乗せ", ex.ima - ex.imcc)]
L, R = 100, 352
vmax = 600.0
X = lambda v: L + v / vmax * (R - L)
body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="22" y2="184"/><text x="{X(v):.1f}" y="202" text-anchor="middle">{v}</text>'
               for v in (200, 400, 600))
body += f'<line class="zr" x1="{L}" x2="{L}" y1="22" y2="184"/><text x="{L}" y="202" text-anchor="middle">0</text>'
op = ["1", "0.7", "0.45", "0.25"]
for row, (name, parts, total) in enumerate((("標準的方式", sa, ex.sbm), ("内部モデル方式", im, ex.ima))):
    y = 30 + row * 84
    body += f'<text class="lg" x="4" y="{y + 22}">{name}</text>'
    acc = 0.0
    for j, (n, v) in enumerate(parts):
        body += f'<rect class="pt" opacity="{op[j]}" x="{X(acc):.1f}" y="{y}" width="{X(acc + v) - X(acc):.1f}" height="34"/>'
        tx = (X(acc) + X(acc + v)) / 2
        if X(acc + v) - X(acc) > 30:
            body += f'<text x="{tx:.1f}" y="{y - 4}" text-anchor="middle">{n}</text><text x="{tx:.1f}" y="{y + 50}" text-anchor="middle">{v:.2f}</text>'
        acc += v
    body += f'<text class="em" x="{X(total) + 5:.1f}" y="{y + 22}">{total:.2f}</text>'
small = "、".join(f"{n} {v:.2f}" for n, v in sa[1:2])
label = (f"標準的方式 {ex.sbm:.2f} の内訳は、金利のデルタ {g_low:.2f}、為替のデルタ {ex.fx_delta:.2f}、ベガ {ex.fx_vega:.2f}、曲がり {ex.fx_curv:.2f}（低のシナリオ）。"
         f"内部モデル方式 {ex.ima:.2f} は、IMCC {ex.imcc:.2f} に掛け目1.5を掛けたもの。")
svg = f'<svg class="chart" viewBox="0 0 360 212" role="img" aria-label="{label}">{body}</svg>'
save("sa_vs_ima", svg,
     f"図　同じ5取引の、標準的方式と内部モデル方式の資本。標準的方式は低のシナリオの内訳（為替のデルタ {ex.fx_delta:.2f} は細くて名前を省いた）。"
     f"内部モデル方式は、荒れた1年で測った IMCC に掛け目1.5を掛けた（上乗せは、掛け目で増えた分）。比は {ex.ima / ex.sbm:.2f}。60日の平均、NMRF、DRC は入れていない。")
