"""③の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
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


# ---- 図1：変動の側を、預け直しと見る（2.2節）
n, d7 = 10_000, ex.DF[6]
pv_back, pv_float = n * d7, n * (1 - d7)
rows = [("今日", "2026-12-14", f"{n:,} を翌日物の金利で預ける。毎日、元本と利息をまとめて預け直す", False),
        ("1年後", "2027-12-14", f"利息だけを引き出す。額は、T1 の1回目の変動の利息と同じ。{n:,} をまた預ける", False),
        ("2〜6年後", "2028〜2032年", "毎年、同じことを繰り返す（2〜6回目の変動の利息と同じ額）", False),
        ("7年後", "2033-12-14", f"7回目の利息を引き出し、{n:,} が戻る", True)]
hitcls = ' class="hit"'
li = "".join(f'<li{hitcls if hit else ""}><span class="d">{a}<br>{b}</span><span class="e">{e}</span></li>'
             for a, b, e, hit in rows)
save("roll_deposit",
     f'<ol class="tl">{li}</ol>'
     f'<p class="figsum">今の {n:,} ＝ 7回の利息の今の値 {pv_float:,.2f} ＋ 7年後の {n:,} の今の値 {pv_back:,.2f}</p>',
     f"図　T1 の変動の側と同じ受け取りを、預け直しで作る。毎年引き出す利息は、その年の毎日の金利を複利でつないだ額で、"
     f"後決め複利の変動の利息と同じになる。7年後の {n:,} の今の値は、7年の割引の係数 {d7:.6f} を掛けて出す。"
     f"翌日物の金利で預けたり借りたりでき、同じ金利から作った係数で割り引くという前提に立つ（資料では確認していない一般的な説明）。")

# ---- 図2：1日ごとのフォワードレート（4.3節。examples.py の計算5(c)と同じ式）
h = 1 / 365
fwd = lambda t, m: math.log(ex.df_interp(t, m) / ex.df_interp(t + h, m)) / h
x0, x1, y0, y1 = 0.0, 7.0, 0.008, 0.020
L, R, T, B = 46, 350, 14, 196
X = lambda t: L + (t - x0) / (x1 - x0) * (R - L)
Y = lambda v: T + (y1 - v) / (y1 - y0) * (B - T)
ts = [k / 73 for k in range(0, 7 * 73)]           # 5日ごと
pts = lambda m: " ".join(f"{X(t):.1f},{Y(fwd(t, m)):.1f}" for t in ts)
grid = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="2" y="{Y(v) + 4:.1f}">{v:.1%}</text>' for v in (0.010, 0.014, 0.018))
xt = "".join(f'<text x="{X(t):.1f}" y="{B + 18}" text-anchor="middle">{t}年</text>' for t in range(0, 8))
a5, b5 = fwd(5 - h, "zero"), fwd(5.0, "zero")
label = (f"横軸は今からの年数（0〜7年）、縦軸は1日ごとのフォワードレート（連続複利の年率）。"
         f"方法B（点線）は1年の間は一定で、年の境目で階段のように上がる。方法A（実線）は1年の間に斜めに上がり、"
         f"5年の境目で{a5:.4%}から{b5:.4%}へ下がる。0年から1年の間は、2つの線が重なる。")
svg = (f'<svg class="chart" viewBox="0 0 360 236" role="img" aria-label="{label}">{grid}{xt}'
       f'<polyline class="ln2" points="{pts("logdf")}"/><polyline class="ln" points="{pts("zero")}"/>'
       f'<line class="gd" x1="{X(5):.1f}" x2="{X(5):.1f}" y1="{T}" y2="{B}"/>'
       f'<text class="em" x="{X(5) + 4:.1f}" y="{Y(b5) + 22:.1f}">5年で下がる</text>'
       f'<line class="ln" x1="{X(2.9):.1f}" x2="{X(2.9) + 24:.1f}" y1="{Y(0.0112):.1f}" y2="{Y(0.0112):.1f}"/><text class="lg" x="{X(2.9) + 30:.1f}" y="{Y(0.0112) + 4:.1f}">方法A</text>'
       f'<line class="ln2" x1="{X(2.9):.1f}" x2="{X(2.9) + 24:.1f}" y1="{Y(0.0100):.1f}" y2="{Y(0.0100):.1f}"/><text class="lg" x="{X(2.9) + 30:.1f}" y="{Y(0.0100) + 4:.1f}">方法B</text>'
       f'</svg>')
save("fwd_interp", svg,
     "図　2つの補間の方法で出した、1日ごとのフォワードレート（その日から翌日までの金利を、連続複利の年率にしたもの）。実線は方法A（ゼロレートを直線でつなぐ）、点線は方法B（係数の対数を直線でつなぐ）。"
     "5日ごとの値を線でつないだ。0年から1年の間は、どちらの方法も係数の対数を直線でつなぐので、2つの線は重なる（4.4節）。"
     "市場の値は仮想のもの。")

# ---- 図3：為替スワップでドルを借りる（7.3節。examples.py の計算10と同じ式）
basis = -0.003
basis_txt = f"{basis:.2%}".replace("-", "−")
f_b = ex.SPOT * (1 + ex.PAR[0] + basis) / (1 + ex.USD_RATE)
repay_yen = ex.SPOT * (1 + ex.PAR[0])
usd_need = repay_yen / f_b
steps = [f"円を {ex.SPOT} 借りる（円の金利 {ex.PAR[0]:.2%}）。1年後に {repay_yen:.2f} を返す",
         f"今の為替 {ex.SPOT}円で、1ドルに替える",
         f"1年後、返す円 {repay_yen:.2f} を、予約の値段 {f_b:.2f}円でドルから替える。要るドルは {usd_need:.4f}",
         f"だから、ドルを1年借りた金利は {usd_need - 1:.4%}。直接借りる {ex.USD_RATE:.1%} より高い"]
label = "為替スワップでドルを借りる手順。" + "。".join(steps) + "。"
save("fx_swap_borrow",
     f'<ol class="steps" aria-label="{label}">' + "".join(f"<li>{s}</li>" for s in steps) + "</ol>",
     f"図　ベーシス {basis_txt}（仮定）を円の側に足した予約の値段 {f_b:.4f}円で、為替スワップでドルを1年借りる場合。"
     f"予約の値段が低いほど、返す円を買うのに要るドルが増え、ドルを借りる金利が上がる。単利で、手数料はないとする。")
print("ok")
