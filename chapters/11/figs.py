"""⑪の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import importlib.util
import io
import pathlib

# examples.py は⑥の examples.py を同じ名前で読み込むので、⑪の方は別の名前で読み込む。印字は捨てる
_spec = importlib.util.spec_from_file_location("ch11_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


# ---- 図1：清算機関を通す前と後（1節）
def node(x, y, name, w=64):
    return (f'<rect class="zr" fill="none" x="{x - w / 2}" y="{y - 14}" width="{w}" height="28" rx="4"/>'
            f'<text class="lg" x="{x}" y="{y + 5}" text-anchor="middle">{name}</text>')


def edge(x1, y1, x2, y2, lab, dx=0, dy=-6, cls="zr"):
    mx, my = (x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy
    return (f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
            f'<text x="{mx}" y="{my}" text-anchor="middle">{lab}</text>')


body = '<text class="lg" x="4" y="16">清算機関を通す前</text><text class="lg" x="4" y="176">通した後</text>'
y0 = 96
body += edge(68, y0, 98, y0, "T1、T2", dy=-20)
body += edge(162, y0 - 6, 302, 46, "H1", dx=-6, dy=-8)
body += edge(162, y0 + 6, 302, 146, "H2", dx=-6, dy=20)
body += node(36, y0, "B社") + node(130, y0, "銀行A") + node(326, 46, "D1", w=48) + node(326, 146, "D2", w=48)
y1 = 256
body += edge(68, y1, 98, y1, "T1、T2", dy=-20)
body += edge(162, y1, 202, y1, "H1、H2", dy=-20)
body += edge(262, y1 - 6, 302, 210, "") + edge(262, y1 + 6, 302, 302, "")
body += node(36, y1, "B社") + node(130, y1, "銀行A") + node(232, y1, "清算機関", w=60) + node(326, 210, "D1", w=48) + node(326, 302, "D2", w=48)
body += f'<text x="286" y="{y1 + 4}" text-anchor="start" font-size="11">反対側</text>'
label = ("清算機関を通す前は、銀行Aは B社と T1、T2、D1 と H1、D2 と H2 を、それぞれ別々に結ぶ。"
         "通した後は、H1 と H2 はどちらも清算機関との取引になり、清算機関はその反対側を D1、D2 と結ぶ。B社との T1、T2 は清算機関を通さない。")
svg = f'<svg class="chart" viewBox="0 0 360 322" role="img" aria-label="{label}">{body}</svg>'
save("network", svg,
     "図　清算機関を通す前と後の、銀行Aの相手のつながり。ノベーションの後、H1 と H2 は清算機関との1つのネッティングセットに入る。"
     "清算機関の持ち高は差し引き0。B社は事業会社なので、T1、T2 は清算機関を通さないまま残る。")

# ---- 図2：銀行Aが差し入れる IM の比べ（2、3節）
rows = [("別々の相手（D1、D2）", ex.im["H1 だけ"][1] + ex.im["H2 だけ"][1], "10日"),
        ("同じ相手にまとめる", ex.im["H1 と H2"][1], "10日"),
        ("清算機関", ex.ccp_im, "5日")]
sched = [("別々の相手（表）", ex.gross["H1"] + ex.gross["H2"]), ("同じ相手（表）", None)]
L, R = 150, 330
X = lambda v: L + v / 600 * (R - L)
H = 40
body = ""
for v in (200, 400, 600):
    body += f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="6" y2="{6 + H * 5}"/><text x="{X(v):.1f}" y="{6 + H * 5 + 16}" text-anchor="middle">{v}</text>'
body += f'<line class="zr" x1="{L}" x2="{L}" y1="6" y2="{6 + H * 5}"/><text x="{L}" y="{6 + H * 5 + 16}" text-anchor="middle">0</text>'
post_same = None
import re
txt = (pathlib.Path(__file__).with_name("examples_output.txt")).read_text(encoding="utf-8")
post_same = float(re.search(r"銀行Aが差し入れる IM ([\d.]+)（NGR", txt).group(1))
allrows = [(n, v, f"モデル、{d}", 'class="pt"') for n, v, d in rows] + \
          [("別々の相手", ex.gross["H1"] + ex.gross["H2"], "標準の表", 'class="pt" opacity="0.4"'),
           ("同じ相手にまとめる", post_same, "標準の表", 'class="pt" opacity="0.4"')]
for j, (n, v, how, cls) in enumerate(allrows):
    y = 6 + j * H
    body += (f'<text x="4" y="{y + 17}">{n}</text><text x="4" y="{y + 32}" font-size="11">{how}</text>'
             f'<rect {cls} x="{L}" y="{y + 9}" width="{X(v) - L:.1f}" height="{H - 18}"/>'
             f'<text class="em" x="{X(v) + 4:.1f}" y="{y + 24}">{(f"{v:.2f}" if how.startswith("モデル") else f"{v:g}")}</text>')
label = ("銀行Aが差し入れる IM。モデル（99%）で、別々の相手 " + f"{allrows[0][1]:.2f}、同じ相手 {allrows[1][1]:.2f}、清算機関（5日）{allrows[2][1]:.2f}。"
         f"規制の標準の表で、別々の相手 {allrows[3][1]:.0f}、同じ相手 {allrows[4][1]:.1f}。")
svg = f'<svg class="chart" viewBox="0 0 360 {6 + H * 5 + 24}" role="img" aria-label="{label}">{body}</svg>'
save("im_compare", svg,
     "図　H1 と H2 について、銀行Aが差し入れる IM。上の3本はモデル（過去500日の動きの99%）、下の2本は規制の標準の表。"
     "まとめると打ち消しが効いて下がり、清算機関では見る期間が5日に短くなるので、さらに下がる。表はモデルよりずっと大きい。")

# ---- 図3：損失の負担の順序（4節）
d1_im, d1_df = ex.MEM["D1"]
others = sum(v[1] for k, v in ex.MEM.items() if k != "D1")
layers = [("D1 の IM", d1_im, 'class="pt"'), ("D1 の清算基金", d1_df, 'class="pt" opacity="0.75"'),
          ("清算機関の資本", ex.SKIN, 'class="lg" opacity="0.5"'), ("ほかの参加者の清算基金", others, 'class="pt" opacity="0.4"')]
L, R = 20, 300
X = lambda v: L + v / 220 * (R - L)
y = 60
body = ""
acc = 0.0
for j, (n, v, cls) in enumerate(layers):
    body += f'<rect {cls} x="{X(acc):.1f}" y="{y}" width="{X(acc + v) - X(acc):.1f}" height="34" stroke="var(--bg)" stroke-width="1.5"/>'
    lx, ly = L + (j % 2) * 160, y + 60 + (j // 2) * 22
    body += f'<rect {cls} x="{lx}" y="{ly - 11}" width="12" height="12"/><text x="{lx + 18}" y="{ly}">{j + 1}. {n} {v:.0f}</text>'
    acc += v
body += f'<rect fill="none" class="gd" x="{X(acc):.1f}" y="{y}" width="{X(220) - X(acc):.1f}" height="34"/>'
body += f'<rect fill="none" class="gd" x="{L}" y="{y + 60 + 2 * 22 - 11}" width="12" height="12"/><text x="{L + 18}" y="{y + 60 + 2 * 22}">5. 追加の負担（参加者に求める）</text>'
for v, lab in ((ex.loss, "損 140"), (200, "損 200")):
    body += f'<line class="zr" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{y - 22}" y2="{y + 34}"/><text class="em" x="{X(v):.1f}" y="{y - 28}" text-anchor="middle">{lab}</text>'
body += f'<text x="{L}" y="{y + 60 + 3 * 22 + 4}">1 から順に使う。1〜4 の合計は {acc:.0f}</text>'
label = (f"損失の負担の順序。D1 の IM {d1_im:.0f}、D1 の清算基金 {d1_df:.0f}、清算機関の資本 {ex.SKIN:.0f}、ほかの参加者の清算基金 {others:.0f}、"
         f"その先は追加の負担。損 140 は、ほかの参加者の清算基金の途中で止まる。損 200 は、合計 {acc:.0f} を {200 - acc:.0f} 超える。")
svg = f'<svg class="chart" viewBox="0 0 360 200" role="img" aria-label="{label}">{body}</svg>'
save("waterfall", svg,
     f"図　D1 が倒れたときの損失の負担の順序（仮の数）。損 140 なら、ほかの参加者の清算基金を 30 使ったところで止まる。"
     f"損 200 なら、清算基金を使い切ってなお {200 - acc:.0f} 足りず、参加者に追加の負担を求める段階に進む。")
