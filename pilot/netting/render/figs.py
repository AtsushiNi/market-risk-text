"""Generate inline-SVG figures for the netting chapter.

All numbers come from variants/c/examples_output.txt (sections 0, 2, 3, 4):
  - trades: T1 +250, T2 -180, T3 +90, T4 -40 (million yen, MTM from the bank's side)
  - unmargined netted EAD 653.2 = 1.4*(RC 120 + PFE 346.6); add-ons IR 231.4, FX 115.1
  - margined add-on 93.4; TH=500 -> RC 510
  - margined EAD before cap = 144.8 + 1.4*TH  (VM = max(V-TH,0), MTA=10, NICA=0)
  - unmargined EAD cap      = min(485.2 + 1.4*TH, 653.2)
Run: python figs.py OUTDIR
"""
import sys, pathlib

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
BLUE = "var(--blue, #1240e0)"  # follows the page theme, so it stays readable in dark mode

def fig(svg, caption, label):
    return (f'<figure><svg viewBox="{svg[0]}" role="img" aria-label="{label}" '
            f'style="max-width:100%;height:auto;color:var(--ink)">{svg[1]}</svg>'
            f'<figcaption>{caption}</figcaption></figure>')

# ---------- Figure 1: SA-CCR calculation tree for the 4 trades (unmargined) ----------
def box(cx, y, w, title, sub, h=54):
    x = cx - w / 2
    return (f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            f'<text x="{cx}" y="{y+22}" font-size="15" font-weight="700" text-anchor="middle" fill="currentColor">{title}</text>'
            f'<text x="{cx}" y="{y+42}" font-size="12.5" text-anchor="middle" fill="currentColor" opacity="0.8">{sub}</text>')
def edge(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="currentColor" stroke-width="1.2" opacity="0.5"/>'
def op(x, y, t):
    return f'<text x="{x}" y="{y}" font-size="18" font-weight="700" text-anchor="middle" fill="currentColor">{t}</text>'
def note(x, y, lines, anchor="start"):
    return "".join(f'<text x="{x}" y="{y+i*17}" font-size="12.5" text-anchor="{anchor}" fill="{BLUE}">{t}</text>' for i, t in enumerate(lines))
t = []
t.append(box(420, 8, 250, "EAD　653.2", "＝ 1.4 ×（RC ＋ PFE）"))
t.append(edge(420, 62, 200, 108)); t.append(edge(420, 62, 560, 108))
t.append(box(200, 108, 230, "RC　120", "今の損失（差し引き後の時価）"))
t.append(box(560, 108, 230, "PFE　346.6", "これから増えうる分の見積り"))
t.append(edge(200, 162, 200, 208))
t.append(box(200, 208, 270, "時価の合計 V　120", "250 − 180 ＋ 90 − 40"))
t.append(edge(560, 162, 470, 208)); t.append(edge(560, 162, 660, 208))
t.append(box(470, 208, 140, "乗数　1.0", "V − C が負なら1未満"))
t.append(op(552, 242, "×"))
t.append(box(670, 208, 200, "アドオン　346.6", "取引の種類ごとに合計"))
t.append(edge(670, 262, 578, 314)); t.append(edge(670, 262, 777, 314))
t.append(box(578, 314, 176, "金利（円）231.4", "T1・T2 は一部相殺"))
t.append(op(677, 348, "＋"))
t.append(box(777, 314, 186, "為替（ドル円）115.1", "T3・T4 は差し引き"))
f1 = fig(("0 0 890 380", "".join(t)),
         "図　第1節の4取引を1つのネッティングセットにまとめ、担保なしで計算した EAD の内訳（単位：百万円）。RC は時価の合計 V ＝ 250 − 180 ＋ 90 − 40 ＝ 120。PFE は乗数 1.0 × アドオン 346.6 で、アドオンは円金利 231.4 と為替（ドル円）115.1 の合計（四捨五入のため、内訳の和は 346.6 と一致しない）。数値は付属の計算スクリプトの出力による。",
         "EAD 653.2 は 1.4 × (RC 120 + PFE 346.6)。RC は時価の合計120。PFE は乗数1.0 × アドオン346.6、アドオンは金利231.4と為替115.1の合計。")

# ---------- Figure 2: EAD vs threshold, cap ----------
W, H, L, R, T, B = 760, 344, 64, 20, 34, 50
xmax, ymax = 600, 1000
X = lambda v: L + (W - L - R) * v / xmax
Y = lambda v: T + (H - T - B) * (1 - v / ymax)
pre = lambda th: 144.8 + 1.4 * th
cap = lambda th: min(485.2 + 1.4 * th, 653.2)
ths = list(range(0, 601, 10))
def line(f, **kw):
    pts = " ".join(f"{X(t):.1f},{Y(f(t)):.1f}" for t in ths)
    attrs = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
    return f'<polyline points="{pts}" fill="none" {attrs}/>'
cross = (653.2 - 144.8) / 1.4
g = []
for v in range(0, ymax + 1, 200):
    g.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="currentColor" opacity="0.12"/>')
    g.append(f'<text x="{L-8}" y="{Y(v)+4:.1f}" font-size="12" text-anchor="end" fill="currentColor">{v}</text>')
for v in range(0, xmax + 1, 100):
    g.append(f'<text x="{X(v):.1f}" y="{H-B+18}" font-size="12" text-anchor="middle" fill="currentColor">{v}</text>')
g.append(f'<text x="{(L+W-R)/2}" y="{H-8}" font-size="13" text-anchor="middle" fill="currentColor">閾値 TH（相手方が担保を出さなくてよい額）</text>')
g.append(f'<text x="14" y="{T-18}" font-size="13" fill="currentColor">EAD</text>')
g.append(line(pre, stroke="currentColor", stroke_width="2", stroke_dasharray="6 5", opacity="0.6"))
g.append(line(cap, stroke="currentColor", stroke_width="2", opacity="0.45"))
g.append(line(lambda t: min(pre(t), cap(t)), stroke=BLUE, stroke_width="4"))
g.append(f'<line x1="{X(cross):.1f}" x2="{X(cross):.1f}" y1="{Y(653.2):.1f}" y2="{Y(0):.1f}" stroke="{BLUE}" stroke-dasharray="3 4"/>')
g.append(f'<text x="{X(cross)+6:.1f}" y="{Y(80):.1f}" font-size="12.5" fill="{BLUE}">約363から上限が効く</text>')
g.append(f'<text x="{X(310):.1f}" y="{Y(860):.1f}" font-size="12.5" fill="currentColor">担保ありの式（上限前）</text>')
g.append(f'<text x="{X(440):.1f}" y="{Y(690):.1f}" font-size="12.5" fill="currentColor">担保なしで計算した値（上限）</text>')
g.append(f'<text x="{X(150):.1f}" y="{Y(270):.1f}" font-size="13" font-weight="700" fill="{BLUE}">実際のEAD＝小さい方</text>')
f2 = fig((f"0 0 {W} {H}", "".join(g)),
         "図　閾値を大きくしたときのEAD（第1節の4取引、毎日の担保授受あり、単位：百万円）。担保ありの式は、破綻のとき時価がちょうど閾値＋MTA の水準にあると仮定するので、閾値とともに直線的に増え続ける。担保なしで計算した値が上限になり、閾値が約363を超えると上限が効く。閾値が小さい領域の上限の線は、受け取った担保を含めて計算する読み方によるが、上限が効き始める点はこの読み方に左右されない。",
         "閾値が大きくなると担保ありの式のEADは増え続けるが、担保なしで計算した653.2が上限になり、閾値約363を超えると上限が効く。")

(out / "saccr_tree.html").write_text(f1)
# ---------- Figure 3: how collateral enters C and NICA (bank A's view) ----------
GRAY = "currentColor"
def arrow(x1, x2, y, col, mid, dashed=False):
    da = ' stroke-dasharray="7 5"' if dashed else ""
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{col}" stroke-width="2.2"{da} marker-end="url(#{mid})"/>')
c = ['<defs>'
     f'<marker id="ah-b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>'
     '<marker id="ah-k" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker>'
     '</defs>']
c.append('<rect x="20" y="30" width="140" height="250" rx="8" fill="none" stroke="currentColor" stroke-width="1.8"/>')
c.append('<text x="90" y="160" font-size="17" font-weight="700" text-anchor="middle" fill="currentColor">銀行A</text>')
c.append('<rect x="700" y="30" width="140" height="250" rx="8" fill="none" stroke="currentColor" stroke-width="1.8"/>')
c.append('<text x="770" y="160" font-size="17" font-weight="700" text-anchor="middle" fill="currentColor">相手方B</text>')
rows = [  # y, from_left?, color, label, effect
    (75,  False, BLUE, "VM を受け取る（下の表のケース3a では 120）", "C に足す（＋）"),
    (135, True,  BLUE, "VM を差し入れる", "C から引く（−）"),
    (195, False, GRAY, "IM などを受け取る（分別管理の有無を問わない）", "NICA に足す（＋）"),
    (255, True,  GRAY, "IM などを差し入れる（分別管理なし）", "NICA から引く（−）"),
]
for y, l2r, col, lab, eff in rows:
    mid = "ah-b" if col == BLUE else "ah-k"
    c.append(arrow(162, 698, y, col, mid) if l2r else arrow(698, 162, y, col, mid))
    c.append(f'<text x="430" y="{y-9}" font-size="13" text-anchor="middle" fill="currentColor">{lab}</text>')
    c.append(f'<text x="430" y="{y+19}" font-size="13" font-weight="700" text-anchor="middle" fill="{col}">{eff}</text>')
# segregated account
c.append('<rect x="330" y="305" width="200" height="50" rx="8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="7 5"/>')
c.append('<text x="430" y="326" font-size="13" text-anchor="middle" fill="currentColor">倒産から切り離された口座</text>')
c.append('<text x="430" y="344" font-size="12" text-anchor="middle" fill="currentColor" opacity="0.75">（Bが倒産しても戻ってくるはず）</text>')
c.append('<polyline points="90,282 90,330 326,330" fill="none" stroke="currentColor" stroke-width="2.2" stroke-dasharray="7 5" marker-end="url(#ah-k)"/>')
c.append('<text x="100" y="320" font-size="13" fill="currentColor">IM など（分別管理あり）</text>')
c.append('<text x="100" y="352" font-size="13" font-weight="700" fill="currentColor">NICA から引かない</text>')
c.append('<text x="20" y="390" font-size="12.5" fill="currentColor" opacity="0.8">C は VM に限らない。IM なども NICA と同じ数え方で入る（現金以外はヘアカットで調整して数える）。</text>')
c.append('<text x="20" y="410" font-size="12.5" fill="currentColor" opacity="0.8">下の表では MTA ＝ 10。ケース3a と 3c は IM がなく NICA ＝ 0、ケース3b は IM 200 を受け取り NICA ＝ 200。</text>')
f3 = fig(("0 0 860 420", "".join(c)),
         "図　担保ありの RC に出てくる C と NICA の数え方（銀行Aから見た場合）。VM は C で数え、受け取った分は足し、差し入れた分は引く。IM のように時価と関係なく差し入れる担保は NICA で数え、C にも同じ数え方で入る。NICA では、相手方から受け取った分は分別管理の有無を問わず足す。銀行が差し入れた分は、分別管理されていなければ引き、倒産から切り離された口座にあれば引かない。下の表のケース3a では VM 120 を受け取り、IM はない（NICA ＝ 0）。ケース3b では、さらに IM 200 を受け取る（NICA ＝ 200）。",
         "VMの受け取りはCに足し、差し入れはCから引く。IMなどの受け取りはNICAに足し、分別管理されていない差し入れはNICAから引き、倒産から切り離された口座への差し入れは引かない。IMなどは、NICAと同じ数え方でCにも入る。")
(out / "collateral_flows.html").write_text(f3)

(out / "threshold_cap.html").write_text(f2)

# ---------- Figure 4: PFE multiplier curve ----------
import math
W4, H4, L4, R4, T4, B4 = 760, 350, 64, 24, 24, 68
X4 = lambda v: L4 + (W4 - L4 - R4) * (v + 6) / 7
Y4 = lambda v: T4 + (H4 - T4 - B4) * (1 - v / 1.1)
mult = lambda x: min(1.0, 0.05 + 0.95 * math.exp(x / 1.9))
m = []
for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
    m.append(f'<line x1="{L4}" x2="{W4-R4}" y1="{Y4(v):.1f}" y2="{Y4(v):.1f}" stroke="currentColor" opacity="0.12"/>')
    m.append(f'<text x="{L4-8}" y="{Y4(v)+4:.1f}" font-size="12" text-anchor="end" fill="currentColor">{v:g}</text>')
for v in range(-6, 2):
    m.append(f'<text x="{X4(v):.1f}" y="{H4-B4+18}" font-size="12" text-anchor="middle" fill="currentColor">{str(v).replace("-", "−")}</text>')
m.append(f'<text x="14" y="{T4-8}" font-size="13" fill="currentColor">乗数</text>')
m.append(f'<text x="{(L4+W4-R4)/2}" y="{H4-30}" font-size="13" text-anchor="middle" fill="currentColor">(V − C) ／ 合計アドオン</text>')
m.append(f'<text x="{L4}" y="{H4-8}" font-size="12.5" fill="currentColor">← 担保が余っている、または担保なしで時価がマイナス</text>')
m.append(f'<text x="{W4-R4}" y="{H4-8}" font-size="12.5" text-anchor="end" fill="currentColor">担保が足りない →</text>')
m.append(f'<line x1="{L4}" x2="{W4-R4}" y1="{Y4(0.05):.1f}" y2="{Y4(0.05):.1f}" stroke="currentColor" stroke-dasharray="6 5" opacity="0.6"/>')
m.append(f'<text x="{W4-R4-4}" y="{Y4(0.05)-7:.1f}" font-size="12.5" text-anchor="end" fill="currentColor">下限 5%</text>')
m.append(f'<line x1="{X4(0):.1f}" x2="{X4(0):.1f}" y1="{T4-6}" y2="{Y4(0):.1f}" stroke="currentColor" stroke-dasharray="6 5" opacity="0.6"/>')
m.append(f'<text x="{X4(0)-7:.1f}" y="{T4+4}" font-size="12.5" text-anchor="end" fill="currentColor">V ＝ C</text>')
m.append(f'<text x="{X4(0.5):.1f}" y="{Y4(1)-9:.1f}" font-size="12.5" text-anchor="middle" fill="{BLUE}">乗数は1</text>')
pts = " ".join(f"{X4(-6 + i*0.05):.1f},{Y4(mult(-6 + i*0.05)):.1f}" for i in range(141))
m.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
# (name, V-C, aggregate add-on, multiplier in examples_output.txt, label dx, dy, anchor)
for name, vc, ao, want, dx, dy, anc in (("T4 単独", -40.0, 84.9, 0.791, -11, -9, "end"), ("T2 単独", -180.0, 111.4, 0.456, 11, 16, "start"), ("ケース3b", -200.0, 93.4, 0.358, -11, -9, "end")):
    x = vc / ao
    assert abs(mult(x) - want) < 0.001, name
    m.append(f'<circle cx="{X4(x):.1f}" cy="{Y4(want):.1f}" r="5.5" fill="{BLUE}"/>')
    m.append(f'<text x="{X4(x)+dx:.1f}" y="{Y4(want)+dy:.1f}" font-size="13" font-weight="700" text-anchor="{anc}" fill="currentColor">{name}　{want}</text>')
f4 = fig((f"0 0 {W4} {H4}", "".join(m)),
         "図　乗数の形。横軸は V − C を合計アドオンで割った値。担保が時価に足りない側（右）では、乗数は1で、PFE は減らない。担保が余るか、担保なしで時価がマイナスの側（左）では1より小さくなり、離れるほど下限の 5% に近づく。3つの点は、3.2節の T2 単独と T4 単独（担保なしで、時価がマイナス）、3.3節のケース3b（IM 200 で担保が余る）。点の値は付属の計算スクリプトの出力による。",
         "横軸は V − C を合計アドオンで割った値、縦軸は乗数。0以上では乗数は1。マイナスになると下がり、下限の5%に近づく。T4単独は0.791、T2単独は0.456、ケース3bは0.358。")
(out / "multiplier_curve.html").write_text(f4)

# ---------- Figure 5: resolution stay timeline (FSB Key Attributes 2014, 4.3 and I-Annex 5) ----------
def txt(x, y, s, size=13, bold=False, anchor="middle", fill="currentColor", op=1):
    extra = (' font-weight="700"' if bold else '') + (f' opacity="{op}"' if op != 1 else '')
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{extra}>{s}</text>' 
A1, A2 = 225, 440
s = ['<defs>'
     f'<marker id="st-b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>'
     '<marker id="st-k" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker>'
     '</defs>']
s.append(txt(A1, 20, "破綻処理に入る", bold=True)); s.append(txt(A2, 20, "ステイの終わり", bold=True))
for x in (A1, A2):
    s.append(f'<line x1="{x}" x2="{x}" y1="28" y2="300" stroke="currentColor" stroke-dasharray="6 5" opacity="0.6"/>')
for i, l in enumerate(("破綻処理だけを", "理由とする解約")):
    s.append(txt(20, 108 + i*19, l, anchor="start", bold=True, fill=BLUE))
s.append(f'<rect x="{A1}" y="88" width="{A2-A1}" height="50" rx="6" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="1.8"/>')
s.append(txt((A1+A2)/2, 118, "止まる（ステイ）", 15, True))
# transfer must happen DURING the stay (I-Annex 5, 2.1(vii)(viii)), so its arrow leaves from inside the band
s.append(f'<polyline points="{(A1+A2)/2},87 {(A1+A2)/2},62 548,62" fill="none" stroke="{BLUE}" stroke-width="2.2" marker-end="url(#st-b)"/>')
s.append(f'<line x1="{A2+2}" y1="113" x2="548" y2="150" stroke="{BLUE}" stroke-width="2.2" marker-end="url(#st-b)"/>')
for y, a, b in ((36, "期間中に全部まとめて移転", "移転先が権利と義務をすべて引き継ぐ"), (124, "相手方は直ちに一括清算できる", "移転なしで期間が満了、または移転しないと通知")):
    s.append(f'<rect x="552" y="{y}" width="288" height="56" rx="8" fill="none" stroke="{BLUE}" stroke-width="1.8"/>')
    s.append(txt(696, y+24, a, 15, True)); s.append(txt(696, y+44, b, 12.5, op=0.8))
for i, l in enumerate(("支払いや担保の不履行など、", "無関係な不履行による解約")):
    s.append(txt(20, 224 + i*19, l, 12.5, True, "start"))
s.append('<rect x="200" y="206" width="640" height="50" rx="6" fill="none" stroke="currentColor" stroke-width="1.6"/>')
s.append(txt(640, 236, "ずっと妨げられない", 15, True))
s.append('<line x1="20" y1="300" x2="840" y2="300" stroke="currentColor" stroke-width="1.8" marker-end="url(#st-k)"/>')
s.append(txt(838, 320, "時間", anchor="end"))
s.append(f'<line x1="{A1+3}" y1="318" x2="{A2-3}" y2="318" stroke="currentColor" stroke-width="1.5" marker-start="url(#st-k)" marker-end="url(#st-k)"/>')
s.append(txt((A1+A2)/2, 340, "短く限る（例：2営業日以内）"))
f5 = fig(("0 0 860 352", "".join(s)),
         "図　国際原則（FSB、2014年版）が求めるステイの流れ。ステイは、当局が個別に命じる形でも、自動的に働く形でもよい。止まるのは、破綻処理に入ったことや権限の行使だけを理由とする解約権で、期間は短く限る（例として2営業日以内）。ある相手方との適格な契約は、全部まとめてしか移せない。期間が終わるまでに移転されれば、契約は移転先に引き継がれる。移転されずに期間が満了するか、移転しないと通知されたら、相手方は直ちに一括清算できる。まとめての移転と、期間の後に清算できることは、国際原則の付属文書（手引き）による。破綻処理と無関係な不履行による解約権は、どの時点でも妨げられない。期間の長さは縮尺どおりではない。日本の規定の条文には、期間の上限の数字と、まとめての移転の要件は書かれていない（本文）。",
         "破綻処理に入ったあと、ステイが働くと、それだけを理由とする解約は短い期間止まる。例は2営業日以内。この期間のうちに契約が全部まとめて移転されるか、移転されずに相手方が直ちに一括清算できるようになるかに分かれる。支払いや担保の不履行など無関係な不履行による解約は、ずっと妨げられない。")
(out / "stay_timeline.html").write_text(f5)

print("figures written")
