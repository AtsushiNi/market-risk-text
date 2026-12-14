"""
ネッティング章・理解度テストの計算問題の検算スクリプト。

使う式（CRE52 の txt では数式が抽出で消えているため、式の形は
BCBS WP26 の式番号で示し、CRE52 の本文の文章で裏付けを取る）:

  EAD       = alpha * (RC + PFE), alpha = 1.4          WP26 式(1) / CRE52.1
  RC(担保なし) = max(V - C, 0)                          WP26 式(2) / CRE52.10
  RC(担保あり) = max(V - C, TH + MTA - NICA, 0)          WP26 式(6) / CRE52.18-19
  PFE       = multiplier * AddOn_aggregate              WP26 式(7) / CRE52.20
  multiplier = min(1, F + (1-F) * exp((V-C) / (2(1-F) AddOn))), F = 5%
                                                        WP26 式(40) / CRE52.22-23
  MF(担保なし) = sqrt(min(M, 1年) / 1年), M の下限は10営業日  WP26 式(16) / CRE52.48-49
  MF(担保あり) = 1.5 * sqrt(MPOR / 1年), 1年 = 250営業日     WP26 式(20) / CRE52.52-53
  金利の監督上のファクター SF = 0.5%                         CRE52.57 Step 6
  担保ありの EAD は、担保なしで計算した EAD を上限とする          CRE52.2
  レバレッジ比率: RC = max(V - CVMr + CVMp, 0), multiplier は 1 で固定
                                                        LEV30.16, LEV30.22, LEV30.25
"""
import math

ALPHA = 1.4
FLOOR = 0.05
DAYS = 250


def rc_unmargined(V, C):
    return max(V - C, 0.0)


def rc_margined(V, C, TH, MTA, NICA):
    return max(V - C, TH + MTA - NICA, 0.0)


def multiplier(V, C, addon):
    return min(1.0, FLOOR + (1 - FLOOR) * math.exp((V - C) / (2 * (1 - FLOOR) * addon)))


def ead(rc, pfe):
    return ALPHA * (rc + pfe)


def mf_unmargined(M_years):
    M = max(M_years, 10 / DAYS)
    return math.sqrt(min(M, 1.0) / 1.0)


def mf_margined(mpor_days):
    return 1.5 * math.sqrt(mpor_days / DAYS)


results = {}

# ---------------- Q3: 担保なしネッティングセットの RC と EAD ----------------
mtms = [12.0, -7.0, 3.0]
results["Q3(1) RC_ネッティングなし"] = sum(max(v, 0.0) for v in mtms)          # 15
V = sum(mtms)                                                                # 8
results["Q3(2) RC_ネッティングあり_担保なし"] = rc_unmargined(V, 0.0)          # 8
C = 5.0
rc = rc_unmargined(V, C)
results["Q3(3) RC_ネッティングあり_担保5"] = rc                               # 3
addon = 6.0
m = multiplier(V, C, addon)
results["Q3(4) multiplier"] = m                                              # 1
results["Q3(4) EAD"] = ead(rc, m * addon)                                    # 12.6

# ---------------- Q10: 閾値の大きい担保ありネッティングセットと上限 ----------------
d, delta, SF = 1000.0, 1.0, 0.005
mf_u = mf_unmargined(3.0)                   # 1.0
mf_m = mf_margined(10)                      # 0.3
addon_u = d * delta * SF * mf_u             # 5.0
addon_m = d * delta * SF * mf_m             # 1.5
results["Q10 MF_担保なし"] = mf_u
results["Q10 MF_担保あり"] = mf_m
results["Q10 AddOn_担保なし"] = addon_u
results["Q10 AddOn_担保あり"] = addon_m
V, C, TH, MTA, NICA = 3.0, 0.0, 20.0, 1.0, 0.0
rc_m = rc_margined(V, C, TH, MTA, NICA)                      # 21
ead_m = ead(rc_m, multiplier(V, C, addon_m) * addon_m)       # 31.5
rc_u = rc_unmargined(V, C)                                   # 3
ead_u = ead(rc_u, multiplier(V, C, addon_u) * addon_u)       # 11.2
results["Q10(1) RC_担保あり"] = rc_m
results["Q10(1) EAD_担保あり_上限前"] = ead_m
results["Q10(2) RC_担保なし"] = rc_u
results["Q10(2) EAD_担保なしで計算"] = ead_u
results["Q10(3) EAD_最終"] = min(ead_m, ead_u)               # 11.2
# もし TH=0, MTA=0.5, 現金VM受入 3（C=3）
V, C, TH, MTA, NICA = 3.0, 3.0, 0.0, 0.5, 0.0
rc_m2 = rc_margined(V, C, TH, MTA, NICA)                     # 0.5
pfe_m2 = multiplier(V, C, addon_m) * addon_m                 # 1.5
ead_m2 = ead(rc_m2, pfe_m2)                                  # 2.8
# 担保なしで計算した EAD: C に VM を含めるかどうかで2通りあるが、どちらでも 2.8 より大きい
ead_u2_a = ead(rc_unmargined(3.0, 3.0), multiplier(3.0, 3.0, addon_u) * addon_u)  # 7.0
ead_u2_b = ead(rc_unmargined(3.0, 0.0), multiplier(3.0, 0.0, addon_u) * addon_u)  # 11.2
results["Q10(4) RC_担保あり"] = rc_m2
results["Q10(4) EAD_担保あり"] = ead_m2
results["Q10(4) 参考_担保なしEAD(VMをCに含める)"] = ead_u2_a
results["Q10(4) 参考_担保なしEAD(VMをCに含めない)"] = ead_u2_b
results["Q10(4) EAD_最終"] = min(ead_m2, ead_u2_a, ead_u2_b)  # 2.8

# ---------------- Q11: 残存10営業日の取引での MF の逆転 ----------------
results["Q11 MF_担保なし_残存10営業日"] = mf_unmargined(10 / DAYS)     # 0.2
results["Q11 MF_担保あり_MPOR10"] = mf_margined(10)                    # 0.3
results["Q11 MF_担保あり_MPOR20"] = mf_margined(20)                    # 0.42426

# ---------------- Q13: 負の時価と超過担保による乗数 ----------------
V, C, addon = -2.0, 4.0, 10.0
m = multiplier(V, C, addon)
results["Q13(1) RC"] = rc_unmargined(V, C)                   # 0
results["Q13(1) multiplier"] = m                             # 0.74275
results["Q13(1) PFE"] = m * addon
results["Q13(1) EAD"] = ead(0.0, m * addon)                  # 10.40
m_big = multiplier(-2.0, 1000.0, addon)
results["Q13(2) multiplier_C1000"] = m_big                  # 0.05
results["Q13(2) EAD_C1000"] = ead(0.0, m_big * addon)       # 0.70
m_zero = multiplier(-2.0, 0.0, addon)                        # 担保なしで V=-2 のとき
results["Q13(3) multiplier_C0"] = m_zero               # 0.9518
results["Q13(3) EAD_C0"] = ead(0.0, m_zero * addon)

# ---------------- Q15: SA-CCR とレバレッジ比率の比較 ----------------
V, CVM, IM, addon_m = 10.0, 6.0, 5.0, 4.0
C = CVM + IM                     # SA-CCR: VM と IM（NICA）の両方を C に入れる
NICA = IM
rc_sa = rc_margined(V, C, 0.0, 0.0, NICA)                    # 0
m_sa = multiplier(V, C, addon_m)                             # 0.88288
ead_sa = ead(rc_sa, m_sa * addon_m)                          # 4.944
results["Q15(1) RC_SA-CCR"] = rc_sa
results["Q15(1) multiplier_SA-CCR"] = m_sa
results["Q15(1) EAD_SA-CCR"] = ead_sa
rc_lev = max(V - CVM, 0.0)                                   # 4
ead_lev = ead(rc_lev, 1.0 * addon_m)                         # 11.2
results["Q15(2) RC_LEV"] = rc_lev
results["Q15(2) 露出_LEV"] = ead_lev
# もし VM が国債（非現金）だったら: LEV では RC を減らせない
rc_lev_nc = max(V, 0.0)                                      # 10
results["Q15(3) RC_LEV_VM非現金"] = rc_lev_nc
results["Q15(3) 露出_LEV_VM非現金"] = ead(rc_lev_nc, addon_m)  # 19.6

# ---------------- Q17: ヘッジセットとマチュリティ・バケット（参考） ----------------
D = 100.0   # 実効想定元本の大きさ
def en_ir(d1, d2, d3):
    return math.sqrt(d1**2 + d2**2 + d3**2 + 1.4*d1*d2 + 1.4*d2*d3 + 0.6*d1*d3)
results["Q17(A) AddOn_同通貨・同バケット"] = SF * abs(D - D)                 # 0
results["Q17(B) AddOn_別通貨"] = SF * D + SF * D                            # 1.0
results["Q17(C) AddOn_同通貨・バケット2と3"] = SF * en_ir(0.0, -D, D)        # 0.3873

ANSWER_KEY = __import__("pathlib").Path(__file__).with_name("answer_key.md")


def load_answer_key_values(path):
    """answer_key.md 中の `Qn(...) キー = 値` 形式の検算値を読み取る。"""
    import re
    vals = {}
    for m in re.finditer(r"`(Q\d+[^`]*?) = (-?[0-9.]+)`", path.read_text(encoding="utf-8")):
        vals[m.group(1).strip()] = float(m.group(2))
    return vals


if __name__ == "__main__":
    for k, v in results.items():
        print(f"{k:45s} {v:10.4f}")
    print()
    expected = load_answer_key_values(ANSWER_KEY)
    print(f"answer_key.md から読み取った検算値: {len(expected)} 件\n")
    bad = 0
    for k, v in expected.items():
        if k not in results:
            bad += 1
            print(f"[NG] {k}: スクリプト側に対応する計算がない")
            continue
        # answer_key.md の数値は小数2〜4桁で丸めているので、その精度で照合する
        ok = abs(results[k] - v) < 0.006
        bad += (not ok)
        print(f"[{'OK' if ok else 'NG'}] {k}: 計算={results[k]:.4f} 解答キー={v}")
    print("\n全件一致" if bad == 0 else f"\n不一致 {bad} 件")
