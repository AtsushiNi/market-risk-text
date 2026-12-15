"""①の図。数値は examples.py と資料 O2 から取る。実行: python3 figs.py（figs/ に出力）"""
import pathlib
import examples as ex

out = pathlib.Path(__file__).with_name("figs")
out.mkdir(exist_ok=True)


def save(name, body, caption):
    (out / f"{name}.html").write_text(f"<figure>{body}<figcaption>{caption}</figcaption></figure>", encoding="utf-8")


# 図は HTML で組む。画面の幅に合わせて並びが変わり、スマホでも文字が縮まない。見た目は tools/page_template.html の .flow と .tl

# ---- 図1：顧客の取引と、打ち消す取引
n = ex.T["T1"]["notional"]
per_year, total = n * 0.0002, n * 0.0002 * 7
box = lambda t: f'<div class="box">{t}</div>'
ar = lambda fx: f'<div class="ar"><span class="fx">固定（{fx}）</span><span class="fl">変動</span></div>'
label = ("顧客B社は銀行Aに固定金利を払い、銀行Aは市場の相手に固定金利を払う。B社の固定金利のほうが0.02%高い。"
         "変動金利は市場の相手から銀行Aへ、銀行AからB社へ、逆向きに同じ額が流れる。銀行Aには固定金利の差が残る。")
save("hedge_flow",
     f'<div class="flow" role="img" aria-label="{label}">{box("顧客B社")}{ar("0.02%高い")}{box("銀行A")}{ar("市場の水準")}{box("市場の相手")}</div>'
     f'<p class="figsum">変動は同じ額が通り抜け、固定の差 0.02%（年 {per_year:.1f}）が残る</p>',
     f"図　T1 と同じ額と期間の取引を結び、すぐに市場で打ち消した場合の、利息の流れ。利ざや 0.02% は仮定。7年の合計は {total:.1f}（百万円、割引なし）。打ち消すのが遅れると、右側の固定金利が動き、残る差も変わる。")

# ---- 図2：ベアリングスの出来事と累積の損失（O2 p.11、18、64、65、244）
rows = [("1992年 7月", "88888口座が開かれる", None), ("12月末", "", 395),
        ("1993年12月末", "", 4_032),
        ("1994年 夏", "社内監査が現地を調べる", None),
        ("10月", "監査の報告書がまとまる：取引と事務を分けるよう勧告", None),
        ("12月末", "", 33_502),
        ("1995年 2月", "本部の担当者が現地へ。食い違いが見つかる", None),
        ("2月26日", "破綻（裁判所が管理人を任命）", None), ("2月27日", "", 129_870)]
top = max(r[2] or 0 for r in rows)
li = []
for d, e, loss in rows:
    if loss:  # 棒の長さは最後の損失に対する比（短すぎる棒は CSS の min-width で見えるようにする）
        li.append(f'<li class="hit"><span class="d">{d}</span><span class="e">累積の損失　{loss:,}'
                  f'<i class="bar" style="width:{loss / top * 100:.2f}%"></i></span></li>')
    else:
        li.append(f'<li><span class="d">{d}</span><span class="e">{e}</span></li>')
save("barings_timeline", f'<ol class="tl">{"".join(li)}</ol>',
     "図　ベアリングスの出来事と、88888口座の累積の損失（色の付いた行と棒、単位は百万円）。棒の長さは損失の大きさに比例するが、行の間隔は実際の時間の長さに比例しない。損失は、調査団が主に口座の明細の写しから計算したもので、取引所が持つ記録とは照合できていない。")

# ---- 図3：為替予約の差し引きは、時間がたつだけで変わる（examples.py の計算2）
t3, t4 = ex.T["T3"], ex.T["T4"]
hedge = t3["notional"] - t4["notional"]            # 今日の差し引きを打ち消すドル売り
left = t3["notional"] - hedge                       # T4 が終わった後に残るドル買い
pos = lambda y: f"{y / t3['years'] * 100:.0f}%"     # 1年を 100% とした位置
bar = lambda cls, a, b, t: f'<span class="br {cls}" style="left:{pos(a)};width:{pos(b - a)}">{t}</span>'
row = lambda lb, bars, cls="": f'<div class="lb {cls}">{lb}</div><div class="tk {cls}">{bars}</div>'
label = (f"今日から半年後までは、T3 のドル買い{t3['notional']:,}を、T4 のドル売り{t4['notional']:,}と、加えたドル売り{hedge:,}で打ち消し、"
         f"差し引きは0。半年後に T4 が終わると、1年後まで差し引きドル買い{left:,}が残る。")
save("fx_gap",
     f'<div class="gantt" role="img" aria-label="{label}">'
     '<div class="lb sp"></div><div class="tk sc"><span>今日</span><span style="left:50%">半年後</span><span style="left:100%">1年後</span></div>'
     + row("<b>T3</b>B社との取引", bar("buy", 0, t3["years"], f"ドル買い {t3['notional']:,}"))
     + row("<b>T4</b>B社との取引", bar("sell", 0, t4["years"], f"ドル売り {t4['notional']:,}"))
     + row("<b>加えた取引</b>市場の相手と", bar("sell", 0, t3["years"], f"ドル売り {hedge:,}"))
     + row("<b>差し引き</b>", bar("zero", 0, t4["years"], "0") + bar("buy", t4["years"], t3["years"], f"ドル買い {left:,}"), "net")
     + "</div>",
     f"図　T3、T4 と、今日の差し引きを打ち消すために加えたドル売り（百万円、円換算）。縦の線は、T4 が終わる半年後。"
     f"T4 で渡すドルは、その時に市場で買うと仮定する。T4 がなくなると、ドル買い {left:,} が残る。")
