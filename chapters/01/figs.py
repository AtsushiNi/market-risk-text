"""①の図。数値は examples.py と資料 O2 から取る。実行: python3 figs.py（figs/ に出力）"""
import pathlib
import examples as ex

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)
BLUE = "var(--blue, #1240e0)"


def text(x, y, t, size=15, anchor="start", bold=False, color="currentColor", op=1):
    w = ' font-weight="700"' if bold else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"{w} fill="{color}" opacity="{op}">{t}</text>'


def save(name, w, h, parts, caption, label):
    (out / f"{name}.html").write_text(
        f'<figure><svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" '
        f'style="display:block;width:100%;max-width:{w}px;height:auto;margin:0 auto;color:var(--ink)">{"".join(parts)}</svg>'
        f'<figcaption>{caption}</figcaption></figure>', encoding="utf-8")


def arrow(x1, x2, y, color, dash=False):
    s = 1 if x2 > x1 else -1
    d = ' stroke-dasharray="6 5"' if dash else ""
    return (f'<line x1="{x1}" y1="{y}" x2="{x2 - s * 8}" y2="{y}" stroke="{color}" stroke-width="2.2"{d}/>'
            f'<path d="M{x2} {y} l{-s * 11} -6 v12 z" fill="{color}"/>')


# ---- 図1：顧客の取引と、打ち消す取引
n = ex.T["T1"]["notional"]
per_year, total = n * 0.0002, n * 0.0002 * 7
p = []
for x, a, b in ((8, "顧客", "B社"), (235, "銀行A", ""), (462, "市場の", "相手")):
    p.append(f'<rect x="{x}" y="30" width="90" height="130" rx="8" fill="none" stroke="currentColor" stroke-width="1.6"/>')
    if b:
        p += [text(x + 45, 90, a, 16, "middle", True), text(x + 45, 112, b, 16, "middle", True)]
    else:
        p.append(text(x + 45, 101, a, 16, "middle", True))
for x1, x2, t in ((98, 235, "固定（0.02%高い）"), (325, 462, "固定（市場の水準）")):
    p += [arrow(x1 + 4, x2 - 4, 68, BLUE), text((x1 + x2) / 2, 55, t, 14, "middle", color=BLUE)]
for x1, x2 in ((235, 98), (462, 325)):
    p += [arrow(x1 - 4, x2 + 4, 125, "currentColor", True), text((x1 + x2) / 2, 148, "変動", 14, "middle")]
p += [text(280, 196, f"変動は同じ額が通り抜け、固定の差 0.02%（年 {per_year:.1f}）が残る", 15, "middle", True)]
save("hedge_flow", 560, 212, p,
     f"図　T1 と同じ額と期間の取引を結び、すぐに市場で打ち消した場合の、利息の流れ。利ざや 0.02% は仮定。7年の合計は {total:.1f}（百万円、割引なし）。打ち消すのが遅れると、右側の固定金利が動き、残る差も変わる。",
     "顧客B社は銀行Aに固定金利を払い、銀行Aは市場の相手に固定金利を払う。B社の固定金利のほうが0.02%高い。"
     "変動金利は市場の相手から銀行Aへ、銀行AからB社へ、逆向きに同じ額が流れる。銀行Aには固定金利の差が残る。")

# ---- 図2：ベアリングスの出来事と累積の損失（O2 p.11、18、64、65、244）
rows = [("1992年 7月", "88888口座が開かれる", None), ("12月末", "", 395),
        ("1993年12月末", "", 4_032),
        ("1994年 夏", "社内監査が現地を調べる", None),
        ("10月", "監査の報告書がまとまる：取引と事務を分けるよう勧告", None),
        ("12月末", "", 33_502),
        ("1995年 2月", "本部の担当者が現地へ。食い違いが見つかる", None),
        ("2月26日", "破綻（裁判所が管理人を任命）", None), ("2月27日", "", 129_870)]
p, y = [], 30
last = 30 + 38 * (len(rows) - 1)
p.append(f'<line x1="128" y1="{y}" x2="128" y2="{last}" stroke="currentColor" stroke-width="2" opacity="0.35"/>')
for d, e, loss in rows:
    c = BLUE if loss else "currentColor"
    p.append(f'<circle cx="128" cy="{y}" r="6" fill="{c}"/>')
    p.append(text(112, y + 5, d, 14, "end"))
    p.append(text(146, y + 5, f"累積の損失　{loss:,}" if loss else e, 15, bold=bool(loss), color=c))
    y += 38
save("barings_timeline", 560, last + 24, p,
     "図　ベアリングスの出来事と、88888口座の累積の損失（青、単位は百万円）。間隔は実際の時間の長さに比例しない。損失は、調査団が主に口座の明細の写しから計算したもので、取引所が持つ記録とは照合できていない。",
     "1992年7月に口座が開かれ、累積の損失は1992年末395、1993年末4,032、1994年末33,502、1995年2月27日129,870百万円。"
     "1994年夏に社内監査があり、10月の報告書が分離を勧告した。1995年2月に食い違いが見つかり、2月26日に破綻した。")
