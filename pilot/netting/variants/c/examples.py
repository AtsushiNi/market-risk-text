"""
章「ネッティングと担保は、エクスポージャ・規制資本・与信枠にどう効くか」の数値例。

基準：Basel Framework CRE52（SA-CCR、2023-01-01適用版）と LEV30（同）。
単位：百万円。銀行の報告通貨（domestic currency）は円とする。

仮想のネッティングセット（相手方1社、1つの基本契約書）：
  T1 円金利スワップ 固定受け 想定元本10,000 残存7年  時価 +250
  T2 円金利スワップ 固定払い 想定元本 8,000 残存3年  時価 -180
  T3 USD/JPY為替予約 USD買い 円換算想定元本5,000 残存1年   時価  +90
  T4 USD/JPY為替予約 USD売り 円換算想定元本3,000 残存0.5年 時価  -40
すべて開始済み（S=0）。オプションではない（デルタは±1）。

CRE52の式（抽出テキストでは式が画像で欠けているため、標準の式を使う）：
  EAD = alpha * (RC + PFE), alpha = 1.4                       (CRE52.1)
  担保なし RC = max(V - C, 0)                                  (CRE52.10)
  担保あり RC = max(V - C, TH + MTA - NICA, 0)                 (CRE52.18)
  PFE = multiplier * AddOn_aggregate                           (CRE52.20)
  multiplier = min(1, F + (1-F) * exp((V-C) / (2(1-F) AddOn))), F=5%  (CRE52.23)
  SD = (exp(-0.05 S) - exp(-0.05 E)) / 0.05                    (CRE52.34)
  担保なし MF = sqrt(min(M,1)/1)                                (CRE52.48)
  担保あり MF = 1.5 * sqrt(MPOR/1)                              (CRE52.52)
  金利：通貨ごとのヘッジング・セット、満期バケット間の集計式    (CRE52.57)
  為替：通貨ペアごとのヘッジング・セット、完全相殺             (CRE52.59)
  SF：金利0.5%、為替4%                                          (CRE52.72)
LEV30.16：RC = max(V - CVMr + CVMp, 0)、PFEの乗数は1、
          担保ありの取引には担保ありのMFを使ってよい。
"""
import math

ALPHA = 1.4
FLOOR = 0.05
SF_IR = 0.005
SF_FX = 0.04
DAYS = 250  # CRE52.49, 52.53 の慣行（1年=250営業日）

TRADES = [
    # id, class, hedging set, notional, M(years), delta, MTM
    dict(id="T1", cls="IR", hs="JPY", notional=10_000, M=7.0, delta=-1, V=250.0),
    dict(id="T2", cls="IR", hs="JPY", notional=8_000, M=3.0, delta=+1, V=-180.0),
    dict(id="T3", cls="FX", hs="USDJPY", notional=5_000, M=1.0, delta=+1, V=90.0),
    dict(id="T4", cls="FX", hs="USDJPY", notional=3_000, M=0.5, delta=-1, V=-40.0),
]


def supervisory_duration(S, E):
    return (math.exp(-0.05 * S) - math.exp(-0.05 * E)) / 0.05


def mf_unmargined(M):
    M = max(M, 10 / DAYS)  # 10営業日の下限
    return math.sqrt(min(M, 1.0) / 1.0)


def mf_margined(mpor_days):
    return 1.5 * math.sqrt(mpor_days / DAYS)


def adjusted_notional(t):
    if t["cls"] == "IR":
        return t["notional"] * supervisory_duration(0.0, t["M"])
    return t["notional"]  # FX：外貨建て脚の円換算額


def ir_bucket(E):
    if E < 1:
        return 1
    if E <= 5:
        return 2
    return 3


def addon_aggregate(trades, margined=False, mpor_days=10, detail=False):
    """CRE52.57 / 52.59 に従い、ヘッジング・セットごとにアドオンを出して合計する。"""
    ir_sets, fx_sets = {}, {}
    rows = []
    for t in trades:
        d = adjusted_notional(t)
        mf = mf_margined(mpor_days) if margined else mf_unmargined(t["M"])
        D = d * mf * t["delta"]
        rows.append((t["id"], d, mf, D))
        if t["cls"] == "IR":
            # CRE52.57 Step 3 は終了日 E でバケットを決める。全取引が開始済み（S=0）の
            # スワップなので E = M として残存期間 M を使う（簡略化）。
            b = ir_bucket(t["M"])
            ir_sets.setdefault(t["hs"], {1: 0.0, 2: 0.0, 3: 0.0})[b] += D
        else:
            fx_sets[t["hs"]] = fx_sets.get(t["hs"], 0.0) + D
    addon_ir = 0.0
    hs_out = {}
    for hs, b in ir_sets.items():
        d1, d2, d3 = b[1], b[2], b[3]
        en = math.sqrt(d1**2 + d2**2 + d3**2 + 1.4 * d1 * d2 + 1.4 * d2 * d3 + 0.6 * d1 * d3)
        hs_out["IR-" + hs] = (en, SF_IR * en)
        addon_ir += SF_IR * en
    addon_fx = 0.0
    for hs, en in fx_sets.items():
        hs_out["FX-" + hs] = (en, SF_FX * abs(en))
        addon_fx += SF_FX * abs(en)
    if detail:
        return addon_ir + addon_fx, rows, hs_out
    return addon_ir + addon_fx


def multiplier(V, C, addon):
    if addon == 0:
        return 1.0
    return min(1.0, FLOOR + (1 - FLOOR) * math.exp((V - C) / (2 * (1 - FLOOR) * addon)))


def ead_unmargined(trades, C=0.0):
    V = sum(t["V"] for t in trades)
    addon = addon_aggregate(trades)
    rc = max(V - C, 0.0)
    m = multiplier(V, C, addon)
    pfe = m * addon
    return dict(V=V, C=C, RC=rc, AddOn=addon, mult=m, PFE=pfe, EAD=ALPHA * (rc + pfe))


def ead_margined(trades, C, TH, MTA, NICA, mpor_days=10):
    """C は VM と NICA を合わせた、ヘアカット後の正味担保（CRE52.18）。"""
    V = sum(t["V"] for t in trades)
    addon = addon_aggregate(trades, margined=True, mpor_days=mpor_days)
    rc = max(V - C, TH + MTA - NICA, 0.0)
    m = multiplier(V, C, addon)
    pfe = m * addon
    ead_raw = ALPHA * (rc + pfe)
    # CRE52.2：担保ありのEADは、同じネッティングセットを担保なしで計算したEADが上限
    # （担保なしの計算でも、保有する担保は C として RC と乗数に反映させる、という解釈で計算）
    # 簡略化：CRE52.5 では非現金担保のヘアカット期間は担保なしなら1年、担保ありならMPORだが、
    # ここでは上限計算でも担保ありと同じ C（同じ仮定ヘアカット）を使う。3c では上限が効かない
    # ので結果には影響しない。
    cap = ead_unmargined(trades, C=C)["EAD"]
    return dict(V=V, C=C, RC=rc, AddOn=addon, mult=m, PFE=pfe,
                EAD_raw=ead_raw, EAD_cap=cap, EAD=min(ead_raw, cap))


def lev_exposure(trades, cvm_received=0.0, cvm_posted=0.0, margined=False, mpor_days=10):
    """LEV30.16：RC は適格な現金VMだけで減らせる。乗数は1に固定。"""
    V = sum(t["V"] for t in trades)
    rc = max(V - cvm_received + cvm_posted, 0.0)
    addon = addon_aggregate(trades, margined=margined, mpor_days=mpor_days)
    return dict(V=V, RC=rc, PFE=addon, EAD=ALPHA * (rc + addon))


def fmt(x):
    return f"{x:,.1f}"


def main():
    print("=" * 70)
    print("0. 取引ごとの入力値（調整想定元本 d、満期係数 MF、実効想定元本 D）")
    _, rows, hs = addon_aggregate(TRADES, detail=True)
    for tid, d, mf, D in rows:
        print(f"  {tid}: d={fmt(d)}  MF(担保なし)={mf:.4f}  D={fmt(D)}")
    print("  SD(7年)=%.4f  SD(3年)=%.4f" % (supervisory_duration(0, 7), supervisory_duration(0, 3)))
    for k, (en, a) in hs.items():
        print(f"  ヘッジング・セット {k}: 実効想定元本={fmt(en)}  アドオン={fmt(a)}")

    print("=" * 70)
    print("1. ネッティングなし（各取引が別々のネッティングセット：CRE52.1, CRE50.15）")
    tot = dict(RC=0.0, PFE=0.0, EAD=0.0, AddOn=0.0)
    for t in TRADES:
        r = ead_unmargined([t])
        print(f"  {t['id']}: V={fmt(r['V'])} RC={fmt(r['RC'])} AddOn={fmt(r['AddOn'])} "
              f"乗数={r['mult']:.3f} PFE={fmt(r['PFE'])} EAD={fmt(r['EAD'])}")
        for k in tot:
            tot[k] += r[k]
    print(f"  合計: RC={fmt(tot['RC'])} AddOn={fmt(tot['AddOn'])} PFE={fmt(tot['PFE'])} EAD={fmt(tot['EAD'])}")
    no_net = tot

    print("=" * 70)
    print("2. ネッティングあり・担保なし（1つのネッティングセット）")
    net = ead_unmargined(TRADES)
    print(f"  V={fmt(net['V'])} RC={fmt(net['RC'])} AddOn={fmt(net['AddOn'])} "
          f"乗数={net['mult']:.3f} PFE={fmt(net['PFE'])} EAD={fmt(net['EAD'])}")
    print(f"  ネッティングなしに対する比率: {net['EAD'] / no_net['EAD']:.1%}")

    print("=" * 70)
    print("2b. 参考：同じ4取引でヘッジング・セットの相殺がない場合のアドオン合計")
    print(f"  {fmt(no_net['AddOn'])}（= 取引ごとのアドオンの単純合計）")

    print("=" * 70)
    print("3. ネッティングあり・担保あり（日次VM、MPOR10営業日、MTA=10）")
    mf_m = mf_margined(10)
    print(f"  担保ありのMF = 1.5*sqrt(10/250) = {mf_m:.4f}")
    V = net["V"]
    cases = {}
    # 3a: TH=0、現金VMを V 全額受領
    cases["3a TH=0, 現金VM=120"] = ead_margined(TRADES, C=120.0, TH=0, MTA=10, NICA=0)
    # 3b: 3a に加えて、相手方から当初証拠金（現金）200を受領
    cases["3b TH=0, 現金VM=120, IM(現金)=200"] = ead_margined(TRADES, C=320.0, TH=0, MTA=10, NICA=200)
    # 3c: VMを国債で受領（ヘアカット2%は説明用の仮定）
    cases["3c TH=0, 国債VM=120(仮定ヘアカット2%)"] = ead_margined(TRADES, C=120.0 * 0.98, TH=0, MTA=10, NICA=0)
    # 3d: 高い閾値 TH=500（V=120 < TH なので VM は授受されない）
    cases["3d TH=500, VMなし"] = ead_margined(TRADES, C=0.0, TH=500, MTA=10, NICA=0)
    for k, r in cases.items():
        print(f"  [{k}] RC={fmt(r['RC'])} AddOn={fmt(r['AddOn'])} 乗数={r['mult']:.3f} "
              f"PFE={fmt(r['PFE'])} 上限前EAD={fmt(r['EAD_raw'])} 上限(担保なし)={fmt(r['EAD_cap'])} "
              f"EAD={fmt(r['EAD'])}")

    print("=" * 70)
    print("4. 閾値THを変えたときの担保ありEADと上限（VM = max(V-TH,0)、MTA=10、NICA=0）")
    for TH in [0, 50, 100, 150, 200, 300, 500]:
        vm = max(V - TH, 0.0)
        r = ead_margined(TRADES, C=vm, TH=TH, MTA=10, NICA=0)
        bind = "上限が効く" if r["EAD_raw"] > r["EAD_cap"] else ""
        print(f"  TH={TH:>3}: VM={fmt(vm):>6} RC={fmt(r['RC']):>6} 上限前EAD={fmt(r['EAD_raw']):>6} "
              f"上限={fmt(r['EAD_cap']):>6} EAD={fmt(r['EAD']):>6} {bind}")
    # 上限が効き始める TH（VM=0 の領域で解く）
    unm = ead_unmargined(TRADES)["EAD"]
    addon_m = addon_aggregate(TRADES, margined=True)
    th_star = unm / ALPHA - addon_m - 10
    print(f"  VMが授受されない領域で上限が効き始める TH = {fmt(th_star)}")

    print("=" * 70)
    print("5. MPORの下限が20営業日になる場合（5,000件超や担保紛争：CRE52.51）")
    r20 = ead_margined(TRADES, C=120.0, TH=0, MTA=10, NICA=0, mpor_days=20)
    print(f"  MF={mf_margined(20):.4f} AddOn={fmt(r20['AddOn'])} EAD={fmt(r20['EAD'])}")

    print("=" * 70)
    print("6. レバレッジ比率のエクスポージャ（LEV30.16）と自己資本比率のEADの比較")
    lev = {}
    lev["ネッティングなし"] = sum(lev_exposure([t])["EAD"] for t in TRADES)
    lev["ネッティングあり・担保なし"] = lev_exposure(TRADES)["EAD"]
    lev["3a 現金VM120"] = lev_exposure(TRADES, cvm_received=120.0, margined=True)["EAD"]
    lev["3b 現金VM120+IM200"] = lev_exposure(TRADES, cvm_received=120.0, margined=True)["EAD"]
    lev["3c 国債VM120"] = lev_exposure(TRADES, cvm_received=0.0, margined=True)["EAD"]
    # 3d：VMは実際には授受されていないが、担保契約があるので LEV30.16 の文言上、
    # 担保ありのMFを使えるという読み方で計算する。
    lev["3d TH500 VMなし"] = lev_exposure(TRADES, cvm_received=0.0, margined=True)["EAD"]
    cap = {
        "ネッティングなし": no_net["EAD"],
        "ネッティングあり・担保なし": net["EAD"],
        "3a 現金VM120": cases["3a TH=0, 現金VM=120"]["EAD"],
        "3b 現金VM120+IM200": cases["3b TH=0, 現金VM=120, IM(現金)=200"]["EAD"],
        "3c 国債VM120": cases["3c TH=0, 国債VM=120(仮定ヘアカット2%)"]["EAD"],
        "3d TH500 VMなし": cases["3d TH=500, VMなし"]["EAD"],
    }
    for k in cap:
        print(f"  {k:<22} 自己資本比率EAD={fmt(cap[k]):>8}  レバレッジ比率={fmt(lev[k]):>8}")
    # LEV のネッティングなし：取引ごとの内訳
    for t in TRADES:
        r = lev_exposure([t])
        print(f"    LEV {t['id']}: RC={fmt(r['RC'])} PFE(乗数1)={fmt(r['PFE'])} 額={fmt(r['EAD'])}")
    l3 = lev_exposure(TRADES, cvm_received=120.0, margined=True)
    print(f"  LEV 3a 内訳: RC={fmt(l3['RC'])} PFE={fmt(l3['PFE'])}")

    print("=" * 70)
    print("7. 与信枠の目安になる『現在のエクスポージャ』の比較（規制値ではない）")
    gross = sum(max(t["V"], 0) for t in TRADES)
    print(f"  正の時価の単純合計（ネッティングなし）= {fmt(gross)}")
    print(f"  ネット時価 max(V,0) = {fmt(max(V, 0))}")
    print(f"  ネット時価 - 現金VM120 = {fmt(max(V - 120, 0))}")


if __name__ == "__main__":
    main()
