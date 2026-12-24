"""⑭「内部管理と規制の数字はなぜ違うか、データの集約と報告」の数値例。
実行: python3 examples.py > examples_output.txt（標準ライブラリだけ。⑥の examples.py を読み込む。数秒）
前の章の数は、それぞれの章の examples_output.txt から読み取る（その章の計算をやり直さない）。
"""
import importlib.util
import contextlib
import io
import math
import pathlib
import re
from statistics import NormalDist

HERE = pathlib.Path(__file__).resolve().parent
CH = HERE.parent

# ⑥の examples.py を別の名前で読み込む（印字は捨てる）
_spec = importlib.util.spec_from_file_location("ch06_examples", CH / "06" / "examples.py")
ex6 = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(ex6)


def grab(ch, pattern):
    """章 ch の examples_output.txt から、pattern の最初のグループを数として読む"""
    text = (CH / ch / "examples_output.txt").read_text(encoding="utf-8")
    m = re.search(pattern, text)
    assert m, (ch, pattern)
    return float(m.group(1).replace(",", ""))


def header(title):
    print()
    print(f"== {title}")


def pct(a, b):
    return a / b * 100


print("⑭「内部管理と規制の数字はなぜ違うか、データの集約と報告」数値例の出力（単位は断りがなければ百万円）")
print("5取引と市場は②〜⑬と同じ仮想のもの。銀行Aの資本、リスク・アセット、経済資本の内訳は、この章で置いた仮の値。評価日 2026-12-14（月）")

# ---------------------------------------------------------------- 0
header("0. 同じ5取引に、この本で出した数（前の章の出力から読む）")
NUM = [
    ("時価の合計", "⑤⑥", grab("10", r"差し引き（5取引）: ([-+\d.]+)")),
    ("VaR（1日、99%、直近250日）", "⑥", grab("06", r"この章で使う決め方: 悪い方から3番目 -> VaR ([\d.]+)")),
    ("ES（1日、97.5%、直近250日）", "⑥", grab("06", r"97.5% の ES（悪い方から 6.25日分の平均）: ([\d.]+)")),
    ("ストレス VaR（1日、99%、荒れた1年）", "⑥", grab("06", r"古い方の250日（荒れた時期を含む）: VaR ([\d.]+)")),
    ("市場リスクの資本（標準的方式）", "⑧", grab("08", r"感応度方式の資本（3つのうち最大）: ([\d.]+)")),
    ("市場リスクの資本（内部モデル方式）", "⑧", grab("08", r"資本 = 掛け目 1.5 x IMCC = ([\d.]+)")),
    ("EPE（1年間の EE の平均）", "⑩", grab("10", r"EPE（1年間の EE の平均）: ([\d.]+)")),
    ("PFE 95% の最大（7年の間）", "⑩", grab("10", r"PFE 95% が最も大きい月: \d+か月後 ([\d.]+)")),
    ("CVA（会計の調整）", "⑫", grab("12", r"CVA = .*= ([\d.]+)")),
    ("xVA の合計（CVA − DVA + FVA + MVA）", "⑫", grab("12", r"合計 \+([\d.]+)（KVA")),
    ("SA-CCR の EAD", "⑬", grab("13", r"EAD = 1.4 × \(RC \+ 乗数 × アドオン\) = ([\d.]+)")),
    ("取引相手の信用リスクの資本（8%）", "⑬", grab("13", r"最低の資本（8%）([\d.]+)")),
    ("CVA の資本（BA-CVA）", "⑬", grab("13", r"CVA の資本 = 0.65 × K = ([\d.]+)")),
    ("レバレッジ比率のエクスポージャ", "⑬", grab("13", r"乗数は1に固定 -> 1.4 × \(RC \+ アドオン [\d.]+\) = ([\d.]+)")),
]
V = {n: v for n, _, v in NUM}
for n, c, v in NUM:
    print(f"  {n}（{c}）: {v:+.2f}" if n == "時価の合計" else f"  {n}（{c}）: {v:.2f}")
print("  大きい方から: " + "、".join(f"{n} {v:.2f}" for n, _, v in sorted(NUM[1:], key=lambda r: -r[2])[:3]))
print(f"  VaR に対する比: ストレス VaR {V['ストレス VaR（1日、99%、荒れた1年）'] / V['VaR（1日、99%、直近250日）']:.2f}倍、"
      f"市場リスクの資本（標準的方式） {V['市場リスクの資本（標準的方式）'] / V['VaR（1日、99%、直近250日）']:.1f}倍、"
      f"（内部モデル方式） {V['市場リスクの資本（内部モデル方式）'] / V['VaR（1日、99%、直近250日）']:.1f}倍")
var1 = V["VaR（1日、99%、直近250日）"]
v10 = var1 * math.sqrt(10)
print(f"  VaR を10日に直すと（√10 倍）: {v10:.2f}。その3倍（1996年の枠組みの掛け目）: {3 * v10:.2f}")

# ---------------------------------------------------------------- 1
header("1. 銀行Aの自己資本比率（仮の銀行。⑨の貸借対照表に、⑧⑬の数を足す）")
CET1, AT1, T2 = 7_000.0, 1_000.0, 2_000.0
TIER1, TOTAL = CET1 + AT1, CET1 + AT1 + T2
print(f"  資本: 普通株式等 Tier1（CET1）{CET1:,.0f}、その他 Tier1 {AT1:,.0f}（Tier1 {TIER1:,.0f}）、Tier2 {T2:,.0f}（総自己資本 {TOTAL:,.0f}）")
LOANS = 70_000.0          # ⑨の変動金利の貸出 40,000 + 固定金利の貸出 30,000。すべて事業会社向けとする
IRB_LOANS = 42_000.0      # 内部格付手法で計算したとする仮の値
mkt_sa = V["市場リスクの資本（標準的方式）"] * 12.5
mkt_ima = V["市場リスクの資本（内部モデル方式）"] * 12.5
ccr = V["SA-CCR の EAD"] * 1.0
cva = grab("13", r"CVA の資本 = 0.65 × K = [\d.]+、リスク・アセット ([\d.]+)")   # ⑬の印字（39.31 × 12.5 を丸める前の値から）
BI = 2_000.0              # オペレーショナルリスクの事業規模の指標（BI）。仮の値
bic = 0.12 * BI           # BI が10億ユーロ以下の区分の係数 12%
op = bic * 1.0 * 12.5     # ILM = 1 とする
print(f"  オペレーショナルリスク: BI {BI:,.0f} × 12% = BIC {bic:.0f}、ILM 1 -> 資本 {bic:.0f}、リスク・アセット {op:,.0f}")
ROWS = [("信用リスク（貸出 70,000）", LOANS, IRB_LOANS),
        ("市場リスク（5取引）", mkt_sa, mkt_ima),
        ("取引相手の信用リスク（SA-CCR）", ccr, ccr),
        ("CVA リスク（BA-CVA）", cva, cva),
        ("オペレーショナルリスク", op, op)]
print("  リスク・アセット | 標準的手法だけ | 内部モデルを使う")
for n, a, b in ROWS:
    print(f"    {n} | {a:,.1f} | {b:,.1f}")
RWA_SA = sum(a for _, a, _ in ROWS)
RWA_IM = sum(b for _, _, b in ROWS)
print(f"    合計 | {RWA_SA:,.1f} | {RWA_IM:,.1f}")
print("  国債 20,000 と日銀の当座預金 10,000 はリスク・ウェイト 0% とする")
for rate in (0.65, 0.725):
    floor = rate * RWA_SA
    use = max(RWA_IM, floor)
    print(f"  アウトプット・フロア {rate * 100:.1f}%: 標準的手法の {floor:,.1f}、内部モデルの {RWA_IM:,.1f} -> 使うリスク・アセット {use:,.1f}"
          f"（フロアが効く: {'はい' if floor > RWA_IM else 'いいえ'}）")
RWA = max(RWA_IM, 0.725 * RWA_SA)
print(f"  フロアが効き始める率: 内部モデルの合計 ÷ 標準的手法の合計 = {RWA_IM / RWA_SA * 100:.2f}%（これより高い率なら効く）")
print("  経過措置の率ごと（率 | フロア | 使うリスク・アセット | CET1 比率）:")
for rate in (0.50, 0.55, 0.60, 0.65, 0.70, 0.725):
    use = max(RWA_IM, rate * RWA_SA)
    print(f"    {rate * 100:.1f}% | {rate * RWA_SA:,.1f} | {use:,.1f}（{'フロア' if rate * RWA_SA > RWA_IM else '内部モデル'}） | {pct(CET1, use):.2f}%")
print("  比率 | 内部モデルのまま | フロア 72.5% の後 | 標準的手法だけ")
for n, c in (("CET1 比率", CET1), ("Tier1 比率", TIER1), ("総自己資本比率", TOTAL)):
    print(f"    {n} | {pct(c, RWA_IM):.2f}% | {pct(c, RWA):.2f}% | {pct(c, RWA_SA):.2f}%")
req = {"CET1 比率": 4.5 + 2.5, "Tier1 比率": 6.0 + 2.5, "総自己資本比率": 8.0 + 2.5}
print("  求められる水準（最低 + 資本保全バッファー 2.5%。カウンターシクリカル・バッファーは0、G-SIB ではないとする）: "
      + "、".join(f"{n} {v:.1f}%" for n, v in req.items()))
print(f"  フロアの後の CET1 比率の余裕: {pct(CET1, RWA) - req['CET1 比率']:.2f}ポイント（CET1 で {CET1 - req['CET1 比率'] / 100 * RWA:,.1f}）")
# 5取引の分だけの寄与
deriv_sa = mkt_sa + ccr + cva
deriv_im = mkt_ima + ccr + cva
print(f"  5取引に関わるリスク・アセット（市場、取引相手、CVA）: 内部モデル {deriv_im:,.1f}（全体の {pct(deriv_im, RWA_IM):.1f}%）、"
      f"標準的手法 {deriv_sa:,.1f}（{pct(deriv_sa, RWA_SA):.1f}%）")
# レバレッジ比率
lev_exp = 100_000.0 + V["レバレッジ比率のエクスポージャ"]
print(f"  レバレッジ比率: Tier1 {TIER1:,.0f} ÷（貸借対照表の資産 100,000 + デリバティブ {V['レバレッジ比率のエクスポージャ']:.2f}）= {pct(TIER1, lev_exp):.2f}%（最低 3%）")

# ---------------------------------------------------------------- 2
header("2. 経済資本：銀行が自分で決めた物差し（1年、99.9%。内訳の一部は仮の値）")
z999, z99 = NormalDist().inv_cdf(0.999), NormalDist().inv_cdf(0.99)
ec_mkt = var1 * math.sqrt(250) * z999 / z99
print(f"  市場リスク: 1日・99% の VaR {var1:.2f} × √250 × ({z999:.4f} ÷ {z99:.4f}) = {ec_mkt:.2f}（正規分布と √t で伸ばした）")
ec_irrbb = grab("09", r"最も悪いショック: ヘッジあり 平行に上げ ([-\d.,]+)")
ec_irrbb = abs(ec_irrbb)
print(f"  バンキング勘定の金利リスク: ⑨の ΔEVE（平行に上げ）{ec_irrbb:,.2f} をそのまま使う")
cva_up = grab("12", r"B社のスプレッドが 5.0% なら CVA ([\d.]+)") - V["CVA（会計の調整）"]
print(f"  取引相手（デリバティブ）: B社のスプレッドが 1% から 5% に広がったときの CVA の増加 {cva_up:.2f}（⑫）")
EC_CREDIT, EC_OP = 2_800.0, 600.0
print(f"  貸出の信用リスク: {EC_CREDIT:,.0f}（仮の値。この本では計算しない）")
print(f"  オペレーショナルリスク: {EC_OP:,.0f}（仮の値）")
EC = [("市場リスク", ec_mkt), ("金利リスク（バンキング勘定）", ec_irrbb), ("貸出の信用リスク", EC_CREDIT),
      ("取引相手（デリバティブ）", cva_up), ("オペレーショナルリスク", EC_OP)]
simple = sum(v for _, v in EC)
RHO = 0.3   # どの2つの間の相関も 0.3 とする（仮）
var_ = sum(a * b * (1.0 if i == j else RHO) for i, (_, a) in enumerate(EC) for j, (_, b) in enumerate(EC))
divers = math.sqrt(var_)
print(f"  単純な合計 {simple:,.2f}、相関 {RHO} で合わせると {divers:,.2f}（分散の効果 {simple - divers:,.2f}、{pct(simple - divers, simple):.1f}%）")
for rho in (0.0, 1.0):
    vv = math.sqrt(sum(a * b * (1.0 if i == j else rho) for i, (_, a) in enumerate(EC) for j, (_, b) in enumerate(EC)))
    print(f"    参考：相関 {rho} なら {vv:,.2f}")
print(f"  使える資本（Tier1 {TIER1:,.0f}）に対する経済資本: 単純な合計 {pct(simple, TIER1):.1f}%、相関を入れると {pct(divers, TIER1):.1f}%")
lim = grab("07", r"VaR（99%、1日）: 使用 [\d.]+ / 限度 ([\d.]+)")
k = math.sqrt(250) * z999 / z99
print(f"  資本の配賦：⑦の VaR の限度 {lim:.0f}（1日、99%）を、同じ伸ばし方で1年・99.9% に直すと {lim * k:.2f}。"
      f"市場リスクに配った資本がこの額なら、今日の使用は {ec_mkt:.2f}（{pct(ec_mkt, lim * k):.0f}%、⑦の 63% と同じ）")
reg_req = 0.08 * RWA
print(f"  比べ：規制の最低の資本（リスク・アセット {RWA:,.1f} × 8%）{reg_req:,.1f}。バッファーを入れると（10.5%）{0.105 * RWA:,.1f}")
print(f"  比べ：規制の資本に、バンキング勘定の金利リスクは入っていない（第2の柱）。経済資本では {ec_irrbb:,.2f} で、貸出の信用リスクに次いで大きい")

# ---------------------------------------------------------------- 3
header("3. データの照合：同じ5取引が、システムごとに違って見える")
V0 = ex6.V0
front = sum(V0.values())
print(f"  フロントの時価（取引ごとの合計）: {front:+.2f}（" + "、".join(f"{k} {v:+.2f}" for k, v in V0.items()) + "）")
cva_v = V["CVA（会計の調整）"]
dva_v = grab("12", r"DVA = .*= ([\d.]+)")
acct = front - cva_v + dva_v
print(f"  会計の公正価値: 時価 {front:+.2f} − CVA {cva_v:.2f} + DVA {dva_v:.2f} = {acct:+.2f}（差 {acct - front:+.2f}）")
# 市場データの取得時刻の違い：為替を別の時刻の値で評価する
SP2 = 156.55
m2 = ex6.Market(spot=SP2)
v2 = {t: ex6.value(t, m2) for t in ex6.TRADES}
print(f"  為替を別の時刻の値 {SP2:.2f}円（フロントは {ex6.SPOT:.2f}円）で評価すると: 合計 {sum(v2.values()):+.2f}（差 {sum(v2.values()) - front:+.2f}）")
print("    取引ごとの差: " + "、".join(f"{k} {v2[k] - V0[k]:+.2f}" for k in ex6.TRADES))
# リスクのシステムに T4 が届いていない
pls_all = [ex6.HS[k] for k in ex6.RECENT]
pls_no4 = [sum(v for t, v in ex6.HS_T[k].items() if t != "T4") for k in ex6.RECENT]
var_all = ex6.quantile_loss(pls_all, 0.99, "3番目")
var_no4 = ex6.quantile_loss(pls_no4, 0.99, "3番目")
print(f"  リスクのシステムに T4 が届いていないと: VaR {var_all:.2f} -> {var_no4:.2f}（差 {var_no4 - var_all:+.2f}）、時価の合計 {front - V0['T4']:+.2f}")
only4 = [ex6.HS_T[k]["T4"] for k in ex6.RECENT]
print(f"    T4 だけの VaR {ex6.quantile_loss(only4, 0.99, '3番目'):.2f}（取引の数で見れば 5 -> 4、想定元本で見ればドル 19.2百万の差）")
epe_ok = grab("10", r"1年間の EPE: 正しい ([\d.]+)")
epe_ng = grab("10", r"1年間の EPE: 正しい [\d.]+、誤り ([\d.]+)")
print(f"  T3 のネッティングセットの記録が違うと（⑩）: EPE {epe_ok:.2f} -> {epe_ng:.2f}")
print("  照合の表（取引の件数 | 時価の合計）:")
print(f"    フロント | 5 | {front:+.2f}")
print(f"    リスクのシステム（T4 が届いていない） | 4 | {front - V0['T4']:+.2f}")
print(f"    会計（CVA と DVA を入れる） | 5 | {acct:+.2f}")
print(f"    差の説明: リスク − フロント = −T4 の時価 {-V0['T4']:+.2f}、会計 − フロント = −CVA + DVA {acct - front:+.2f}")

# ---------------------------------------------------------------- 4
header("4. 開示の主な指標（第3の柱の KM1 の形にならべる。銀行Aの仮の数）")
print(f"  CET1 {CET1:,.0f}、Tier1 {TIER1:,.0f}、総自己資本 {TOTAL:,.0f}")
print(f"  リスク・アセット {RWA:,.1f}（フロアの前 {RWA_IM:,.1f}）")
print(f"  CET1 比率 {pct(CET1, RWA):.2f}%、Tier1 比率 {pct(TIER1, RWA):.2f}%、総自己資本比率 {pct(TOTAL, RWA):.2f}%")
print(f"  レバレッジ比率 {pct(TIER1, lev_exp):.2f}%（エクスポージャ {lev_exp:,.2f}）")

# ---------------------------------------------------------------- 5
header("5. 付録のコード用：リスク・アセットとアウトプット・フロア")
print("  入力: 標準的手法 " + "、".join(f"{a:.2f}" for _, a, _ in ROWS) + " / 内部モデル " + "、".join(f"{b:.2f}" for _, _, b in ROWS))
print(f"  合計: 標準的手法 {RWA_SA:.2f}、内部モデル {RWA_IM:.2f}、72.5% のフロア {0.725 * RWA_SA:.2f}、使う {RWA:.2f}")
print(f"  CET1 比率: フロアの前 {pct(CET1, RWA_IM):.2f}%、後 {pct(CET1, RWA):.2f}%")
alt = RWA_IM - IRB_LOANS + 35_000.0
print(f"  演習用：貸出の内部格付手法を 35,000 にすると、内部モデルの合計 {alt:,.1f}、フロア {0.725 * RWA_SA:,.1f}、"
      f"使う {max(alt, 0.725 * RWA_SA):,.1f}、CET1 比率 {pct(CET1, max(alt, 0.725 * RWA_SA)):.2f}%")
