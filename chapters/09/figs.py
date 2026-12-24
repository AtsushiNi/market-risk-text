"""⑨の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import importlib.util
import io
import pathlib

# examples.py は⑥の examples.py を同じ名前で読み込むので、⑨の方は別の名前で読み込む。印字は捨てる
_spec = importlib.util.spec_from_file_location("ch09_examples", pathlib.Path(__file__).with_name("examples.py"))
ex = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex)

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def sg(v, nd=2):
    return f"{v:+,.{nd}f}".replace("-", "−")


# ---- 図1：6つのショックの形（2節）
L, R, T, B = 40, 270, 14, 220
X = lambda t: L + t / 10 * (R - L)
Y = lambda v: T + (110 - v) / 220 * (B - T)
body = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="4" y="{Y(v) + 4:.1f}">{v:+d}</text>'.replace("-", "−")
               for v in (-100, -50, 50, 100))
body += f'<line class="zr" x1="{L}" x2="{R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/><text x="4" y="{Y(0) + 4:.1f}">0</text>'
body += "".join(f'<text x="{X(t):.1f}" y="{B + 18}" text-anchor="middle">{t}年</text>' for t in (0, 2, 4, 6, 8, 10))
ts = [i / 10 for i in range(0, 101)]
styles = {"平行に上げ": ('class="ln"', ""), "平行に下げ": ('class="ln"', ""),
          "スティープ化": ('class="ln2"', ""), "フラット化": ('class="ln2"', ""),
          "短期を上げ": ('class="ln" opacity="0.45"', ""), "短期を下げ": ('class="ln" opacity="0.45"', "")}
for name, f in ex.SHOCKS.items():
    cls, _ = styles[name]
    body += f'<polyline {cls} points="{" ".join(f"{X(t):.1f},{Y(f(t)):.1f}" for t in ts)}"/>'
    v = f(10)
    dy = {"平行に上げ": -4, "平行に下げ": 12, "スティープ化": 4, "フラット化": 4, "短期を上げ": 4, "短期を下げ": 4}[name]
    body += f'<text class="lg" x="{R + 6}" y="{Y(v) + dy:.1f}">{name}</text>'
label = ("横軸は期間（0〜10年）、縦軸は金利のショック（bp）。平行に上げ・下げは全期間で ±100bp。"
         f"スティープ化は短期で下げ（半年 {ex.SHOCKS['スティープ化'](0.5):+.0f}bp）、長期で上げ（10年 {ex.SHOCKS['スティープ化'](10):+.0f}bp）。"
         f"フラット化はその逆向き。短期を上げ・下げは、期間が長いほど小さくなる（10年 {ex.SHOCKS['短期を上げ'](10):+.0f}bp）。")
svg = f'<svg class="chart" viewBox="0 0 360 246" role="img" aria-label="{label}">{body}</svg>'
save("shocks", svg,
     "図　ΔEVE を測る6つのショック（円、2016年の基準の大きさ：平行、短期、長期とも100bp）。"
     "短期の動きは期間とともに小さくなり、長期の動きは期間とともに大きくなる形で、スティープ化とフラット化はその2つを組み合わせる。")

# ---- 図2：平行に上げたときの項目ごとの ΔEVE（2節）
f = ex.SHOCKS["平行に上げ"]
rows = [(n, sum(a * (ex.df_shift(t, f) - ex.C0.df(t)) for t, a in cf)) for n, cf in ex.parts.items()]
tot = sum(v for _, v in rows)
rows.append(("合計（ΔEVE）", tot))
L, R = 168, 350
z = L + (R - L) * 2000 / 3000          # −2,000〜+1,000 を描く
X = lambda v: z + v / 3000 * (R - L)
H = 26
B = 8 + H * len(rows)
body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="8" y2="{B}"/><text x="{X(v):.1f}" y="{B + 16}" text-anchor="middle">{v:+,d}</text>'.replace("-", "−")
               for v in (-2000, -1000, 1000))
body += f'<line class="zr" x1="{z:.1f}" x2="{z:.1f}" y1="8" y2="{B}"/><text x="{z:.1f}" y="{B + 16}" text-anchor="middle">0</text>'
for j, (n, v) in enumerate(rows):
    y = 8 + j * H
    cls = 'class="lg" opacity="0.4"' if j == len(rows) - 1 else 'class="pt"'
    x0, x1 = sorted((z, X(v)))
    body += (f'<text x="4" y="{y + 17}">{n}</text><rect {cls} x="{x0:.1f}" y="{y + 5}" width="{x1 - x0:.1f}" height="{H - 10}"/>'
             f'<text class="em" x="{(z + 4) if v < 0 else (x1 + 4):.1f}" y="{y + 17}">{sg(v)}</text>')
label = "金利が平行に100bp上がったときの、項目ごとの価値の変化。" + "、".join(f"{n} {sg(v)}" for n, v in rows) + "。"
svg = f'<svg class="chart" viewBox="0 0 360 {B + 24}" role="img" aria-label="{label}">{body}</svg>'
save("contrib", svg,
     "図　金利が平行に100bp上がったときの、項目ごとの価値の変化（ヘッジあり、コア預金50%）。"
     "資産（貸出と国債）は価値が下がり、負債（預金）とスワップ（固定を払う）は、銀行から見て価値が上がる。期間の長い国債と固定金利の貸出が大きい。")

# ---- 図3：+50bp のときに、損益と純資産に何が出るか（5節）
sh = lambda t: 50.0
dswap = ex.val(ex.swap_cf, sh) - ex.val(ex.swap_cf, ex.BASE)
dbench = ex.val(ex.bench_cf, sh) - ex.val(ex.bench_cf, ex.BASE)
cases = [("ヘッジ会計なし", [("スワップ", dswap, "損益")], []),
         ("公正価値ヘッジ（IFRS）", [("スワップ", dswap, "損益"), ("貸出", dbench, "損益")], []),
         ("繰延ヘッジ（日本基準）", [], [("スワップ", dswap, "純資産")])]
L, R = 70, 330
z = 110
X = lambda v: z + v / 400 * (R - z)
body = ""
y = 6
for name, pl, eq in cases:
    body += f'<text class="lg" x="4" y="{y + 14}">{name}</text>'
    for k, (lab, items) in enumerate((("損益", pl), ("純資産", eq))):
        yy = y + 22 + k * 22
        v = sum(v for _, v, _ in items)
        x0, x1 = sorted((z, X(v)))
        cls = 'class="pt"' if lab == "損益" else 'class="pt" opacity="0.45"'
        body += f'<text x="{z - 8}" y="{yy + 13}" text-anchor="end">{lab}</text>'
        if abs(v) > 0.005:
            body += f'<rect {cls} x="{x0:.1f}" y="{yy + 2}" width="{x1 - x0:.1f}" height="14"/>'
        txt = sg(v) if abs(v) > 0.005 else "0"
        if len(items) > 1:
            txt += "（" + " と ".join(sg(a) for _, a, _ in items) + "）"
        body += f'<text class="em" x="{x1 + 4:.1f}" y="{yy + 13}">{txt}</text>'
    body += f'<line class="zr" x1="{z}" x2="{z}" y1="{y + 22}" y2="{y + 66}"/>'
    y += 76
B = y - 6
label = (f"金利が平行に50bp上がったとき。ヘッジ会計なしでは、スワップの時価の変化 {sg(dswap)} がそのまま損益に出る。"
         f"公正価値ヘッジでは、貸出の帳簿の額を {sg(dbench)} 直すので、損益は {sg(dswap + dbench)}。"
         f"繰延ヘッジでは、損益は0で、純資産に {sg(dswap)} が出る。")
svg = f'<svg class="chart" viewBox="0 0 360 {B + 10}" role="img" aria-label="{label}">{body}</svg>'
save("hedge_acct", svg,
     f"図　固定金利の貸出 15,000 を、5年で固定を払うスワップでヘッジし、金利が平行に50bp上がったとき。"
     f"どの方式でもスワップの時価は {sg(dswap)} 動く。違うのは、それをどこに出すか。IFRS のキャッシュ・フロー・ヘッジと、日本基準の特例処理は図に入れていない。")
