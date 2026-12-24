"""⑬の図。数値は examples_output.txt から読む（examples.py を実行し直さない）。実行: python3 figs.py（figs/ に出力）"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TXT = (HERE / "examples_output.txt").read_text(encoding="utf-8")
out = HERE / "figs"
out.mkdir(exist_ok=True)


def g(pattern):
    m = re.search(pattern, TXT)
    assert m, pattern
    return float(m.group(1).replace(",", ""))


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


def bars(rows, vmax, ticks, L=170, R=318, H=30, fmt="{:.2f}"):
    X = lambda v: L + v / vmax * (R - L)
    B = 6 + H * len(rows)
    body = "".join(f'<line class="ax" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="6" y2="{B}"/><text x="{X(v):.1f}" y="{B + 16}" text-anchor="middle">{v:,}</text>' for v in ticks)
    body += f'<line class="zr" x1="{L}" x2="{L}" y1="6" y2="{B}"/><text x="{L}" y="{B + 16}" text-anchor="middle">0</text>'
    for j, row in enumerate(rows):
        n, v, cls = row[0], row[1], row[2]
        y = 6 + j * H
        body += f'<text x="4" y="{y + 19}">{n}</text>'
        if v > 0:
            body += f'<rect {cls} x="{L}" y="{y + 7}" width="{X(v) - L:.1f}" height="{H - 12}"/>'
        if len(row) > 3 and row[3] is not None:      # 上限の前の値を点線の枠で。値は枠の外に書く
            body += f'<rect fill="none" class="gd" x="{L}" y="{y + 7}" width="{X(row[3]) - L:.1f}" height="{H - 12}"/>'
            body += f'<text class="em" x="{X(row[3]) + 4:.1f}" y="{y + 20}">{fmt.format(v)}</text>'
        else:
            body += f'<text class="em" x="{X(v) + 4:.1f}" y="{y + 20}">{fmt.format(v)}</text>'
    return body, B + 24


# ---- 図1：EAD の組み上がりと、ネッティング・担保での比べ（1、2節）
ir = g(r"アドオン（0.5%）([\d.]+)")
fx = g(r"アドオン（4%）([\d.]+)")
addon = g(r"合計アドオン ([\d.]+)。RC")
mult = g(r"乗数 = ([\d.]+)")
ead = g(r"EAD = 1.4 × \(RC \+ 乗数 × アドオン\) = ([\d.]+)")
sep = g(r"合計 ([\d.]+)。まとめると")
t14 = g(r"T1〜T4 だけ.*EAD ([\d.]+)")
col = g(r"EAD = ([\d.]+)（担保なしの")
imm = g(r"= ([\d.]+)（内部モデル方式の EAD の形）")
rows = [("取引ごとの合計", sep, 'class="pt" opacity="0.4"'),
        ("T1〜T4 だけ", t14, 'class="pt" opacity="0.4"'),
        ("5取引（担保なし）", ead, 'class="pt"'),
        ("5取引（担保あり）", col, 'class="pt" opacity="0.7"'),
        ("⑩の実効 EPE × 1.4", imm, 'class="lg" opacity="0.45"')]
b2, h2 = bars(rows, 1500, (500, 1000), L=150, R=290)
# 上に組み上がりの式
top = (f'<text class="lg" x="4" y="16">5取引の EAD の組み上がり</text>'
       f'<text x="4" y="38">金利のアドオン {ir:.2f} ＋ ドル円 {fx:.2f} ＝ {addon:.2f}</text>'
       f'<text x="4" y="58">× 乗数 {mult:.4f}（RC は0）× α 1.4 ＝ </text>'
       f'<text class="em" x="250" y="58">EAD {ead:.2f}</text>')
body = top + f'<g transform="translate(0,76)">{b2}</g>'
label = (f"5取引の SA-CCR の EAD は、金利のアドオン {ir:.2f} とドル円 {fx:.2f} の合計 {addon:.2f} に、乗数 {mult:.4f} と 1.4 を掛けて {ead:.2f}。"
         + "比べ：" + "、".join(f"{n} {v:.2f}" for n, v, _ in rows) + "。")
svg = f'<svg class="chart" viewBox="0 0 360 {76 + h2}" role="img" aria-label="{label}">{body}</svg>'
save("ead", svg,
     f"図　SA-CCR の EAD。5取引を1つのネッティングセットにまとめると、取引ごとの合計 {sep:,.2f} の約 {ead / sep:.0%} になる。"
     f"担保を受け渡すと、MPOR の分だけが残り {col:.2f} に下がる。⑩のシミュレーションに 1.4 を掛けた {imm:.2f} より大きいのは、規制の式が保守的に作られているため。")

# ---- 図2：閾値と MPOR で EAD がどう動くか（2節）
m20 = g(r"MPOR が20営業日なら .*EAD ([\d.]+)")
th100 = g(r"閾値 100.*-> EAD ([\d.]+)")
th500_pre = g(r"閾値 500.*上限の前の EAD ([\d.]+)")
th500 = g(r"閾値 500.*-> EAD ([\d.]+)")
rows = [("閾値0、MPOR 10日", col, 'class="pt"'),
        ("閾値0、MPOR 20日", m20, 'class="pt"'),
        ("閾値100、MPOR 10日", th100, 'class="pt"'),
        ("閾値500、MPOR 10日", th500, 'class="pt"', th500_pre),
        ("担保なし（上限）", ead, 'class="pt" opacity="0.4"')]
b, h = bars(rows, 900, (300, 600, 900))
X = lambda v: 170 + v / 900 * (318 - 170)
label = ("担保の条件ごとの EAD。" + "、".join(f"{r[0]} {r[1]:.2f}" for r in rows) +
         f"。閾値500では上限の前は {th500_pre:.2f} だが、担保なしの {ead:.2f} が上限になる。")
svg = f'<svg class="chart" viewBox="0 0 360 {h + 10}" role="img" aria-label="{label}">{b}</svg>'
save("threshold", svg,
     f"図　担保の条件ごとの SA-CCR の EAD。閾値が大きいほど RC の下限（閾値 ＋ 最低の受け渡し額）が上がり、EAD も上がる。"
     f"閾値500では式のままなら {th500_pre:.2f}（点線の枠）だが、担保なしの EAD {ead:.2f} が上限になる。")

# ---- 図3：与信枠の使用量を何で測るか（6節）
cur = g(r"今日のエクスポージャ（ネッティング後）([\d.]+)")
gross = g(r"ネッティングなし ([\d.]+)")
pfe = g(r"⑩の PFE 95% の最大 ([\d.]+)")
rows = [("今日（ネッティング後）", cur, 'class="pt"'),
        ("今日（ネッティングなし）", gross, 'class="pt"'),
        ("SA-CCR の EAD", ead, 'class="pt"'),
        ("⑩の PFE 95% の最大", pfe, 'class="pt"')]
b, h = bars(rows, 600, (200, 400, 600))
label = "B社とのデリバティブの、与信枠の使用量の測り方ごとの値。" + "、".join(f"{r[0]} {r[1]:.2f}" for r in rows) + "。"
svg = f'<svg class="chart" viewBox="0 0 360 {h}" role="img" aria-label="{label}">{b}</svg>'
save("limits", svg,
     "図　同じ B社との5取引でも、与信枠の使用量を何で測るかで、0 から 505.21 まで変わる。"
     "与信枠の限度を決めるときには、どの尺度で測るかを一緒に決めておく必要がある。")
