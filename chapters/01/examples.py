"""①「銀行がデリバティブを扱う理由」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。「仮定」と書いた数字は、説明のために置いたもの。

単純化:
- 割引しない（将来の受け取りを今の価値に直さない）。
- 金利スワップの時価の変化 = 想定元本 x 金利の変化 x 残りの年数。
- 為替予約の時価の変化 = 想定元本（円換算）x ドルの変化率。
- 売買の費用は、例3で明示したもの以外は 0。
"""

# 章で共通に使う取引。時価は銀行Aから見た値
# sign: 金利スワップは 固定受け=+1 / 固定払い=-1、為替予約は ドル買い=+1 / ドル売り=-1
TRADES = [
    {"id": "T1", "kind": "金利", "sign": +1, "side": "固定受け", "notional": 10_000, "years": 7.0, "mtm": 250},
    {"id": "T2", "kind": "金利", "sign": -1, "side": "固定払い", "notional": 8_000, "years": 3.0, "mtm": -180},
    {"id": "T3", "kind": "為替", "sign": +1, "side": "ドル買い", "notional": 5_000, "years": 1.0, "mtm": 90},
    {"id": "T4", "kind": "為替", "sign": -1, "side": "ドル売り", "notional": 3_000, "years": 0.5, "mtm": -40},
]
T = {t["id"]: t for t in TRADES}


def swap_change(sign, notional, years, dr):
    """金利が dr 動いたときの時価の変化。固定受けは金利が上がると損をする。"""
    return -sign * notional * dr * years + 0.0


def fx_change(sign, notional, pct):
    """ドルが pct（割合）動いたときの時価の変化。ドル買いはドルが上がると得をする。"""
    return sign * notional * pct


def title(s):
    print()
    print("=" * 4, s, "=" * 4)


# ---------------------------------------------------------------- 1
def ex1():
    title("1. 利ざやとリスクの大きさ（T1）")
    t = T["T1"]
    spread = 0.0002  # 0.02%（仮定）
    move = 0.001     # 0.1%（仮定）
    per_year = t["notional"] * spread
    total = per_year * t["years"]
    change = swap_change(t["sign"], t["notional"], t["years"], move)
    print(f"利ざや（仮定 {spread:.2%}）: 年 {per_year:.1f}、{t['years']:.0f}年の合計 {total:.1f}")
    print(f"利ざやの合計 / 想定元本: {total / t['notional']:.2%}")
    print(f"市場の金利が +{move:.1%} 動いたとき、1年あたり少なく受け取る額: {t['notional'] * move:.1f}")
    print(f"市場の金利が +{move:.1%} 動いたときの時価の変化: {change:+.1f}")
    print(f"時価の変化の大きさ / 利ざやの合計: {abs(change) / total:.1f} 倍")
    be = total / (t["notional"] * t["years"])
    print(f"利ざやの合計が消える金利の変化: {be:.2%}")
    print(f"B社が倒れ、T1 だけ、担保なし、回収ゼロ（仮定）: 失う時価 {t['mtm']}、"
          f"利ざやの合計の {t['mtm'] / total:.1f} 倍")


# ---------------------------------------------------------------- 2
def ex2():
    title("2. まとめてヘッジする")
    t1, t2, t3, t4 = (T[k] for k in ("T1", "T2", "T3", "T4"))
    up = 0.001
    c1 = swap_change(t1["sign"], t1["notional"], t1["years"], up)
    c2 = swap_change(t2["sign"], t2["notional"], t2["years"], up)
    net = c1 + c2
    hedge = abs(net) / (up * t1["years"])  # 7年の固定払いスワップ1本で差を打ち消す
    gross = t1["notional"] + t2["notional"]
    print(f"[金利] 全期間 +{up:.1%}: T1 {c1:+.1f}、T2 {c2:+.1f}、差し引き {net:+.1f}")
    print(f"別々に打ち消すときの想定元本の合計: {gross:,}")
    print(f"残りだけを7年の固定払い1本で打ち消すときの想定元本: {hedge:,.0f}（別々の場合の {hedge / gross:.1%}）")
    print(f"想定元本の単純な差: {t1['notional'] - t2['notional']:,}")
    wrong = swap_change(-1, t1["notional"] - t2["notional"], t1["years"], up)
    print(f"  単純な差 2,000 を7年の固定払いで打ち消した場合、+{up:.1%} で残る損益: {net + wrong:+.1f}")
    print("残りだけ打ち消した後に残る損益:")
    for label, d7, d3 in (
        ("7年も3年も +0.1%", up, up),
        ("7年だけ +0.1%", up, 0.0),
        ("3年だけ +0.1%", 0.0, up),
    ):
        a = swap_change(t1["sign"], t1["notional"], t1["years"], d7)
        b = swap_change(t2["sign"], t2["notional"], t2["years"], d3)
        h = swap_change(-1, hedge, t1["years"], d7)
        print(f"  {label}: T1 {a:+.1f}、T2 {b:+.1f}、ヘッジ {h:+.1f}、合計 {round(a + b + h, 6) + 0.0:+.1f}"
              "（別々に打ち消していれば 0.0）")
    pct = 0.01
    f3 = fx_change(t3["sign"], t3["notional"], pct)
    f4 = fx_change(t4["sign"], t4["notional"], pct)
    netfx = t3["notional"] - t4["notional"]
    print(f"[為替] ドル +{pct:.0%}: T3 {f3:+.1f}、T4 {f4:+.1f}、差し引き {f3 + f4:+.1f}")
    print(f"別々: 想定元本の合計 {t3['notional'] + t4['notional']:,}、残りだけ: ドル売り {netfx:,}")
    print(f"半年後に T4 が終わると残るポジション: ドル買い {t3['notional'] - netfx:,}、"
          f"ドル +{pct:.0%} で {fx_change(1, t3['notional'] - netfx, pct):+.1f}")


# ---------------------------------------------------------------- 3
# 仮想の商品。数量は1単位を額面100とする。注文と相場は固定の値（仮定）
ORDERS = [+10, +10, -5, +10, -5, -10]   # デスクから見て +は買い（顧客が売る）、-は売り（顧客が買う）
DOWN = [100.0, 99.9, 99.7, 99.6, 99.4, 99.3, 99.2]  # 各注文の時点の中値と、最後の評価の中値
UP = [round(200.0 - p, 1) for p in DOWN]            # 上下を逆にした相場
HALF = 0.05    # 顧客への値段と中値の差（片側）
COST = 0.02    # ポジションをほかの業者との取引で打ち消すときに払う、中値との差（片側）


def run(mids, flatten):
    inv, spread, inventory, cost = 0, 0.0, 0.0, 0.0
    rows = []
    for i, q in enumerate(ORDERS):
        spread += abs(q) * HALF
        inv += q
        if flatten:
            cost += abs(inv) * COST
            inv = 0
        pl = inv * (mids[i + 1] - mids[i])
        inventory += pl
        rows.append((i + 1, q, mids[i], inv, pl))
    return {"spread": spread, "cost": 0.0 - cost, "inventory": inventory,
            "total": spread - cost + inventory, "end_inv": inv, "rows": rows}


def ex3():
    title("3. 値段を出し続ける仕事の損益")
    print(f"顧客への値段は中値 +-{HALF}、打ち消す費用は中値から {COST}（いずれも仮定）")
    r = run(DOWN, False)
    for n, q, m, inv, pl in r["rows"]:
        print(f"  注文{n}: デスクの{'買い' if q > 0 else '売り'} {abs(q)}、下げ相場の中値 {m}、"
              f"上げ相場の中値 {UP[n - 1]}、(b)のポジション {inv}、"
              f"次の時点までの(b)のポジションの値動き（下げ相場）{pl:+.1f}")
    print(f"  最後の評価の中値: 下げ {DOWN[-1]}、上げ {UP[-1]}")
    for name, mids in (("下げ相場", DOWN), ("上げ相場", UP)):
        for desk, fl in (("(a) すぐ打ち消す", True), ("(b) 持ち続ける", False)):
            x = run(mids, fl)
            print(f"{name} {desk}: 利ざや {x['spread']:+.1f}、打ち消す費用 {x['cost']:+.1f}、"
                  f"ポジションの値動き {x['inventory']:+.1f}、合計 {x['total']:+.1f}（最後のポジション {x['end_inv']}）")
    n = sum(abs(q) for q in ORDERS)
    print(f"顧客との取引量: {n}、(a) で打ち消す費用が利ざやと同じになる片側の費用: {HALF}")
    wide = 0.06
    print(f"打ち消す費用が片側 {wide} に広がった場合の (a) の合計: {n * HALF - n * wide:+.1f}")


# ---------------------------------------------------------------- 4
def ex4():
    title("4. 取引高に占める非金融の顧客の比率（日本分、資料 S3 図表9）")
    nonfin, total = 7, 1_698  # 億ドル、1日平均
    print(f"{nonfin} / {total:,} 億ドル = {nonfin / total:.1%}")


# ---------------------------------------------------------------- 5
def ex5():
    title("5. 銀行自身のためのヘッジ（仮定の貸出）")
    loan, up = 1_000, 0.001
    print(f"固定金利の貸出 {loan:,}、資金の金利が +{up:.1%}: 年の収支 {-loan * up:+.1f}")
    print(f"同額の固定払いスワップの変動金利の受け取り: 年 {loan * up:+.1f}、合計 {-loan * up + loan * up:+.1f}")


# ---------------------------------------------------------------- 6
def ex6():
    title("6. 4取引の時価を、デスクの単位で合計する")
    for k in ("金利", "為替"):
        print(f"{k}のデスク: 時価の合計 {sum(t['mtm'] for t in TRADES if t['kind'] == k):+}")


# ---------------------------------------------------------------- 7
def ex7():
    title("7. ベアリングスの88888口座の累積損失（資料 O2 Figure 4.1、百万円）")
    cum = [("1992年末", 395), ("1993年末", 4_032), ("1994年末", 33_502), ("1995年2月27日", 129_870)]
    prev = 0
    for d, c in cum:
        print(f"  {d}: 累積 {c:,}（億円では {c / 100:,.0f}）、この期間の増加 {c - prev:,}")
        prev = c
    last = cum[-1][1] - cum[-2][1]
    print(f"1995年に入ってからの増加が占める割合: {last / cum[-1][1]:.0%}")


# ---------------------------------------------------------------- 8
def reconcile(a, b):
    """2つの記録を取引番号で突き合わせ、食い違いを返す。"""
    out = []
    for k in sorted(set(a) | set(b)):
        if k not in a:
            out.append((k, "左の記録にない", b[k]))
        elif k not in b:
            out.append((k, "右の記録にない", a[k]))
        elif a[k] != b[k]:
            out.append((k, "内容が違う", (a[k], b[k])))
    return out


def ex8():
    title("8. 記録の突き合わせ（仮想の誤り）")
    truth = {t["id"]: (t["side"], t["notional"]) for t in TRADES}
    front = dict(truth)
    front["T4"] = ("ドル買い", 3_000)          # 売りと買いの取り違え
    confirm = dict(truth)
    confirm["X1"] = ("ドル買い", 4_000)        # 銀行の記録にない取引
    back = dict(front)                          # バックがフロントの記録を写しただけの場合
    print("フロントとバック（写しただけ）:", reconcile(front, back) or "食い違いなし")
    print("フロントと相手の確認書:")
    for row in reconcile(front, confirm):
        print("  ", row)
    def net(rec):
        return sum(n if side == "ドル買い" else -n for side, n in rec.values() if side.startswith("ドル"))
    right, wrong = net(confirm), net(front)
    print(f"為替の差し引き: 確認書どおり（X1 を含む） ドル買い {right:,}、フロントの記録 ドル買い {wrong:,}、ずれ {wrong - right:,}")
    print(f"ドルが 1% 動いたときの変化: 確認書どおり {right * 0.01:.1f}、フロントの記録 {wrong * 0.01:.1f}")


# ---------------------------------------------------------------- 9
def ex9():
    title("9. 演習の計算")
    spread = 0.0002
    n, y = T["T2"]["notional"], T["T2"]["years"]
    tot = n * spread * y
    print(f"演習1: T2 に同じ利ざや 0.02% を仮定すると {y:.0f}年の合計 {tot:.1f}")
    for dr in (0.001, -0.001):
        print(f"  打ち消す前に金利が {dr:+.1%}: 時価の変化 {swap_change(-1, n, y, dr):+.1f}、"
              f"利ざやの {abs(swap_change(-1, n, y, dr)) / tot:.1f} 倍")
    # 演習3: 2つのデスクの損益の内訳（仮想）
    for d, s, i in (("P", 30, 5), ("Q", 6, 29)):
        print(f"演習3 デスク{d}: 新しい取引 {s}、ポジションの値動き {i}、合計 {s + i}、新しい取引の割合 {s / (s + i):.0%}")


if __name__ == "__main__":
    print("①「銀行がデリバティブを扱う理由」数値例の出力（単位は断りがなければ百万円）")
    for f in (ex1, ex2, ex3, ex4, ex5, ex6, ex7, ex8, ex9):
        f()
