"""②の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
import contextlib
import io
import pathlib

with contextlib.redirect_stdout(io.StringIO()):   # examples.py は読み込むと出力を印字するので、ここでは捨てる
    import examples as ex

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


# ---- 図1：T5 の満期の為替と、代金を含めた銀行の損益（4.2節。examples.py の計算5と同じ式）
usd, strike, prem = ex.usd_opt, ex.strike, ex.prem
pnl = lambda s: prem - usd * max(s - strike, 0.0)
be = strike + prem / usd
x0, x1, y0, y1 = 140.0, 166.0, -240.0, 120.0          # 描く範囲（為替、損益）
L, R, T, B = 50, 344, 16, 196                          # 図の中の余白（viewBox 360 x 226）
X = lambda s: L + (s - x0) / (x1 - x0) * (R - L)
Y = lambda v: T + (y1 - v) / (y1 - y0) * (B - T)
grid = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="2" y="{Y(v) + 4:.1f}">{v:+.0f}</text>'.replace("-", "−") for v in (90, -100, -200))
xt = "".join(f'<text x="{X(s):.1f}" y="{B + 18}" text-anchor="middle">{s:.0f}</text>' for s in (140, 145, 150, 155, 160, 165))
line = f'<polyline class="ln" points="{X(x0):.1f},{Y(pnl(x0)):.1f} {X(strike):.1f},{Y(pnl(strike)):.1f} {X(x1):.1f},{Y(pnl(x1)):.1f}"/>'
label = (f"横軸は満期の為替（1ドルあたりの円）、縦軸は代金を含めた銀行の損益（百万円）。"
         f"為替が行使価格{strike:.0f}円以下なら、損益は代金の+{prem:.0f}で一定。{strike:.0f}円を超えると、1円ごとに{usd:.0f}ずつ下がり、"
         f"{be:.1f}円で0、165円で{pnl(165):+.0f}になる。".replace("-", "−") + f"下に限りはない。")
svg = (f'<svg class="chart" viewBox="0 0 360 226" role="img" aria-label="{label}">'
       f'{grid}<line class="zr" x1="{L}" x2="{R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/><text x="2" y="{Y(0) + 4:.1f}">0</text>'
       f'<line class="gd" x1="{X(strike):.1f}" x2="{X(strike):.1f}" y1="{T}" y2="{B}"/>{xt}{line}'
       f'<circle class="pt" cx="{X(be):.1f}" cy="{Y(0):.1f}" r="4"/>'
       f'<text class="em" x="{X(x0) + 6:.1f}" y="{Y(prem) + 19:.1f}">得は +{prem:.0f} まで</text>'
       f'<text class="em" x="{X(be) + 8:.1f}" y="{Y(0) - 8:.1f}">{be:.1f}円で 0</text>'
       f'<text class="em" x="{X(151.5):.1f}" y="{Y(-150):.1f}">1円ごとに −{usd:.0f}</text>'
       f'<text x="{X(strike) + 4:.1f}" y="{B - 6}">行使価格</text>'
       f'</svg>')
save("option_payoff", svg,
     f"図　T5 の満期の為替（横軸、円）と、代金を含めた銀行の損益（縦軸、百万円）。満期の為替は、満期の日に受渡日のドルを買える値段とし、"
     f"代金も損益も割り引いていない。破線は行使価格の {strike:.0f}円。右に行くほど損が増え、下に限りはない。")

# ---- 図2：基本契約、付属書、確認書、CSA が1つの契約になる（6.1節、6.4節。資料 C1、C2、C5）
label = ("外の枠が1つの契約。中に、印刷された基本契約の本文と、当事者ごとの選択を書いた付属書がある。"
         "付属書は本文に優先する。担保の取り決め CSA は、例の1件では付属書の一部とされている。"
         "取引ごとの確認書 T1 から T5 も同じ契約の一部で、その取引については基本契約に優先する。")
save("contract_structure",
     f'<div class="doc" role="img" aria-label="{label}">'
     '<div class="hd">1つの契約（銀行A と B社。T1〜T5 がこの形の下にあると仮定）</div>'
     '<div class="two">'
     '<div class="part"><b>基本契約の本文</b>印刷された書式。支払いと差し引き、不履行と終了の事由、期限前の終了など</div>'
     '<div class="part"><b>付属書（Schedule）</b>当事者ごとの選択。取引をまたぐ差し引きの範囲、不履行とする額、準拠法など'
     '<span class="pr">食い違えば、本文より付属書が優先</span></div>'
     '</div>'
     '<div class="part"><b>CSA（担保の取り決め）</b>時価の分の担保の受け渡し。閾値、最低の受け渡し額、評価の頻度、渡せる担保'
     '<span class="pr">例の1件（2007年）では、付属書の一部とされている</span></div>'
     '<div class="part"><b>確認書</b>取引ごとの条件。約定のたびに足していく'
     '<div class="confs"><span>T1</span><span>T2</span><span>T3</span><span>T4</span><span>T5</span></div>'
     '<span class="pr">食い違えば、その取引については確認書が優先</span></div>'
     '</div>',
     "図　店頭の取引を、1つの基本契約の下にまとめる形（6.1節）。ISDA の2002年版の書式と、SEC に提出された個別の契約から組み立てた。"
     "日本の銀行が国内の企業と結ぶ契約がこの形かは、この章の資料では分からない。")
