"""⑧「市場リスクの資本」の数値例。標準ライブラリだけ。
実行: python3 examples.py > examples_output.txt
単位は、断りがなければ百万円。

⑥の計算（chapters/06/examples.py）を読み込んで使う。市場の値と過去の値動きは、すべて仮想のもの。
規制の数（リスク・ウェイト、相関、流動性ホライズン、閾値）はバーゼルの枠組み（MAR21、MAR32、MAR33）による。
単純化（BRIEF.md の「単純化」）:
- 標準的方式の金利の感応度は、⑤⑥の「釣り合う固定金利を1bp 動かした」感応度を、規制の期間の点に
  直線で配り直して使う（本来は規制が求める金利の動かし方に合わせる）。
- 円とドルの金利のリスク・ウェイトは √2 で割る扱い（MAR21.44）を使う。為替（ドル円）も √2 で割る（MAR21.88）。
  為替の曲がりの計算では √2 で割らず、15% 動かす。
- 内部モデル方式は、ES を荒れた1年（⑥の古い方の250日）の重なる10日の動きで測る。ファクターを減らした
  計算（reduced set）は使わず、全部のファクターで測る。60日の平均、NMRF、DRC は入れない。
"""

import contextlib
import io
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "06"))
with contextlib.redirect_stdout(io.StringIO()):
    import examples as ex6

NF, I_FX, I_USD, I_VOL = ex6.NF, ex6.I_FX, ex6.I_USD, ex6.I_VOL
SENS, TR = ex6.SENS, ex6.TRADES
SQ2 = math.sqrt(2)


def header(t):
    print()
    print(f"==== {t} ====")


print("⑧「市場リスクの資本」数値例の出力（単位は断りがなければ百万円）")
print("市場の値と過去の値動きは、すべて仮想のもの（⑥と同じ）。評価日 2026-12-14（月）")

# ---------------------------------------------------------------
header("1. デスクと勘定")
DESKS = {"円金利デスク": ["T1", "T2"], "為替デスク": ["T3", "T4", "T5"]}
for d, ts in DESKS.items():
    print(f"  {d}: {'、'.join(ts)}（時価の合計 {sum(ex6.V0[t] for t in ts):+.2f}）")
print("  5取引はすべてトレーディング勘定にあるとする")

# ---------------------------------------------------------------
header("2. 標準的方式（感応度方式）：金利のデルタ")
REG_T = [0.25, 0.5, 1, 2, 3, 5, 10, 15, 20, 30]
RW_GIRR = {0.25: 1.7, 0.5: 1.7, 1: 1.6, 2: 1.3, 3: 1.2, 5: 1.1, 10: 1.1, 15: 1.1, 20: 1.1, 30: 1.1}   # %


def to_reg(t):
    """期間 t の感応度を、規制の期間の点に直線で配る。{点: 割合}"""
    if t in REG_T:
        return {int(t) if t == int(t) else t: 1.0}
    for a, b in zip(REG_T, REG_T[1:]):
        if a < t < b:
            return {a: (b - t) / (b - a), b: (t - a) / (b - a)}


# 円：⑥の点（半年、1〜10年）の感応度（1bp あたり、5取引の合計）
jpy_bp = {}
print("  円の点ごとの感応度（1bp あたり）を、規制の期間の点に配り直す:")
for i, tau in enumerate(ex6.PILLARS):
    s = sum(SENS[i].values())
    if abs(s) < 1e-4:
        continue
    alloc = to_reg(tau)
    for k, w in alloc.items():
        jpy_bp[k] = jpy_bp.get(k, 0.0) + s * w
    print(f"    {ex6.PILLAR_NAMES[i]} {s:+.4f} -> " + "、".join(f"{k}年 {w:.0%}" for k, w in alloc.items()))
print("  規制の点ごと（円）: " + "、".join(f"{k}年 {v:+.4f}" for k, v in sorted(jpy_bp.items())))
# ドル：取引ごとに期間で分ける（T3、T5 は1年、T4 は半年）
usd_bp = {1: SENS[I_USD]["T3"] + SENS[I_USD]["T5"], 0.5: SENS[I_USD]["T4"]}
print("  規制の点ごと（ドル）: " + "、".join(f"{k}年 {v:+.4f}" for k, v in sorted(usd_bp.items())))


def rho_t(a, b):
    if a == b:
        return 1.0
    return max(math.exp(-0.03 * abs(a - b) / min(a, b)), 0.40)


def scen_rho(r, sc):
    if sc == "中":
        return r
    if sc == "高":
        return min(r * 1.25, 1.0)
    return max(2 * r - 1, 0.75 * r)


def bucket(ws, rho, sc):
    keys = list(ws)
    tot = 0.0
    for a in keys:
        for b in keys:
            r = 1.0 if a == b else scen_rho(rho(a, b), sc)
            tot += r * ws[a] * ws[b]
    return math.sqrt(max(tot, 0.0)), sum(ws.values())


def ws_girr(bp):
    """PV01（1bp あたり）から加重感応度。s = ΔV/0.0001、RW は %、√2 で割る"""
    return {k: (RW_GIRR[k] / 100 / SQ2) * (v / 1e-4) for k, v in bp.items()}


WS_J, WS_U = ws_girr(jpy_bp), ws_girr(usd_bp)
print("  加重感応度（円）: " + "、".join(f"{k}年 {v:+.1f}（RW {RW_GIRR[k] / SQ2:.3f}%）" for k, v in sorted(WS_J.items())))
print("  加重感応度（ドル）: " + "、".join(f"{k}年 {v:+.1f}" for k, v in sorted(WS_U.items())))
print(f"  相関の例（中のシナリオ）: 3年と5年 {rho_t(3, 5):.4f}、5年と10年 {rho_t(5, 10):.4f}、半年と10年 {rho_t(0.5, 10):.4f}")


def girr_delta(sc, verbose=False):
    kj, sj = bucket(WS_J, rho_t, sc)
    ku, su = bucket(WS_U, rho_t, sc)
    g = scen_rho(0.5, sc)
    tot = kj * kj + ku * ku + 2 * g * sj * su
    if tot < 0:   # 代わりの式（S_b を ±K_b に収める）
        sj2, su2 = max(min(sj, kj), -kj), max(min(su, ku), -ku)
        tot = kj * kj + ku * ku + 2 * g * sj2 * su2
    if verbose:
        print(f"  円のバケット: K {kj:.2f}（加重感応度の単純な合計 {sj:+.2f}）、ドルのバケット: K {ku:.2f}（合計 {su:+.2f}）、バケットの間の相関 {g:.2f}")
    return math.sqrt(max(tot, 0.0))


gd = girr_delta("中", True)
print(f"  金利のデルタの資本（中のシナリオ）: {gd:.2f}")
# 相関を無視したら（足しただけ）、打ち消しを認めない（絶対値の和）
print(f"  参考: 円の加重感応度の絶対値の和 {sum(abs(v) for v in WS_J.values()):.2f}、単純な合計 {sum(WS_J.values()):+.2f}")

# ---------------------------------------------------------------
print("  付録のコード用：円のバケットの K（シナリオごと）: " + "、".join(f"{sc} {bucket(WS_J, rho_t, sc)[0]:.2f}" for sc in ["低", "中", "高"]))

header("3. 標準的方式：為替のデルタ、ベガ、曲がり（カーブチャー）")
s_fx = sum(SENS[I_FX].values()) / 0.01          # 1%（0.01）動かしたときの変化 / 0.01
RW_FX = 0.15 / SQ2
ws_fx = RW_FX * s_fx
print(f"  為替の感応度 s = 1% あたり {sum(SENS[I_FX].values()):+.3f} / 0.01 = {s_fx:+.1f}、RW 15% / √2 = {RW_FX * 100:.2f}%、加重感応度 {ws_fx:+.2f}")
fx_delta = abs(ws_fx)
print(f"  為替のデルタの資本: {fx_delta:.2f}")
# ベガ：ベガ（1単位のボラティリティあたり）× ボラティリティ
vega_unit = SENS[I_VOL]["T5"] / 0.01
s_vega = vega_unit * ex6.SIGMA5
RW_V = min(0.55 * math.sqrt(40 / 10), 1.0)
ws_v = RW_V * s_vega
print(f"  T5 のベガ: 1ポイントあたり {SENS[I_VOL]['T5']:+.3f}、1単位あたり {vega_unit:+.1f}、x ボラティリティ {ex6.SIGMA5:.5f} = 感応度 {s_vega:+.2f}")
print(f"  ベガの RW = min(55% x √(40/10), 100%) = {RW_V:.0%}、加重感応度 {ws_v:+.2f}、ベガの資本 {abs(ws_v):.2f}")
fx_vega = abs(ws_v)
# 曲がり
m0 = ex6.M0


def v_t5(spot):
    return ex6.value("T5", ex6.Market(spot=spot))


v0 = v_t5(m0.spot)
s_fx5 = SENS[I_FX]["T5"] / 0.01
cvr_up = -(v_t5(m0.spot * 1.15) - v0 - 0.15 * s_fx5)
cvr_dn = -(v_t5(m0.spot * 0.85) - v0 + 0.15 * s_fx5)
print(f"  曲がり（T5、為替を ±15%）: 上げ {v_t5(m0.spot * 1.15) - v0:+.2f}（デルタの分 {0.15 * s_fx5:+.2f}）-> CVR+ {cvr_up:.2f}、"
      f"下げ {v_t5(m0.spot * 0.85) - v0:+.2f}（デルタの分 {-0.15 * s_fx5:+.2f}）-> CVR− {cvr_dn:.2f}")
fx_curv = max(cvr_up, cvr_dn, 0.0)
print(f"  曲がりの資本: {fx_curv:.2f}（大きい方）")
print("  T3、T4 は今の為替に対してまっすぐなので、曲がりは0")

header("4. 標準的方式の合計：3つの相関のシナリオ")
res = {}
for sc in ["低", "中", "高"]:
    g = girr_delta(sc)
    res[sc] = g + fx_delta + fx_vega + fx_curv
    print(f"  {sc}: 金利のデルタ {g:.2f} + 為替のデルタ {fx_delta:.2f} + ベガ {fx_vega:.2f} + 曲がり {fx_curv:.2f} = {res[sc]:.2f}")
sbm = max(res.values())
print(f"  感応度方式の資本（3つのうち最大）: {sbm:.2f}（{max(res, key=res.get)}のシナリオ）")
print("  デフォルト・リスク・チャージ（DRC）、残余リスクの上乗せ（RRAO）: 5取引には対象がない（0）")
print(f"  リスク・アセット（資本 x 12.5）: {sbm * 12.5:.1f}")
# デスクごと
print("  デスクごとに単独で測ると（中のシナリオ）:")
print(f"    円金利デスク: 金利のデルタのみ。T1、T2 の分だけで計算 ->", end=" ")
jpy_t12 = {}
for i, tau in enumerate(ex6.PILLARS):
    s = SENS[i]["T1"] + SENS[i]["T2"]
    for k, w in to_reg(tau).items():
        jpy_t12[k] = jpy_t12.get(k, 0.0) + s * w
k12, _ = bucket(ws_girr(jpy_t12), rho_t, "中")
print(f"{k12:.2f}")

# ---------------------------------------------------------------
header("5. 内部モデル方式：流動性ホライズンを入れた ES（荒れた1年で測る）")
OLD = ex6.OLDER
LH = [10] * 11 + [10, 10, 40]   # 円の金利 10日、為替 10日、ドルの金利 10日、為替のボラティリティ 40日
print("  流動性ホライズン: 円とドルの金利 10日、ドル円 10日、ドル円のボラティリティ 40日（MAR33.12）")


def es10(window, keep=None):
    """window の中の重なる10日の動きを今日の取引に当てた 97.5% の ES。keep は動かすファクター"""
    pls = []
    for e in range(window[0] + 9, window[-1] + 1):
        x = [sum(ex6.CHANGES[k][i] for k in range(e - 9, e + 1)) for i in range(NF)]
        if keep is not None:
            x = [v if i in keep else 0.0 for i, v in enumerate(x)]
        pls.append(ex6.pl(x))
    return ex6.es_loss(pls, 0.975), len(pls)


ALL = set(range(NF))
IR = set(range(11)) | {I_USD}
FXC = {I_FX, I_VOL}


def es_lh(window, cls):
    base, n = es10(window, cls)
    vol_in = cls & {I_VOL}
    e_vol = es10(window, vol_in)[0] if vol_in else 0.0
    # j=2（20日）と j=3（40日）で、ホライズン20日以上のファクター（ボラティリティ）だけを動かした ES を足す
    total = math.sqrt(base ** 2 + (e_vol * math.sqrt((20 - 10) / 10)) ** 2 + (e_vol * math.sqrt((40 - 20) / 10)) ** 2)
    return total, base, e_vol, n


for name, win in [("荒れた1年（古い方の250日）", OLD), ("直近の1年（参考）", ex6.RECENT)]:
    tot, base, ev, n = es_lh(win, ALL)
    print(f"  {name}: 10日の ES（全部のファクター）{base:.2f}、ボラティリティだけ {ev:.2f}、ホライズンを入れた ES {tot:.2f}（10日の動き {n} 個）")
ES_ALL = es_lh(OLD, ALL)[0]
ES_IR = es_lh(OLD, IR)[0]
ES_FX = es_lh(OLD, FXC)[0]
imcc = 0.5 * ES_ALL + 0.5 * (ES_IR + ES_FX)
print(f"  リスクの種類ごと（荒れた1年）: 金利 {ES_IR:.2f}、為替 {ES_FX:.2f}、種類ごとの合計 {ES_IR + ES_FX:.2f}")
print(f"  IMCC = 0.5 x {ES_ALL:.2f} + 0.5 x {ES_IR + ES_FX:.2f} = {imcc:.2f}")
ima = 1.5 * imcc
print(f"  資本 = 掛け目 1.5 x IMCC = {ima:.2f}（60日の平均、NMRF、DRC は入れない）")
print(f"  標準的方式 {sbm:.2f} に対し、内部モデル方式 {ima:.2f}（比 {ima / sbm:.2f}）")
# ⑥・⑦との比べ
print(f"  参考：⑥の1日・99% の VaR {ex6.VAR99:.2f}、ストレス VaR {ex6.quantile_loss([ex6.HS[k] for k in OLD], 0.99, '3番目'):.2f}")

# ---------------------------------------------------------------
header("6. 損益要因分析テスト（PLA）：デスクごと、直近250日")


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return c / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


def ks(a, b):
    pts = sorted(set(a) | set(b))
    n, m = len(a), len(b)
    sa, sb = sorted(a), sorted(b)
    d, i, j = 0.0, 0, 0
    for p in pts:
        while i < n and sa[i] <= p:
            i += 1
        while j < m and sb[j] <= p:
            j += 1
        d = max(d, abs(i / n - j / m))
    return d


def zone(r, k):
    if r > 0.80 and k < 0.09:
        return "緑"
    if r < 0.70 or k > 0.12:
        return "赤"
    return "黄"


REC = ex6.RECENT


def hpl(k, ts):
    t = ex6.pl_by_trade(ex6.CHANGES[k])
    return sum(t[x] for x in ts)


def rtpl_sens(k, ts, use_vol=True, use_gamma=False):
    x = ex6.CHANGES[k]
    tot = 0.0
    for i in range(NF):
        if i == I_VOL and not use_vol:
            continue
        unit = x[i] / 0.01 if i == I_FX else x[i]
        tot += sum(SENS[i][t] for t in ts) * unit
    return tot


print("  HPL（仮の損益）は、前日の取引に今日の市場の動きを当てて計算し直した損益（⑦の仮の損益と同じ）")
print("  RTPL（リスクのモデルの損益）は、リスクのモデルが使うファクターと計算の仕方で出した損益")
for desk, ts in DESKS.items():
    h = [hpl(k, ts) for k in REC]
    for name, f in [("感応度を掛けて出す（デルタとベガ）", lambda k: rtpl_sens(k, ts)),
                    ("感応度を掛けて出し、ボラティリティのファクターを持たない", lambda k: rtpl_sens(k, ts, use_vol=False))]:
        if desk == "円金利デスク" and "ボラティリティ" in name:
            continue
        r = [f(k) for k in REC]
        sp, kv = spearman(h, r), ks(h, r)
        print(f"  {desk}・{name}: スピアマンの順位相関 {sp:.3f}、KS 統計量 {kv:.3f} -> {zone(sp, kv)}")
print("  閾値（MAR32.42）: 緑 = 相関 0.80 より大かつ KS 0.09 未満、赤 = 相関 0.70 未満または KS 0.12 より大、そのほかは黄")
# 例：為替デスクでボラティリティがない場合の、ずれの大きい日
ts = DESKS["為替デスク"]
diffs = sorted(REC, key=lambda k: -abs(hpl(k, ts) - rtpl_sens(k, ts, use_vol=False)))[:3]
print("  ボラティリティを持たないモデルで、HPL とのずれが大きい日: " + "、".join(
    f"{ex6.DATES[k + 1]}（HPL {hpl(k, ts):+.2f}、RTPL {rtpl_sens(k, ts, use_vol=False):+.2f}、ボラ {ex6.CHANGES[k][I_VOL]:+.2f}pt）" for k in diffs))

# ---------------------------------------------------------------
header("7. デスクごとのバックテスト（直近250日、各日の VaR はその前の250日から）")
for desk, ts in DESKS.items():
    pls_all = [hpl(k, ts) for k in range(ex6.ND)]
    e99 = e975 = 0
    for k in REC:
        w = sorted(pls_all[k - 250:k])
        if pls_all[k] < w[2]:
            e99 += 1
        if pls_all[k] < w[6]:
            e975 += 1
    print(f"  {desk}: 99% の超過 {e99} 日、97.5% の超過 {e975} 日（内部モデルを使えなくなるのは、99% で12日、97.5% で30日を超えたとき）")
