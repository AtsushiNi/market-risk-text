"""⑨「バンキング勘定：金利リスクとヘッジ会計」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。

今日の円のカーブは⑤⑥と同じ（chapters/06/examples.py を読み込む）。銀行の預金と貸出などの残高は、
この章のために置いた仮想のもの。
単純化（BRIEF.md の「単純化」）:
- 割引は⑥の円のカーブ（TONA のカーブ）。金利のショックは、連続複利のゼロレートに足す。
- 普通預金は、半分を「長く残る部分（コア預金）」として1〜5年に等しく配り、残りは翌日に金利が変わるとみなす。
- 貸出の倒産や期限前の返済は考えない。
- 年1回の利払い。日数は年単位。
"""

import contextlib
import io
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "06"))
with contextlib.redirect_stdout(io.StringIO()):
    import examples as ex6

C0 = ex6.M0.curve


def header(t):
    print()
    print(f"==== {t} ====")


def zero(t):
    return -math.log(C0.df(t)) / t


def df_shift(t, shock):
    """shock(t) は bp。ゼロレートに足した割引の係数"""
    if t <= 0:
        return 1.0
    return C0.df(t) * math.exp(-shock(t) * 1e-4 * t)


# BCBS の IRRBB の6つのショック（円：平行 100bp、短期 100bp、長期 100bp）
SP, SS, SL = 100.0, 100.0, 100.0
SHOCKS = {
    "平行に上げ": lambda t: SP,
    "平行に下げ": lambda t: -SP,
    "スティープ化": lambda t: -0.65 * SS * math.exp(-t / 4) + 0.9 * SL * (1 - math.exp(-t / 4)),
    "フラット化": lambda t: 0.8 * SS * math.exp(-t / 4) - 0.6 * SL * (1 - math.exp(-t / 4)),
    "短期を上げ": lambda t: SS * math.exp(-t / 4),
    "短期を下げ": lambda t: -SS * math.exp(-t / 4),
}
BASE = lambda t: 0.0

print("⑨「バンキング勘定：金利リスクとヘッジ会計」数値例の出力（単位は断りがなければ百万円）")
print("今日の円のカーブは⑤⑥と同じ。預金や貸出の残高はこの章のための仮想のもの。評価日 2026-12-14（月）")

header("0. 今日の円のカーブ（ゼロレート、連続複利）")
print("  " + "、".join(f"{t}年 {zero(t) * 100:.3f}%" for t in [0.5, 1, 2, 3, 5, 7, 10]))
print("  付録のコード用（1〜10年、小数で）: " + ", ".join(f"{zero(t):.8f}" for t in range(1, 11)))

# ---------------------------------------------------------------
# 仮想の銀行のバンキング勘定
PAR5 = ex6.PAR[4]     # 5年の釣り合う固定金利 1.30%
ITEMS = [
    # 名前, 区分, 残高, 金利の決め方, 期間, 固定金利
    ("変動金利の貸出", "資産", 40_000, "変動（半年ごと）", 0.5, None),
    ("固定金利の貸出（5年）", "資産", 30_000, "固定", 5, 0.0150),
    ("国債（10年）", "資産", 20_000, "固定", 10, 0.0170),
    ("日銀の当座預金", "資産", 10_000, "翌日", 0.0, None),
    ("普通預金", "負債", 60_000, "満期なし", None, None),
    ("定期預金（1年）", "負債", 30_000, "固定", 1, 0.0040),
]
CAPITAL = 10_000
TIER1 = 8_000
print()
print("==== 1. 仮想の銀行のバンキング勘定 ====")
for n, side, amt, how, term, rate in ITEMS:
    print(f"  {side} {n}: {amt:,}（{how}{'' if rate is None else f'、{rate * 100:.2f}%'}）")
print(f"  資本 {CAPITAL:,}（資産の合計 {sum(a for _, s, a, *_ in ITEMS if s == '資産'):,} = 負債 {sum(a for _, s, a, *_ in ITEMS if s == '負債'):,} + 資本）")
print(f"  Tier1 資本（重要性テストに使う）: {TIER1:,}（仮）")
CORE_RATIO = 0.5
print(f"  普通預金のうち長く残る部分（コア預金）: {CORE_RATIO:.0%} = {60_000 * CORE_RATIO:,.0f}。1〜5年に等しく配る。残りは翌日")
SWAP_N, SWAP_K = 15_000, PAR5
print(f"  ヘッジ：5年の金利スワップで固定を払う。想定元本 {SWAP_N:,}、固定 {SWAP_K * 100:.2f}%（今日の釣り合う固定金利）")


def cashflows(with_swap=True):
    """(時点, 金額) のリスト。資産はプラス、負債はマイナス。資本は入れない"""
    cf = []
    r6 = ex6.JPY_6M
    cf.append((0.5, 40_000 * (1 + r6 * 0.5)))                         # 変動：次の見直しで元本に戻るとみなす
    for k in range(1, 6):
        cf.append((k, 30_000 * 0.015 + (30_000 if k == 5 else 0)))
    for k in range(1, 11):
        cf.append((k, 20_000 * 0.017 + (20_000 if k == 10 else 0)))
    cf.append((0.0, 10_000))
    core = 60_000 * CORE_RATIO
    cf.append((0.0, -(60_000 - core)))
    for k in range(1, 6):
        cf.append((k, -core / 5))                                     # 普通預金の金利は0とみなす
    cf.append((1, -30_000 * 1.004))
    if with_swap:
        # 固定を払う：固定の側を払い、変動の側（今日の価値は元本 - 5年の元本の現在価値）を受け取る
        for k in range(1, 6):
            cf.append((k, -SWAP_N * SWAP_K))
        cf.append((0.0, SWAP_N))
        cf.append((5, -SWAP_N))
    return cf


def eve(shock, with_swap=True):
    return sum(a * df_shift(t, shock) for t, a in cashflows(with_swap))


header("2. ΔEVE：6つのショック")
print("  ショックの形（bp）: " + "；".join(
    f"{n} " + "、".join(f"{t}年 {f(t):+.0f}" for t in [0.5, 1, 3, 5, 10]) for n, f in SHOCKS.items()))
e0 = eve(BASE)
e0n = eve(BASE, False)
print(f"  EVE（資本を除く、資産の価値 − 負債の価値）: ヘッジあり {e0:,.2f}、ヘッジなし {e0n:,.2f}")
res = {}
for n, f in SHOCKS.items():
    d1 = eve(f) - e0
    d0 = eve(f, False) - e0n
    res[n] = (d1, d0)
    print(f"  {n}: ΔEVE ヘッジあり {d1:+,.2f}、ヘッジなし {d0:+,.2f}")
worst = min(res, key=lambda k: res[k][0])
worst_n = min(res, key=lambda k: res[k][1])
print(f"  最も悪いショック: ヘッジあり {worst} {res[worst][0]:+,.2f}（Tier1 の {-res[worst][0] / TIER1:.1%}）、"
      f"ヘッジなし {worst_n} {res[worst_n][1]:+,.2f}（Tier1 の {-res[worst_n][1] / TIER1:.1%}）")
print("  重要性テストの目安: 最も悪い ΔEVE の減少が Tier1 の15%を超えると、当局が注意して見る銀行になる")
# 項目ごとの寄与（平行に上げ、ヘッジあり）
f = SHOCKS["平行に上げ"]
parts = {
    "変動金利の貸出": [(0.5, 40_000 * (1 + ex6.JPY_6M * 0.5))],
    "固定金利の貸出（5年）": [(k, 30_000 * 0.015 + (30_000 if k == 5 else 0)) for k in range(1, 6)],
    "国債（10年）": [(k, 20_000 * 0.017 + (20_000 if k == 10 else 0)) for k in range(1, 11)],
    "普通預金（コア預金）": [(k, -60_000 * CORE_RATIO / 5) for k in range(1, 6)],
    "定期預金（1年）": [(1, -30_000 * 1.004)],
    "金利スワップ（固定を払う）": [(k, -SWAP_N * SWAP_K) for k in range(1, 6)] + [(5, -SWAP_N)],
}
print("  平行に上げたときの項目ごとの変化:")
for n, cf in parts.items():
    d = sum(a * (df_shift(t, f) - C0.df(t)) for t, a in cf)
    print(f"    {n}: {d:+,.2f}")
# コア預金の扱いを変えると
for ratio in [0.0, 0.5, 0.8]:
    CORE_RATIO = ratio
    d = eve(SHOCKS["平行に上げ"]) - eve(BASE)
    print(f"  コア預金の割合 {ratio:.0%} のとき、平行に上げの ΔEVE（ヘッジあり）: {d:+,.2f}")
CORE_RATIO = 0.5

header("3. デュレーション：国債（10年）")
cf = parts["国債（10年）"]
pv = sum(a * C0.df(t) for t, a in cf)
mac = sum(t * a * C0.df(t) for t, a in cf) / pv
y = -math.log(C0.df(10)) / 10
# 1bp（ゼロレートを平行に）
d1 = sum(a * df_shift(t, lambda _t: 1.0) for t, a in cf) - pv
print(f"  今の価値 {pv:,.2f}、デュレーション（キャッシュ・フローの時点を価値で重み付けした平均）{mac:.3f}年")
print(f"  ゼロレートを平行に1bp 上げたときの変化 {d1:+.3f}（目安: −価値 × デュレーション × 0.0001 = {-pv * mac * 1e-4:+.3f}）")
d100 = sum(a * df_shift(t, lambda _t: 100.0) for t, a in cf) - pv
print(f"  100bp 上げ: {d100:+,.2f}（目安 {-pv * mac * 0.01:+,.2f}。差は曲がり（コンベクシティ））")
# 資産と負債のデュレーション
def dur(cfs):
    v = sum(a * C0.df(t) for t, a in cfs)
    return sum(t * a * C0.df(t) for t, a in cfs) / v, v


asset_cf = parts["変動金利の貸出"] + parts["固定金利の貸出（5年）"] + parts["国債（10年）"] + [(0.0, 10_000)]
liab_cf = [(t, -a) for t, a in parts["普通預金（コア預金）"] + parts["定期預金（1年）"]] + [(0.0, 60_000 * (1 - CORE_RATIO))]
da, va = dur(asset_cf)
dl, vl = dur(liab_cf)
print(f"  資産のデュレーション {da:.3f}年（価値 {va:,.0f}）、負債のデュレーション {dl:.3f}年（価値 {vl:,.0f}）")

header("4. ΔNII：1年の利息の変化（残高は変えない）")


def dnii(shock_bp, beta, with_swap=True):
    s = shock_bp * 1e-4
    out = {}
    out["変動金利の貸出（半年後から）"] = 40_000 * s * 0.5
    out["日銀の当座預金（すぐ）"] = 10_000 * s
    out["普通預金（すぐ、追随率を掛ける）"] = -60_000 * s * beta
    out["定期預金（1年後に見直すので0）"] = 0.0
    out["固定金利の貸出、国債（0）"] = 0.0
    if with_swap:
        out["金利スワップの変動の側（毎日の TONA で受け取る）"] = SWAP_N * s
    return out


for beta in [0.3, 1.0]:
    o = dnii(100, beta)
    print(f"  平行に +100bp、普通預金の金利の追随率 {beta:.0%}: ΔNII {sum(o.values()):+,.2f}")
    for k, v in o.items():
        print(f"    {k}: {v:+,.2f}")
o = dnii(100, 0.3, with_swap=False)
print(f"  ヘッジなし（追随率30%）: ΔNII {sum(o.values()):+,.2f}")
o = dnii(-100, 0.3)
print(f"  平行に −100bp（追随率30%、ヘッジあり）: ΔNII {sum(o.values()):+,.2f}（普通預金の金利は 0 より下げられないとすると、預金の分は0になる）")
o2 = dnii(-100, 0.0)
print(f"    預金の金利を下げられない場合: ΔNII {sum(o2.values()):+,.2f}")

header("5. ヘッジ会計：固定金利の貸出をスワップでヘッジする")
# ヘッジ対象：固定金利の貸出のうち 15,000（1.50%、5年）。ヘッジ手段：5年のスワップ（固定 1.30% を払う）
loan_cf = [(k, 15_000 * 0.015 + (15_000 if k == 5 else 0)) for k in range(1, 6)]
bench_cf = [(k, 15_000 * SWAP_K + (15_000 if k == 5 else 0)) for k in range(1, 6)]   # 金利の部分だけ（1.30%）
swap_cf = [(k, -SWAP_N * SWAP_K) for k in range(1, 6)] + [(5, -SWAP_N), (0.0, SWAP_N)]


def val(cf, shock):
    return sum(a * df_shift(t, shock) for t, a in cf)


for bp in [50, -50]:
    sh = lambda t, b=bp: b
    dloan = val(loan_cf, sh) - val(loan_cf, BASE)
    dbench = val(bench_cf, sh) - val(bench_cf, BASE)
    dswap = val(swap_cf, sh) - val(swap_cf, BASE)
    print(f"  金利が平行に {bp:+d}bp 動いた場合:")
    print(f"    スワップの時価の変化 {dswap:+,.2f}、貸出の価値の変化（全体）{dloan:+,.2f}、貸出のうちヘッジする金利の部分 {dbench:+,.2f}")
    print(f"    比（スワップ ÷ ヘッジする部分の逆）: {-dswap / dbench:.1%}、貸出の全体と比べると {-dswap / dloan:.1%}")
    print(f"    ヘッジ会計なし: 損益に {dswap:+,.2f}（貸出は時価で測らないので、反対の動きは損益に出ない）")
    print(f"    時価ヘッジ・公正価値ヘッジ（ヘッジする金利の部分で貸出の帳簿の額を直す）: 損益に {dswap + dbench:+,.2f}（スワップ {dswap:+,.2f}、貸出 {dbench:+,.2f}）")
    print(f"    繰延ヘッジ（日本基準の原則）: 損益に 0、純資産の繰延ヘッジ損益に {dswap:+,.2f}")
# 有効性の比の範囲
print("  日本基準の有効性の判定の目安: 比が 80%〜125% の範囲（IFRS 第9号は決まった範囲を使わない）")
# 効かないヘッジの例：スワップの期間がずれている（7年のスワップを使った）
swap7 = [(k, -SWAP_N * ex6.PAR[6]) for k in range(1, 8)] + [(7, -SWAP_N), (0.0, SWAP_N)]
sh = lambda t: 50.0
d7 = val(swap7, sh) - val(swap7, BASE)
db = val(bench_cf, sh) - val(bench_cf, BASE)
print(f"  例：期間がずれたヘッジ（7年のスワップ、固定 {ex6.PAR[6] * 100:.2f}%）で +50bp: スワップ {d7:+,.2f}、ヘッジする部分 {db:+,.2f}、比 {-d7 / db:.1%} -> 範囲の外")
print(f"    IFRS の公正価値ヘッジで扱えば、損益に {d7 + db:+,.2f} が残る（日本基準では範囲の外なので、ヘッジ会計を続けられず、スワップの {d7:+,.2f} が損益に出る）")
# 特例処理：スワップを時価で測らず、利息を合わせる
print(f"  金利スワップの特例処理（日本基準）: 条件を満たせば、スワップを時価で測らず、貸出の利息 1.50% と")
print(f"    スワップの受け払い（変動を受け取り、固定 {SWAP_K * 100:.2f}% を払う）を合わせて、変動金利 + {(0.015 - SWAP_K) * 1e4:.0f}bp の貸出のように扱う")

header("6. ロンドンの鯨（2012年。公開報告書の数）")
print("  JPモルガンの CIO の取引の損失: 少なくとも 62億ドル（米国上院の常設調査小委員会の報告書、2013年3月）")
print("  2012年1月に入れた新しい VaR のモデルは、計算の誤り（変化を平均ではなく合計で割った）などで、値動きを約半分に小さく見せた（JPモルガンの調査報告書、2013年1月）。")
print("  2012年5月に元のモデルに戻した")
print(f"    ⑥の分散共分散法で、標準偏差を半分にすると VaR は {ex6.Z99 * math.sqrt(sum(ex6.S[i] * ex6.COV[i][j] * ex6.S[j] for i in range(ex6.NF) for j in range(ex6.NF))) / 2:.2f}（もとは {ex6.Z99 * math.sqrt(sum(ex6.S[i] * ex6.COV[i][j] * ex6.S[j] for i in range(ex6.NF) for j in range(ex6.NF))):.2f}）")
