"""⑫の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力。約1分）"""
import contextlib
import importlib.util
import io
import pathlib

# examples.py は⑩を読み込み、⑩は⑥を同じ名前で読み込むので、⑫の方は別の名前で読み込む。印字は捨てる
_spec = importlib.util.spec_from_file_location("ch12_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def sg(v):
    return f"{v:+.2f}".replace("-", "−")


# ---- 図1：EE の線（上）と、年ごとの CVA の棒（下）（1節）
L, R = 44, 350
X = lambda m: L + m / 84 * (R - L)
# 上：EE
T1_, B1_ = 30, 130
Y1 = lambda v: B1_ - v / 300 * (B1_ - T1_)
body = '<text class="lg" x="4" y="10">EE（⑩、担保なし）</text>'
body += "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y1(v):.1f}" y2="{Y1(v):.1f}"/><text x="4" y="{Y1(v) + 4:.1f}">{v}</text>' for v in (100, 200, 300))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{B1_}" y2="{B1_}"/>'
pts = [(0, 0.0)] + [(m, ex.EE[m]) for m in ex.MONTHS]
body += f'<polyline class="ln" points="{" ".join(f"{X(m):.1f},{Y1(v):.1f}" for m, v in pts)}"/>'
# 下：年ごとの CVA
T2_, B2_ = 176, 280
parts = [sum(ex.rows[m] for m in ex.MONTHS if (y - 1) * 12 < m <= y * 12) for y in range(1, 8)]
Y2 = lambda v: B2_ - v / 3 * (B2_ - T2_)
body += f'<text class="lg" x="4" y="{T2_ - 14}">年ごとの CVA（合計 {ex.cva:.2f}）</text>'
body += "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y2(v):.1f}" y2="{Y2(v):.1f}"/><text x="4" y="{Y2(v) + 4:.1f}">{v}</text>' for v in (1, 2, 3))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{B2_}" y2="{B2_}"/><text x="4" y="{B2_ + 4}">0</text>'
for y, v in enumerate(parts, start=1):
    x0, x1 = X((y - 1) * 12) + 4, X(y * 12) - 4
    body += f'<rect class="pt" x="{x0:.1f}" y="{Y2(v):.1f}" width="{x1 - x0:.1f}" height="{B2_ - Y2(v):.1f}"/>'
    body += f'<text class="em" x="{(x0 + x1) / 2:.1f}" y="{Y2(v) - 4:.1f}" text-anchor="middle">{v:.2f}</text>'
body += "".join(f'<text x="{X(m):.1f}" y="{B2_ + 18}" text-anchor="middle">{m // 12}年</text>' for m in (0, 12, 24, 36, 48, 60, 72, 84))
label = ("上は⑩の担保なしの EE の月ごとの線、下は年ごとの CVA の棒。" + "、".join(f"{y}年目 {v:.2f}" for y, v in enumerate(parts, 1)) +
         f"。合計 {ex.cva:.2f}。EE が大きい3〜5年目の分が大きい。")
svg = f'<svg class="chart" viewBox="0 0 360 306" role="img" aria-label="{label}">{body}</svg>'
save("cva_years", svg,
     f"図　⑩の EE（上）と、年ごとの CVA（下）。CVA は、EE にその月に倒れる確率と割引を掛けて足したもの。"
     f"EE が大きい4年目の分が最も大きく、1年目の分は全体の {parts[0] / ex.cva:.0%} にとどまる。")

# ---- 図2：担保と新しい取引で CVA がどう変わるか（2、3節）
txt = pathlib.Path(__file__).with_name("examples_output.txt").read_text(encoding="utf-8")
import re
c0 = float(re.search(r"閾値0、MPOR 10日: CVA ([\d.]+)", txt).group(1))
c100 = float(re.search(r"閾値100、MPOR 10日: CVA ([\d.]+)", txt).group(1))
rows = [("担保なし（5取引）", ex.cva), ("閾値100、MPOR 10日", c100), ("閾値0、MPOR 10日", c0), ("新しい取引を足す（6取引）", ex.c_with)]
L, R = 170, 320
X = lambda v: L + v / 12 * (R - L)
H = 30
B = 6 + H * len(rows)
body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="6" y2="{B}"/><text x="{X(v):.1f}" y="{B + 16}" text-anchor="middle">{v}</text>' for v in (4, 8, 12))
body += f'<line class="zr" x1="{L}" x2="{L}" y1="6" y2="{B}"/><text x="{L}" y="{B + 16}" text-anchor="middle">0</text>'
for j, (n, v) in enumerate(rows):
    y = 6 + j * H
    cls = 'class="pt"' if j == 0 else 'class="pt" opacity="0.55"'
    body += (f'<text x="4" y="{y + 19}">{n}</text><rect {cls} x="{L}" y="{y + 7}" width="{X(v) - L:.1f}" height="{H - 12}"/>'
             f'<text class="em" x="{X(v) + 4:.1f}" y="{y + 20}">{v:.2f}</text>')
label = "B社との取引の CVA。" + "、".join(f"{n} {v:.2f}" for n, v in rows) + "。"
svg = f'<svg class="chart" viewBox="0 0 360 {B + 24}" role="img" aria-label="{label}">{body}</svg>'
save("cva_compare", svg,
     f"図　B社との取引の CVA。担保を受け渡すと、EE が下がる分だけ CVA も下がる。"
     f"新しい取引（銀行Aが固定を払う5年のスワップ）は、それだけなら CVA {ex.c_alone:.2f} だが、5取引に足すと、打ち消しが効いて、全体の CVA は {ex.cva:.2f} から {ex.c_with:.2f} に下がる（{sg(ex.c_with - ex.cva)}）。")

# ---- 図3：xVA の内訳の積み上げ（6節）
items = ex.items
L, R = 96, 320
X = lambda v: L + v / 20 * (R - L)
y = 40
body = ""
acc = 0.0
styles = ['class="pt"', 'class="lg" opacity="0.5"', 'class="pt" opacity="0.6"', 'class="pt" opacity="0.35"']
for j, (n, v) in enumerate(items):
    x0, x1 = sorted((X(acc), X(acc + v)))
    yy = y + j * 30
    body += f'<rect {styles[j]} x="{x0:.1f}" y="{yy}" width="{max(x1 - x0, 1.5):.1f}" height="20"/>'
    body += f'<text x="4" y="{yy + 15}">{n.replace("（差し引く）", "")} {sg(v)}</text>'
    if j:
        body += f'<line class="gd" x1="{X(acc):.1f}" x2="{X(acc):.1f}" y1="{yy - 10}" y2="{yy}"/>'
    acc += v
yy = y + len(items) * 30
body += f'<rect class="pt" x="{L}" y="{yy}" width="{X(acc) - L:.1f}" height="20"/><text class="em" x="4" y="{yy + 15}">合計 {acc:.2f}</text>'
body += f'<line class="zr" x1="{L}" x2="{L}" y1="{y - 6}" y2="{yy + 26}"/>'
body += f'<line class="ln2" x1="{X(14.0):.1f}" x2="{X(14.0):.1f}" y1="{y - 16}" y2="{yy + 26}"/><text x="{X(14.0):.1f}" y="{y - 22}" text-anchor="middle">①の T1 の利ざや 14.0</text>'
body += "".join(f'<text x="{X(v):.1f}" y="{yy + 44}" text-anchor="middle">{v}</text>' for v in (0, 5, 10, 15, 20))
label = "xVA の内訳の積み上げ。" + "、".join(f"{n} {sg(v)}" for n, v in items) + f"、合計 {acc:.2f}。①の T1 の利ざや 14.0 より大きい。"
svg = f'<svg class="chart" viewBox="0 0 360 {yy + 52}" role="img" aria-label="{label}">{body}</svg>'
save("xva_stack", svg,
     f"図　B社との5取引の値段に乗る調整（銀行Aから見て引く額）。CVA が最も大きく、DVA はわずかに差し引く側。"
     f"合計 {acc:.2f} は、①の T1 の利ざや 14.0（7年分、点線）を超える。5取引全体と T1 1本の比べなので、大きさの目安として見る。")
