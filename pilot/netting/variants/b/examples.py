"""
第X章「ネッティングと担保は、エクスポージャ・規制資本・与信枠にどう効くか」の数値例。

根拠：Basel Framework CRE52（2023-01-01 適用版）、LEV30（同）。
抽出テキストでは数式が欠けているため、式の形は著者の知識で補っている（claims.md 参照）。
  EAD           = alpha * (RC + PFE)                                   CRE52.1
  RC (担保なし) = max(V - C, 0)                                         CRE52.10
  RC (担保あり) = max(V - C, TH + MTA - NICA, 0)                         CRE52.18
  PFE           = multiplier * AddOn_aggregate                          CRE52.20
  multiplier    = min(1, F + (1-F) * exp((V-C) / (2 (1-F) AddOn)))      CRE52.23, F = 5%
  SD            = (exp(-0.05 S) - exp(-0.05 E)) / 0.05                 CRE52.34
  MF (担保なし) = sqrt(min(M, 1年) / 1年), M の下限 10営業日             CRE52.48
  MF (担保あり) = 1.5 * sqrt(MPOR / 1年)                                CRE52.52
  金利ヘッジング・セット：
     EN = sqrt(D1^2 + D2^2 + D3^2 + 1.4 D1 D2 + 1.4 D2 D3 + 0.6 D1 D3)  CRE52.57, WP26 p.8
  為替ヘッジング・セット：|sum D| * 4%                                  CRE52.59
  レバレッジ比率：RC = max(V - CVMr + CVMp, 0)、乗数 = 1               LEV30.16, LEV30.22

単位：百万円。自国通貨は円とする。
"""
import math

ALPHA = 1.4
FLOOR = 0.05
SF_IR = 0.005
SF_FX = 0.04
DAYS_PER_YEAR = 250


def supervisory_duration(S, E):
    return (math.exp(-0.05 * S) - math.exp(-0.05 * E)) / 0.05


def mf_unmargined(M):
    M = max(M, 10 / DAYS_PER_YEAR)
    return math.sqrt(min(M, 1.0) / 1.0)


def mf_margined(mpor_days):
    return 1.5 * math.sqrt(mpor_days / DAYS_PER_YEAR)


def multiplier(V, C, addon):
    if addon == 0:
        return 1.0
    return min(1.0, FLOOR + (1 - FLOOR) * math.exp((V - C) / (2 * (1 - FLOOR) * addon)))


# ---------------------------------------------------------------------------
# 取引（同じ取引相手 X 社。全取引が1つの基本契約書の下にあると仮定）
#   asset: IR / FX
#   delta: +1 = 主要リスク要因が上がると価値が上がる（CRE52.39）
#     円金利スワップの固定受け → 金利上昇で価値が下がる → -1
#     円金利スワップの固定払い → +1
#     ドル買い円売りの為替予約 → ドル円上昇で価値が上がる → +1
# ---------------------------------------------------------------------------
TRADES = [
    dict(id="T1", desc="円金利スワップ 固定受け 4年", asset="IR", ccy="JPY",
         notional=10_000, S=0.0, E=4.0, M=4.0, delta=-1, V=+120),
    dict(id="T2", desc="円金利スワップ 固定払い 7年", asset="IR", ccy="JPY",
         notional=6_000, S=0.0, E=7.0, M=7.0, delta=+1, V=-90),
    dict(id="T3", desc="ドル買い円売り 為替予約 6か月", asset="FX", pair="USDJPY",
         notional=5_000, M=0.5, delta=+1, V=+40),
    dict(id="T4", desc="ドル売り円買い 為替予約 9か月", asset="FX", pair="USDJPY",
         notional=3_000, M=0.75, delta=-1, V=-20),
]


def adjusted_notional(t):
    if t["asset"] == "IR":
        return t["notional"] * supervisory_duration(t["S"], t["E"])
    return t["notional"]  # FX: 外貨建て脚の円換算額（CRE52.35）


def effective_notional(t, margined, mpor_days=10):
    mf = mf_margined(mpor_days) if margined else mf_unmargined(t["M"])
    return adjusted_notional(t) * t["delta"] * mf


def ir_bucket(E):
    if E <= 1:
        return 1
    if E <= 5:
        return 2
    return 3


def addon_aggregate(trades, margined, mpor_days=10, verbose=False):
    """ネッティングセット全体のアドオン（CRE52.25 以下）。"""
    # 金利：通貨ごとのヘッジング・セット、その中で満期バケット
    ir_hs = {}
    fx_hs = {}
    for t in trades:
        D = effective_notional(t, margined, mpor_days)
        if t["asset"] == "IR":
            b = ir_hs.setdefault(t["ccy"], {1: 0.0, 2: 0.0, 3: 0.0})
            b[ir_bucket(t["E"])] += D
        else:
            fx_hs[t["pair"]] = fx_hs.get(t["pair"], 0.0) + D
    addon_ir = 0.0
    for ccy, b in ir_hs.items():
        D1, D2, D3 = b[1], b[2], b[3]
        en = math.sqrt(D1**2 + D2**2 + D3**2 + 1.4 * D1 * D2 + 1.4 * D2 * D3 + 0.6 * D1 * D3)
        a = en * SF_IR
        addon_ir += a
        if verbose:
            print(f"    IR {ccy}: D_B1={D1:,.0f} D_B2={D2:,.0f} D_B3={D3:,.0f} EN={en:,.0f} AddOn={a:,.1f}")
    addon_fx = 0.0
    for pair, d in fx_hs.items():
        a = abs(d) * SF_FX
        addon_fx += a
        if verbose:
            print(f"    FX {pair}: EN={d:,.1f} AddOn={a:,.1f}")
    return addon_ir + addon_fx


def sa_ccr_ead(trades, margined=False, C=0.0, TH=0.0, MTA=0.0, NICA=0.0,
               mpor_days=10, verbose=False):
    V = sum(t["V"] for t in trades)
    addon = addon_aggregate(trades, margined, mpor_days, verbose)
    if margined:
        rc = max(V - C, TH + MTA - NICA, 0.0)
    else:
        rc = max(V - C, 0.0)
    m = multiplier(V, C, addon)
    pfe = m * addon
    ead = ALPHA * (rc + pfe)
    return dict(V=V, C=C, RC=rc, AddOn=addon, mult=m, PFE=pfe, EAD=ead)


def sa_ccr_ead_margined_with_cap(trades, C, TH, MTA, NICA, mpor_days=10, verbose=False):
    """CRE52.2：担保ありの EAD は、同じネッティングセットを担保なしとして計算した EAD で頭打ち。
    担保なしとしての計算で C に何を含めるかは本文に明記がない。ここでは、
    現に保有している担保（現金なのでヘッジなし）をそのまま C に含める解釈をとる。"""
    m = sa_ccr_ead(trades, True, C, TH, MTA, NICA, mpor_days, verbose)
    u = sa_ccr_ead(trades, False, C, 0, 0, 0, mpor_days)
    u_noC = sa_ccr_ead(trades, False, 0.0, 0, 0, 0, mpor_days)
    return m, u, u_noC, min(m["EAD"], u["EAD"])


def lev_ead(trades, margined=False, cvm_received=0.0, cvm_posted=0.0, mpor_days=10):
    """LEV30.16：RC = max(V - CVMr + CVMp, 0)、PFE は乗数 1、担保ありは担保ありの MF を使ってよい。"""
    V = sum(t["V"] for t in trades)
    addon = addon_aggregate(trades, margined, mpor_days)
    rc = max(V - cvm_received + cvm_posted, 0.0)
    pfe = addon  # multiplier fixed at one
    return dict(V=V, RC=rc, PFE=pfe, EAD=ALPHA * (rc + pfe))


def fmt(r):
    return (f"V={r['V']:7.1f}  RC={r['RC']:7.1f}  PFE={r['PFE']:7.1f}  "
            f"EAD={r['EAD']:8.1f}" + (f"  AddOn={r['AddOn']:6.1f} 乗数={r['mult']:.3f}" if 'mult' in r else ""))


def main():
    print("=== 取引と監督上の量 ===")
    for t in TRADES:
        d = adjusted_notional(t)
        mfu = mf_unmargined(t["M"])
        print(f"{t['id']} {t['desc']:<24} 想定元本={t['notional']:>6,}  V={t['V']:+5}  "
              f"調整後想定元本 d={d:,.1f}  delta={t['delta']:+d}  MF(担保なし)={mfu:.4f}  "
              f"D(担保なし)={effective_notional(t, False):,.1f}")
    print(f"MF(担保あり, MPOR=10営業日) = {mf_margined(10):.4f}")
    print(f"参考：残存10営業日以下の取引の MF(担保なし) = {mf_unmargined(5/250):.4f}"
          f"  / MF(担保あり, MPOR=10) = {mf_margined(10):.4f}"
          f"  / MF(担保あり, MPOR=20) = {mf_margined(20):.4f}")
    for t in TRADES:
        if t["asset"] == "IR":
            print(f"  {t['id']} SD={supervisory_duration(t['S'], t['E']):.4f}  バケット={ir_bucket(t['E'])}")

    # ---------------- ケースA：ネッティングなし ----------------
    print("\n=== ケースA：ネッティングなし（各取引が単独のネッティングセット, CRE52.1）===")
    total_a = 0.0
    total_a_lev = 0.0
    for t in TRADES:
        r = sa_ccr_ead([t])
        l = lev_ead([t])
        total_a += r["EAD"]
        total_a_lev += l["EAD"]
        print(f"  {t['id']}: {fmt(r)}   | LR: RC={l['RC']:.1f} PFE={l['PFE']:.1f} EAD={l['EAD']:.1f}")
    print(f"  合計 EAD（SA-CCR） = {total_a:,.1f}")
    print(f"  合計（レバレッジ比率） = {total_a_lev:,.1f}")

    # ---------------- ケースB：ネッティングあり、担保なし ----------------
    print("\n=== ケースB：ネッティングあり・担保なし ===")
    rb = sa_ccr_ead(TRADES, verbose=True)
    print("  " + fmt(rb))
    lb = lev_ead(TRADES)
    print(f"  LR: RC={lb['RC']:.1f} PFE={lb['PFE']:.1f} EAD={lb['EAD']:.1f}")
    print(f"  ネッティングなしに対する比率 = {rb['EAD']/total_a:.3f}")
    gross_addon = sum(addon_aggregate([t], False) for t in TRADES)
    print(f"  アドオンの単純合計（ネッティングなし）= {gross_addon:,.1f}  → ネッティング後 {rb['AddOn']:,.1f}")
    ir_gross = sum(addon_aggregate([t], False) for t in TRADES if t['asset'] == 'IR')
    fx_gross = sum(addon_aggregate([t], False) for t in TRADES if t['asset'] == 'FX')
    ir_net = addon_aggregate([t for t in TRADES if t['asset'] == 'IR'], False)
    fx_net = addon_aggregate([t for t in TRADES if t['asset'] == 'FX'], False)
    print(f"    金利：単純合計 {ir_gross:,.1f} → ネッティング後 {ir_net:,.1f}")
    print(f"    為替：単純合計 {fx_gross:,.1f} → ネッティング後 {fx_net:,.1f}")
    # 参考：同じ2本の金利スワップが同じ満期バケットにあったら（相関100%）
    D1 = effective_notional(TRADES[0], False)
    D2 = effective_notional(TRADES[1], False)
    print(f"    参考：金利2本が同じバケットなら AddOn = {abs(D1 + D2) * SF_IR:,.1f}")
    # 参考：ネッティングありで、担保なしの独立担保（NICA）を受けている場合の RC（ケースBの延長）
    gross_positive = sum(max(t['V'], 0) for t in TRADES)
    print(f"  正の時価の合計（ネッティングなしの RC 合計）= {gross_positive:.1f}、ネット時価 = {rb['V']:.1f}")

    # ---------------- ケースC：担保あり（日次VM、TH=0, MTA=10, 現金VM=50受領） ----------------
    print("\n=== ケースC：ネッティングあり・担保あり（日次VM, TH=0, MTA=10, 現金VM 50 受領, MPOR 10日）===")
    mc, uc, uc0, ead_c = sa_ccr_ead_margined_with_cap(TRADES, C=50, TH=0, MTA=10, NICA=0, verbose=True)
    print("  担保あり計算  : " + fmt(mc))
    print("  担保なし計算  : " + fmt(uc) + "  (C に VM を含める解釈)")
    print("  担保なし計算  : " + fmt(uc0) + "  (C を含めない場合)")
    print(f"  採用 EAD = min = {ead_c:,.1f}")
    lc = lev_ead(TRADES, margined=True, cvm_received=50)
    print(f"  LR: RC={lc['RC']:.1f} PFE={lc['PFE']:.1f} EAD={lc['EAD']:.1f}")

    # ---------------- ケースD：担保あり＋当初証拠金（分別管理, NICA=100） ----------------
    print("\n=== ケースD：ケースC に加えて当初証拠金 100 を受領（NICA=100）===")
    md, ud, ud0, ead_d = sa_ccr_ead_margined_with_cap(TRADES, C=150, TH=0, MTA=10, NICA=100)
    print("  担保あり計算  : " + fmt(md))
    print("  担保なし計算  : " + fmt(ud))
    print(f"  採用 EAD = {ead_d:,.1f}")
    ld = lev_ead(TRADES, margined=True, cvm_received=50)
    print(f"  LR（当初証拠金は控除できない）: RC={ld['RC']:.1f} PFE={ld['PFE']:.1f} EAD={ld['EAD']:.1f}")

    # ---------------- ケースE：大きな閾値（TH=1000）→ 頭打ちが効く ----------------
    print("\n=== ケースE：担保契約はあるが閾値 TH=1000（VM は未受領, MTA=10）===")
    me, ue, ue0, ead_e = sa_ccr_ead_margined_with_cap(TRADES, C=0, TH=1000, MTA=10, NICA=0)
    print("  担保あり計算  : " + fmt(me))
    print("  担保なし計算  : " + fmt(ue))
    print(f"  採用 EAD = min = {ead_e:,.1f}")
    le = lev_ead(TRADES, margined=True, cvm_received=0)
    print(f"  LR: RC={le['RC']:.1f} PFE={le['PFE']:.1f} EAD={le['EAD']:.1f}")
    # 閾値をいくらにすると頭打ちが効き始めるか
    pfe_m = me["PFE"]
    th_star = ue["EAD"] / ALPHA - pfe_m - 10
    print(f"  頭打ちが効き始める閾値（MTA=10, V-C<=TH+MTA の範囲）≈ {th_star:,.1f}")

    # ---------------- 一覧 ----------------
    print("\n=== 一覧（EAD, 百万円）===")
    rows = [
        ("A ネッティングなし", total_a, total_a_lev),
        ("B ネッティングあり・担保なし", rb["EAD"], lb["EAD"]),
        ("C 日次VM（TH=0, MTA=10）", ead_c, lc["EAD"]),
        ("D C＋当初証拠金100", ead_d, ld["EAD"]),
        ("E 閾値1000の担保契約", ead_e, le["EAD"]),
    ]
    for name, e, l in rows:
        print(f"  {name:<28} SA-CCR={e:8.1f}   LR={l:8.1f}   LR/SA-CCR={l/e:5.2f}")

    # 乗数の形（WP26 p.12-13）
    print("\n=== 乗数の値（(V-C)/AddOn ごと）===")
    for y in [0, -0.5, -1, -2, -3, -5]:
        print(f"  (V-C)/AddOn={y:5.1f}  乗数={multiplier(y, 0, 1):.3f}")


if __name__ == "__main__":
    main()
