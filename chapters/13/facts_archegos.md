# ⑬の最後の節（Archegos）に使える事実（2026-12-24 に確かめた）

取りまとめ役が web-fetch のサブエージェントで原文を読ませて確かめた。数と言い回しは、ここに書いた範囲だけを使う。

## Credit Suisse 特別委員会の報告書（Paul, Weiss、2021年7月29日）
SEC 提出版：https://sec.gov/Archives/edgar/data/1159510/000137036821000064/a210729-ex992.htm （p. は印字のページ。p.1〜39 は原文で確認、それより後は要約でしか読めていない）

- 損失：Credit Suisse は Archegos の不履行と手じまいで約55億ドルを失った（"approximately $5.5 billion"、p.24）。他行の損失の合計は、この報告書には書かれていない。
- Archegos：Bill Hwang（Sung Kook Hwang）が率いる、ファミリー・オフィス（"a family office with roughly $500 million in assets" は当初の規模、p.4）。前身は Tiger Asia。
- 商品：Prime Brokerage（現物の株の融資）と Prime Financing（合成の取引。トータル・リターン・スワップ TRS、p.39）。
- 集中：最大のポジションは ViacomCBS。Tencent Music Entertainment Group も名前が出る（p.23）。ViacomCBS は3月22日に 6.7% 下げた。2019年末に、上位10の買いのポジションが総額の75%、上位4つで50%（p.11）。
- 静的な証拠金：スワップの証拠金は、取引の開始時の想定元本で決まるドルの額で、ポジションの値が上がっても増えない（"statically margined"、p.8）。平均の証拠金率は、もとは約20%で、2019年にスワップの証拠金を7.5%に下げ、2020年9月には 5.9% だった（p.10、p.26）。
- 動的な証拠金への切り替え：Credit Suisse は提案したが、Archegos は無視し、打ち合わせを直前に取り消し、不履行の前に切り替えは終わらなかった（p.21〜23。見出し "CS Attempts—and Fails—to Implement Dynamic Margining"）。
- 限度：PE（潜在的エクスポージャ）の限度は2,000万ドル（p.12）。2020年4月には限度の10倍を超え、2020年8月には5.3億ドル弱（p.12〜13）。シナリオの限度は2.5億ドルで、2020年7月22日に8.28億ドル（限度の330%）。シナリオの限度の超過は、2021年3月の不履行まで、ほぼ毎週続いた（p.13）。2021年1月に、PE の限度を5,000万ドル、シナリオの限度を5億ドルに引き上げた（p.19）。
- 放置の理由（報告書の言葉）："reducing Archegos risk was not a priority"（p.24）、業務の側は "tended to take Archegos's side, not CS's"（p.26）、リスク管理の側は "failed to push back on the business or to impose deadlines"（p.27）。見出しに "Failure to Escalate"。
- 役割：PSR（業務の側の第1線）が証拠金率を決め、顧客に追加を求める役目（p.6）。CRM（信用リスク管理）が PE とシナリオの限度を決める（p.6〜7）。CRM は、ほかの証券会社にも同じ銘柄の集中したポジションがあることを、非公開の情報で知っていたが、追加の開示を求めなかった（p.27）。
- 時系列：2021年3月24日に、Credit Suisse は翌日分として27億ドルの VM を求めた。3月25日、2回の請求は合わせて28億ドル超になり、Archegos はもう払えないと伝えた（p.23）。3月26日の朝、Credit Suisse は不履行の通知（Event of Default notice）を出し、手じまいを始めた（p.24）。
- 各社がほかの証券会社のポジションを見られなかった、という文そのものは見つからない。近いのは "It seems likely that Archegos deceived CS and obfuscated the true extent of its positions"（p.24）。

## BCBS「Guidelines for counterparty credit risk management」（d588、2024年12月の最終版）
https://www.bis.org/bcbs/publ/d588.htm

- 2021年3月の Archegos の破綻に関連して、多くの金融機関で合計100億ドルを超える損失が出た（"caused over $10 billion in losses across numerous financial institutions"）。
- Archegos などの事例は、相手方の審査（デューデリジェンス）、リスクの計測、リスク管理、ガバナンスの広い弱さを示した。とくに、レバレッジの大きいノンバンクのような、リスクの高い相手方で深刻。
- 脚注9：不履行のきっかけは、払われなかった巨額の VM の請求で、少数の相関した技術株の大きな値の飛び（gap moves）から生じた。
- d574 は2024年4月の協議文書で、d588 が最終版。

## まだ確かめていないこと（使わない）
- 野村、三菱UFJ、モルガン・スタンレー、UBS の損失額。
- 「各社が全体のポジションを見られなかった」をそのまま述べる一次資料の文。
