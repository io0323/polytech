# デジタル回路

各種デジタル回路を実際に組み立てて、その動作と原理を理解するための実験ノートです。基本から応用的な回路まで段階的に進み、マイコンシステムの周辺回路として使える力を身につけることを目指します。
各章に補足（フォロー）、図解、確認問題の解答（計算過程つき）を入れています。

---

## 📚 目次

| 章 | タイトル | 内容 |
|---|---|---|
| 1 | [はじめに](01_introduction.md) | 学習の目標、おもな実験、機材（IC トレーナー CT-311S）、使用する IC（74HC／74LS）、74HC00 のピン配置 |
| 2 | [2 進数](02_binary.md) | ビットとバイト、2・10・16 進数、基数変換、加減算、情報量の単位、整数、2 の補数、浮動小数点数 |
| 3 | [論理代数](03_logic_algebra.md) | ブール代数のなりたち、NOT・バッファ・AND・NAND・OR・NOR・XOR・XNOR、ベン図、タイミングチャート、汎用論理ゲート、クロックとエッジ、ビット演算、ビットシフトとシリアル通信、基本定理、簡単化 |
| 4 | [IC トレーナー](04_ic_trainer.md) | CT-311S の構成（スイッチ・LED・パルス・クロック）、配線の基本手順 |
| 5 | [TTL と CMOS](05_ttl_cmos.md) | TTL と 74HC（CMOS）、CMOS の NOT・NAND・NOR、DIP パッケージ、電圧レベルと低電圧化 |
| 6 | [論理演算回路の実験](06_logic_gate_experiments.md) | 74HC08・32・04・00・10・02 の真理値表と配線、4 入力 OR、AND＋NOT の NAND、3 入力 NOR |
| 7 | [組み合わせ回路の実験](07_combinational_circuits.md) | f＝AB＋BCD、XOR・XNOR、ド・モルガンの回路、カルノー図（決裁・多数決） |
| 8 | [個性的なゲート素子と応用回路](08_special_gates.md) | シュミットトリガと波形整形、水晶発振回路、オープンコレクタとリレー、7 セグメント LED（10 進・16 進） |
| 9 | [フリップフロップ回路の実験](09_flip_flops.md) | RS・クロック付き RS・D・JK・T フリップフロップ、バウンシング防止回路 |
| 10 | [非同期式カウンタ](10_async_counters.md) | 8 進カウンタと 5 パルス検出（伝搬遅延とヒゲ）、5 進・6 進・3 進カウンタ、ロックアウト |
| 11 | [同期式カウンタ](11_sync_counters.md) | JK の励起表、同期式 3 進・5 進・BCD 10 進カウンタの設計 |
| 12 | [シフトレジスタ](12_shift_registers.md) | 直列入力並列出力（D-FF・74HC164）、並列入力直列出力（74HC166）、リングカウンタ、双方向シフト |
| 13 | [データシートの読み方（メーカー資料）](13_datasheets.md) | 74HC00・04・14・74・107・112・164・166 のピン配置、真理値表、絶対最大定格と動作範囲、DC・AC 特性、ノイズマージンと消費電流の計算 |

関連ノート：[コンピュータの動作原理](../コンピュータの動作原理/README.md)

---

## 📝 演習索引

| テーマ | 内容 | 場所 |
|---|---|---|
| 情報の単位 | 4 ビット・8 ビットの通り数 | [第2章](02_binary.md#確認問題) |
| 基数変換 | 2→16、16→2、2→10、10→2 | [第2章](02_binary.md#確認問題-1) |
| 2 進数の加減算 | 101010＋11011、101110−11100 | [第2章](02_binary.md#確認問題-2) |
| 2 の補数 | −14、−100、絶対値 | [第2章](02_binary.md#確認問題-3) |
| 浮動小数点 | 16 進小数 0.C（令和 5 年） | [第2章](02_binary.md#確認問題-4) |
| 論理演算 | X□Y の真理値表（令和 6 年） | [第3章](03_logic_algebra.md#確認問題令和-6-年) |
| クロック・タイミング | 周期、AND のタイミングチャート | [第3章](03_logic_algebra.md#確認問題) |
| ビット演算 | NOT・AND・OR・XOR、全ビット反転（令和元年）、2 の補数の式 | [第3章](03_logic_algebra.md#確認問題-1) |
| ビットシフト | 4 ビット左シフト（平成 12 年）、7÷32（平成 31 年）、シフトレジスタ（令和元年） | [第3章](03_logic_algebra.md#3-6-ビットシフト演算) |
| 簡単化・回路の読み取り | ド・モルガンの表、簡単化 5 問、NAND 回路（平成 28 年）、タイミング（令和 8 年）、XOR（令和元年） | [第3章](03_logic_algebra.md#3-7-基本定理) |
| ゲート IC の実験 | AND・OR・NOT・NAND・3 入力 NAND・NOR、4 入力 OR、3 入力 NOR | [第6章](06_logic_gate_experiments.md) |
| 組み合わせ回路 | f＝AB＋BCD、XOR、XNOR、ド・モルガン、決裁、結婚の条件 | [第7章](07_combinational_circuits.md) |
| 応用回路 | シュミット、発振回路、リレー、7 セグメント LED の真理値表と式 | [第8章](08_special_gates.md) |
| フリップフロップ | RS の遷移、タイミングチャート、D・JK、バウンシング | [第9章](09_flip_flops.md) |
| カウンタ | 非同期 8・5・N・3 進、同期 3・5 進、BCD | [第10章](10_async_counters.md)・[第11章](11_sync_counters.md) |
| シフトレジスタ | 直列入力の波形、リングカウンタ、演習問題 3 問 | [第12章](12_shift_registers.md#12-5-シフトレジスタ演習問題) |
| データシート | 動作電圧、入力レベル、74HC14 のしきい値、消費電流、ピン | [第13章](13_datasheets.md#確認問題) |

---

## 🧮 チートシート

| 項目 | 内容 |
|---|---|
| n ビット | 2ⁿ 通り。1 Byte ＝ 8 bit |
| 16 進数 | 2 進数 4 桁ずつ。C 言語は 0xE6・0b11100110 |
| 整数（8 ビット） | 符号なし 0〜255、符号付き −128〜127 |
| 2 の補数 | 反転して ＋1 |
| 単精度浮動小数点 | 1＋8＋23 ビット、(-1)ˢ × 2^(e−127) × (1+m) |
| AND／OR／NOT | 全部 1 で 1 ／ 1 つでも 1 で 1 ／ 反転 |
| バッファ | f ＝ A（反転しない）。駆動能力・波形整形・3 ステート（Z）でバスから切り離す |
| NAND／NOR | AND・OR の否定。汎用論理ゲート |
| XOR／XNOR | 不一致で 1 ／ 一致で 1 |
| ド・モルガン | A̅·̅B̅ = A̅ + B̅、A̅+̅B̅ = A̅ · B̅ |
| クロック | f = 1/T。1 kHz → 1 ms、1 MHz → 1 μs |
| ビット演算 | AND：取り出す、OR：1 にする、XOR：反転する |
| IC の電源 | 14 ピン：7 番 GND・14 番 VCC |
| 基本定理 | 吸収 A + AB = A、A + A̅B = A + B、分配 A + BC = (A+B)(A+C) |
| TTL／CMOS | TTL：H ≧ 2.0 V・L ≦ 0.8 V。74HC：H ≧ 3.5 V・L ≦ 1.5 V（5 V） |
| カルノー図 | 00・01・11・10 の順。2・4・8 マスで囲む。ドントケアは 1 として使ってよい |
| FF | RS（S＝R＝1 禁止）、D（↑で D を記憶）、JK（J＝K＝1 で反転）、T（1/2 分周） |
| 励起表 | 0→0：J0K×、0→1：J1K×、1→0：J×K1、1→1：J×K0 |
| カウンタ | 非同期：遅れとヒゲ。同期：クロック共通。使わない状態のロックアウトを確認 |
| データシート | 74HC：VCC 2〜6 V、VIH ≧ 70% VCC・VIL ≦ 30% VCC、使わない入力は VCC か GND |

---

## 📁 フォルダ構成

```
デジタル回路/
├── README.md
├── 01_introduction.md
├── 02_binary.md
├── 03_logic_algebra.md
├── 04_ic_trainer.md
├── 05_ttl_cmos.md
├── 06_logic_gate_experiments.md
├── 07_combinational_circuits.md
├── 08_special_gates.md
├── 09_flip_flops.md
├── 10_async_counters.md
├── 11_sync_counters.md
├── 12_shift_registers.md
├── 13_datasheets.md
├── images/          ← 図解（SVG、99点）
└── tools/
    ├── svglib.py
    ├── figs_dc.py   ← 図解の生成スクリプト（第1〜3章前半）
    ├── figs_dc2.py  ← 図解の生成スクリプト（第3章後半〜第12章）
    ├── figs_dc3.py  ← 図解の生成スクリプト（第7・13章）
    ├── figs_dc4.py  ← 問題文の図と予想波形
    ├── figs_dc5.py  ← 測定結果（期待値）の図
    ├── figs_dc6.py  ← 出力の H・L・開放、論理代数の年表、上線の範囲、バッファ、汎用論理ゲート（XNOR・NOR・NAND・XOR・バッファ）、CMOS の記号の図
    ├── figs_dc7.py  ← 第6章 IC トレーナー（CT-311S）での配線例
    ├── figs_dc8.py  ← 第7章 IC トレーナー（CT-311S）での配線例
    └── figs_dc9.py  ← 第9〜12章 IC トレーナー（CT-311S）での配線例
```

図解を作り直すとき：

```bash
python3 tools/figs_dc.py
python3 tools/figs_dc2.py
python3 tools/figs_dc3.py
python3 tools/figs_dc4.py
python3 tools/figs_dc5.py
python3 tools/figs_dc6.py
python3 tools/figs_dc7.py
python3 tools/figs_dc8.py
python3 tools/figs_dc9.py
```
