"""④の図。数値は examples.py から取る。実行: python3 figs.py（figs/ に出力）"""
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


# ---- 図1：1期間の2項で、コールを複製する（2.1節）
up, dn, K = ex.UP, ex.DOWN, ex.T5_STRIKE
usd_T, yen_T = ex.usd_at_T, ex.yen_repay
leg = lambda s: (f"<b>満期に{s:.0f}円になったら</b>"
                 f"ドル {usd_T:.6f} を円に替えて {usd_T * s:.4f}円。借りた円 {yen_T:.4f}円を返すと、"
                 f"<strong>{usd_T * s - yen_T:.0f}円</strong>が残る。"
                 f'<span class="pr">買い手の受け取り {max(s - K, 0):.0f}円と同じ</span>')
save("replicate",
     f'<div class="doc"><div class="hd">今（評価日）、銀行が用意する</div>'
     f'<div class="part"><b>ドルを {ex.usd_now:.6f} 預け、円を {ex.yen_borrow:.4f}円 借りる</b>'
     f"ドルを今の為替 {ex.SPOT}円で買う費用 {ex.usd_now * ex.SPOT:.4f}円のうち、借りた円で足りない "
     f"<strong>{ex.cost:.4f}円</strong>を銀行が負担する"
     f'<span class="pr">満期には利息が付いて、ドル {usd_T:.6f}、返す円 {yen_T:.4f}円になる</span></div>'
     f'<div class="two"><div class="part">{leg(up)}</div><div class="part">{leg(dn)}</div></div></div>',
     f"図　満期の為替が {up:.0f}円か {dn:.0f}円のどちらかになると仮定したとき、行使価格 {K:.0f}円のコール（1ドル分）を、"
     f"ドルの預金と円の借り入れで作る。どちらになっても、手元に残る額はコールの受け取りと同じになる。"
     f"費用なしに売買でき、確実に得をする機会がないとすれば、作る費用 {ex.cost:.4f}円がコールの値段になる。満期と受渡日はともに1年後とした。"
     f"2つの行き先と複製の手順は、筆者が説明用に置いた仮定で、資料ではこの形では確かめていない。")

# ---- 図2：ブラック・ショールズの式が組み上がる順（3.2節）
F, sig, tau, df = ex.FWD, ex.SIGMA_T5, ex.TAU, ex.DF_JPY_1Y
s = sig * math.sqrt(tau)
d1, d2 = ex.d1d2(F, K, sig, tau)
recv, pay = F * ex.N(d1), K * ex.N(d2)
price = df * (recv - pay)
assert f"{price:.4f}" == f"{ex.black_call(F, K, sig, tau, df):.4f}"
rows = [("入力", f"フォワード {F:.4f}円、行使価格 {K:.0f}円、満期までの標準偏差 σ√T ＝ {s:.6f}", False),
        ("隔たりを測る", f"d2 ＝（ln（{F:.4f} ÷ {K:.0f}）− σ²T ÷ 2）÷ σ√T ≒ {d2:.4f}<br>d1 ＝ d2 ＋ σ√T ≒ {d1:.4f}", False),
        ("重みにする", f"N(d1) ≒ {ex.N(d1):.4f}<br>N(d2) ≒ {ex.N(d2):.4f}（リスク中立の確率での行使する確率）", False),
        ("受渡日の平均", f"受け取るドル {F:.4f} × {ex.N(d1):.4f} ＝ {recv:.4f}円<br>払う円 {K:.0f} × {ex.N(d2):.4f} ＝ {pay:.4f}円", False),
        ("今の値に直す", f"{df:.6f} ×（{recv:.4f} − {pay:.4f}）＝ {price:.4f}円。2,000万ドル分で {price * ex.T5_NOTIONAL:.2f}", True)]
hitcls = ' class="hit"'
save("bs_tree",
     '<ol class="tl">' + "".join(f'<li{hitcls if h else ""}><span class="d">{a}</span><span class="e">{e}</span></li>' for a, e, h in rows) + "</ol>",
     f"図　T5 の1ドル分の値段を、ブラック・ショールズの式で出す順番（ボラティリティ {sig:.3%}）。"
     f"上から下へ、前の段の数を使って次の段を出す。重みは丸めて示したが、額は丸める前の重みで計算した。"
     f"N(d1) と N(d2) を2つの平均の重みと読むのは筆者の説明で、資料では確かめていない。市場の値は仮想のもの。")

# ---- 図3：150円のボラティリティを、3点のつなぎ方で読む（5.5節）
pa, pb, atm = ex.pts_a, ex.pts_b, ex.atm_t5
x0, x1, y0, y1 = 140.0, 165.0, 0.093, 0.113
L, R, T, B = 50, 350, 14, 196
X = lambda k: L + (k - x0) / (x1 - x0) * (R - L)
Y = lambda v: T + (y1 - v) / (y1 - y0) * (B - T)
ks = [pa[0][0] + i * (pa[2][0] - pa[0][0]) / 120 for i in range(121)]
quad = " ".join(f"{X(k):.1f},{Y(ex.vol_quad_logstrike(pa, k)):.1f}" for k in ks)
lin = " ".join(f"{X(k):.1f},{Y(v):.1f}" for k, v in pa)
grid = "".join(f'<line class="ax" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
               f'<text x="2" y="{Y(v) + 4:.1f}">{v:.1%}</text>' for v in (0.095, 0.100, 0.105, 0.110))
xt = "".join(f'<text x="{X(k):.1f}" y="{B + 18}" text-anchor="middle">{k:.0f}円</text>' for k in (140, 145, 150, 155, 160, 165))
dots = "".join(f'<circle class="pt" cx="{X(k):.1f}" cy="{Y(v):.1f}" r="4"/>' for k, v in pa)
dots_b = "".join(f'<circle class="ln2" cx="{X(k):.1f}" cy="{Y(v):.1f}" r="4.5"/>' for k, v in pb)
vl, vq = ex.vl, ex.vq
label = (f"横軸は行使価格（140〜165円）、縦軸はボラティリティ。代金を含めない換算での3点は "
         + "、".join(f"{k:.2f}円で{v:.3%}" for k, v in pa)
         + f"。150円での値は、直線で{vl:.3%}、放物線で{vq:.3%}。ATM の値{atm:.3%}は横の点線。"
         + "代金を含める換算では、同じボラティリティの点が " + "、".join(f"{k:.2f}円" for k, _ in pb) + " へ左にずれる。")
svg = (f'<svg class="chart" viewBox="0 0 360 236" role="img" aria-label="{label}">{grid}{xt}'
       f'<line class="gd" x1="{L}" x2="{R}" y1="{Y(atm):.1f}" y2="{Y(atm):.1f}"/>'
       f'<text x="{L + 4}" y="{Y(atm) - 6:.1f}">ATM {atm:.3%}</text>'
       f'<line class="gd" x1="{X(150):.1f}" x2="{X(150):.1f}" y1="{T}" y2="{B}"/>'
       f'<polyline class="ln2" points="{quad}"/><polyline class="ln" points="{lin}"/>{dots}{dots_b}'
       f'<circle class="pt" cx="{X(150):.1f}" cy="{Y(vl):.1f}" r="3"/><circle class="pt" cx="{X(150):.1f}" cy="{Y(vq):.1f}" r="3"/>'
       f'<text class="em" x="{X(151):.1f}" y="{Y(0.1100):.1f}">150円では</text>'
       f'<text class="em" x="{X(151):.1f}" y="{Y(0.1100) + 17:.1f}">直線 {vl:.3%}</text>'
       f'<text class="em" x="{X(151):.1f}" y="{Y(0.1100) + 34:.1f}">放物線 {vq:.3%}</text>'
       f'<line class="ln" x1="{X(140.5):.1f}" x2="{X(140.5) + 20:.1f}" y1="{Y(0.0955):.1f}" y2="{Y(0.0955):.1f}"/><text class="lg" x="{X(140.5) + 26:.1f}" y="{Y(0.0955) + 4:.1f}">直線</text>'
       f'<line class="ln2" x1="{X(140.5):.1f}" x2="{X(140.5) + 20:.1f}" y1="{Y(0.0933):.1f}" y2="{Y(0.0933):.1f}"/><text class="lg" x="{X(140.5) + 26:.1f}" y="{Y(0.0933) + 4:.1f}">放物線</text>'
       f'<circle class="ln2" cx="{X(140.5) + 10:.1f}" cy="{Y(0.0977):.1f}" r="4.5"/><text class="lg" x="{X(140.5) + 26:.1f}" y="{Y(0.0977) + 4:.1f}">代金を含める換算</text>'
       f'</svg>')
save("smile_interp", svg,
     f"図　T5 の満期でのスマイルの3点（左から25デルタのプット、ATM、25デルタのコール）と、行使価格150円での読み方。"
     f"塗った点は代金を含めない換算（この章の単純化）、輪だけの点は代金を含め ATM でデルタの絶対値をそろえる換算で、"
     f"同じボラティリティの点が少し左（安い行使価格）にずれる。実線は点を直線で、点線は行使価格の対数を横軸にした放物線でつなぐ。"
     f"150円はフォワード {F:.2f}円より円高の側にあり、ATM の値（横の点線）よりも高い値を読む。"
     f"リスク・リバーサルとバタフライは1年の値をそのまま使った。市場の値は仮想のもの。")

# ---- 図4：後決めの金利が動く期間（7.2節）
cv = ex.cap_vals
L, R = 12, 222
X = lambda t: L + t / 3 * (R - L)
lanes = [("2年後で止まる", [(0, 1), (2, 1), (2, 0)], cv[2.0]),
         ("3年目に直線で0へ減る", [(0, 1), (2, 1), (3, 0)], cv[2 + 1 / 3]),
         ("3年後まで同じ大きさで動く", [(0, 1), (3, 1), (3, 0)], cv[3.0])]
H, top = 30, 34
body = (f'<rect x="{X(2):.1f}" y="14" width="{X(3) - X(2):.1f}" height="{top + 3 * (H + 26) - 10}" fill="var(--zone)"/>'
        f'<text x="{X(2.5):.1f}" y="28" text-anchor="middle">利息の期間</text>')
for i, (lab, shape, v) in enumerate(lanes):
    y0 = top + 16 + i * (H + 26)
    yb = y0 + H
    pts = " ".join(f"{X(t):.1f},{yb - h * H:.1f}" for t, h in [(0, 0)] + shape)
    body += (f'<text class="lg" x="{L}" y="{y0 - 4}">{lab}</text>'
             f'<polygon class="pt" style="opacity:.55" points="{pts}"/>'
             f'<line class="zr" x1="{L}" x2="{R}" y1="{yb}" y2="{yb}"/>'
             f'<text class="em" x="{R + 10}" y="{yb - 8}">{v:.2f}</text>')
yb = top + 16 + 2 * (H + 26) + H
body += "".join(f'<text x="{X(t):.1f}" y="{yb + 18}" text-anchor="middle">{t}年後</text>'.replace(">0年後<", ">今<") for t in (0, 1, 2, 3))
body += f'<text x="{R + 10}" y="{top + 2}">値段</text>'
sv = (f'<svg class="chart" viewBox="0 0 300 {yb + 26}" role="img" aria-label="後決めの金利が動く大きさの置き方3通りと値段。'
      f'2年後で止まると置くと{cv[2.0]:.2f}。3年目に直線で0まで減ると置くと{cv[2 + 1 / 3]:.2f}。3年後まで同じ大きさで動くと置くと{cv[3.0]:.2f}。支払いはどれも3年後。">'
      f'{body}</svg>')
save("accrual_time", sv,
     f"図　3年目の TONA の後決め複利のキャップレット（想定元本10,000、行使の水準1.50%）で、金利が動く大きさを、時間に沿って3通りに置いた場合の値段。"
     f"塗った高さは、その時点で金利が動く大きさ。支払いはどれも3年後。2年後で止まると置くと、期間の初めに決まる金利と同じ扱いになる。"
     f"後決めの金利は、毎日の金利が決まるにつれて動きうる部分が減る。減り方を直線とすると、積み上がる分散は1年分の3分の1になり、"
     f"実質の期間は 2 ＋ 1/3 年になる。この当てはめは筆者によるもの。")
print("ok")
