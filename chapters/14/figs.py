"""⑭の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力。数秒）"""
import contextlib
import importlib.util
import io
import math
import pathlib

_spec = importlib.util.spec_from_file_location("ch14_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


SHORT = {
    "VaR（1日、99%、直近250日）": "VaR（⑥）",
    "ES（1日、97.5%、直近250日）": "ES（⑥）",
    "ストレス VaR（1日、99%、荒れた1年）": "ストレス VaR（⑥）",
    "市場リスクの資本（標準的方式）": "市場の資本・標準（⑧）",
    "市場リスクの資本（内部モデル方式）": "市場の資本・内部（⑧）",
    "EPE（1年間の EE の平均）": "EPE（⑩）",
    "PFE 95% の最大（7年の間）": "PFE の最大（⑩）",
    "CVA（会計の調整）": "CVA（⑫）",
    "xVA の合計（CVA − DVA + FVA + MVA）": "xVA の合計（⑫）",
    "SA-CCR の EAD": "EAD（⑬）",
    "取引相手の信用リスクの資本（8%）": "取引相手の資本（⑬）",
    "CVA の資本（BA-CVA）": "CVA の資本（⑬）",
    "レバレッジ比率のエクスポージャ": "レバレッジ（⑬）",
}

# ---- 図1：同じ5取引の数（対数の目盛り）（1節）
rows = [(SHORT[n], v) for n, _, v in ex.NUM if n in SHORT]
rows.sort(key=lambda r: r[1])
L, R = 150, 300
lo, hi = 10.0, 1000.0
X = lambda v: L + (math.log10(v) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (R - L)
H = 22
B = 6 + H * len(rows)
body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="6" y2="{B}"/><text x="{X(v):.1f}" y="{B + 16}" text-anchor="middle">{v:,.0f}</text>'
               for v in (10, 100, 1000))
for j, (n, v) in enumerate(rows):
    y = 6 + j * H
    body += (f'<text x="4" y="{y + 15}" font-size="12">{n}</text><line class="ax" x1="{L}" x2="{X(v):.1f}" y1="{y + 11}" y2="{y + 11}"/>'
             f'<circle class="pt" cx="{X(v):.1f}" cy="{y + 11}" r="4"/><text class="em" x="{X(v) + 8:.1f}" y="{y + 15}" font-size="12">{v:.2f}</text>')
label = "同じ5取引に、この本で出した数（対数の目盛り）。" + "、".join(f"{n} {v:.2f}" for n, v in rows) + "。"
svg = f'<svg class="chart" viewBox="0 0 360 {B + 24}" role="img" aria-label="{label}">{body}</svg>'
save("numbers", svg,
     "図　同じ5取引に、この本で出した13の数（時価 −21.43 を除く。横軸は対数の目盛り）。"
     "小さい方の CVA 11.17 と、大きい方の市場リスクの資本（標準的方式）589.15 は、50倍以上違う。どれも誤りではなく、答えている問いが違う。")

# ---- 図2：リスク・アセットの積み上げ（3節）
cols = [("標準的手法だけ", [a for _, a, _ in ex.ROWS]), ("内部モデルを使う", [b for _, _, b in ex.ROWS])]
names = ["信用（貸出）", "市場", "取引相手", "CVA", "オペ"]
styles = ['class="pt"', 'class="pt" opacity="0.75"', 'class="lg" opacity="0.6"', 'class="lg" opacity="0.35"', 'class="pt" opacity="0.4"']
T, B = 20, 230
Y = lambda v: B - v / 90000 * (B - T)
body = "".join(f'<line class="ax" x1="52" x2="300" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="4" y="{Y(v) + 4:.1f}">{v // 1000}千</text>'
               for v in (20000, 40000, 60000, 80000))
body += f'<line class="zr" x1="52" x2="300" y1="{B}" y2="{B}"/><text x="4" y="{B + 4}">0</text>'
for k, (cn, vals) in enumerate(cols):
    x = 80 + k * 110
    acc = 0.0
    for j, v in enumerate(vals):
        h = Y(acc) - Y(acc + v)
        body += f'<rect {styles[j]} x="{x}" y="{Y(acc + v):.1f}" width="70" height="{max(h, 0.8):.1f}" stroke="var(--bg)" stroke-width="0.8"/>'
        acc += v
    body += f'<text class="em" x="{x + 35}" y="{Y(acc) - 6:.1f}" text-anchor="middle">{acc:,.0f}</text>'
    body += f'<text x="{x + 35}" y="{B + 18}" text-anchor="middle">{cn}</text>'
floor = 0.725 * ex.RWA_SA
body += f'<line class="ln2" x1="70" x2="270" y1="{Y(floor):.1f}" y2="{Y(floor):.1f}"/><text x="272" y="{Y(floor) - 6:.1f}" font-size="11">72.5% の</text><text x="272" y="{Y(floor) + 8:.1f}" font-size="11">フロア</text><text class="em" x="272" y="{Y(floor) + 22:.1f}" font-size="11">{floor:,.0f}</text>'
for j, n in enumerate(names):
    lx, ly = 40 + (j % 3) * 110, B + 40 + (j // 3) * 18
    body += f'<rect {styles[j]} x="{lx}" y="{ly - 10}" width="11" height="11"/><text x="{lx + 16}" y="{ly}" font-size="12">{n}</text>'
label = (f"銀行Aのリスク・アセット。標準的手法だけなら {ex.RWA_SA:,.1f}、内部モデルを使うと {ex.RWA_IM:,.1f}。"
         f"72.5% のフロアは {floor:,.1f} で、内部モデルの合計を上回るので、使うリスク・アセットは {floor:,.1f}。")
svg = f'<svg class="chart" viewBox="0 0 360 {B + 66}" role="img" aria-label="{label}">{body}</svg>'
save("rwa", svg,
     f"図　銀行Aのリスク・アセットの内訳（仮の銀行）。ほとんどは貸出の信用リスク。内部モデルで {ex.RWA_IM:,.0f} まで下がっても、"
     f"標準的手法の 72.5%（点線、{floor:,.0f}）を下回れないので、使うのは {floor:,.0f}。5取引に関わるリスク・アセット（市場、取引相手、CVA）は全体の約1割。")

# ---- 図3：経済資本の内訳と分散の効果（4節）
ec = sorted(ex.EC, key=lambda r: -r[1])
L, R = 184, 306
X = lambda v: L + v / 6000 * (R - L)
H = 26
v0 = math.sqrt(sum(v * v for _, v in ex.EC))
rows = ec + [("単純な合計（相関 1）", ex.simple), (f"相関 {ex.RHO} で合わせる", ex.divers), ("相関 0 で合わせる", v0)]
B = 6 + H * len(rows)
body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="6" y2="{B}"/><text x="{X(v):.1f}" y="{B + 16}" text-anchor="middle">{v:,}</text>' for v in (3000, 6000))
body += f'<line class="zr" x1="{L}" x2="{L}" y1="6" y2="{B}"/><text x="{L}" y="{B + 16}" text-anchor="middle">0</text>'
for j, (n, v) in enumerate(rows):
    y = 6 + j * H
    cls = 'class="pt" opacity="0.55"' if j < len(ec) else 'class="pt"'
    body += (f'<text x="4" y="{y + 17}" font-size="12">{n}</text><rect {cls} x="{L}" y="{y + 6}" width="{max(X(v) - L, 1):.1f}" height="{H - 10}"/>'
             f'<text class="em" x="{X(v) + 4:.1f}" y="{y + 17}" font-size="12">{v:,.2f}</text>')
label = "銀行Aの経済資本（1年、99.9%）の内訳。" + "、".join(f"{n} {v:,.2f}" for n, v in rows) + "。"
svg = f'<svg class="chart" viewBox="0 0 360 {B + 24}" role="img" aria-label="{label}">{body}</svg>'
save("ec", svg,
     f"図　銀行Aの経済資本（1年、99.9%。貸出の信用リスクとオペレーショナルリスクは仮の値）。バンキング勘定の金利リスクは、貸出の信用リスクに次いで大きいが、規制の比率の分母には入らない。"
     f"リスクの種類の間の相関を 0.3 とすると、単純な合計より {ex.simple - ex.divers:,.2f} 小さくなる。相関の置き方で、全体は {v0:,.2f} から {ex.simple:,.2f} まで動く。")
