# 第12章　外付け LED とシフト命令

[← 前の章：条件分岐でスイッチを判定する](11_switch_branch.md) ｜ [目次](README.md) ｜ [次の章：複数のスイッチで LED を制御する →](13_multi_switch.md)

〜 外付け LED 4 灯・8 灯を、シフト命令で順番に点灯させる 〜

---

> **この章のソースについて**
> asm03_led01〜03 などの全文は配布資料に載っていないため、これまでの asm02 シリーズの書き方にそろえた**想定ソース**です。スライドに載っている命令列（8 ビットの点灯データを 2 ポートへ出力する部分など）はそのまま使っています。簡易シミュレータで LED の点灯順は確認していますが、HEW でのビルドは未確認です。

## 12-1. 外付け LED の信号割当て

| 論理 LED | CPU 側信号 | CPU 基板 CN10 | ビット |
|---|---|---|---|
| LED0 | P10 | 8 ピン | PDR1 の bit0 |
| LED1 | P11 | 7 ピン | PDR1 の bit1 |
| LED2 | P12 | 6 ピン | PDR1 の bit2 |
| **LED3** | **P70** | **1 ピン** | **PDR7 の bit0** |
| LED4 | P14 | 5 ピン | PDR1 の bit4 |
| LED5 | P15 | 4 ピン | PDR1 の bit5 |
| LED6 | P16 | 3 ピン | PDR1 の bit6 |
| LED7 | P17 | 2 ピン | PDR1 の bit7 |

- **4 灯演習**は LED4〜7（P14〜P17）、**8 灯演習**は全信号を使います。
- **P13 は存在しません**。そのため LED3 だけは別のポート（P70）につながっています。
- 拡張基板の P10・P12 はモータ制御にも使われます。接続点・競合を事前に確認します。

> **フォロー：なぜ LED3 だけ P70 なのか**
> H8/36064 のポート 1 には P13 がありません（P10〜P12・P14〜P17 の 7 本だけ）。8 個の LED を「LED0〜LED7 ＝ bit0〜bit7」と並べたいので、bit3 にあたる LED3 だけを空いている P70 に回しています。このため、8 灯を出すときはポート 1 とポート 7 の **2 つのポートに分けて出力**する必要があります（12-6）。

> **フォロー：CN10 の 1 番ピン**
> HEW 操作編の参考資料では、CN10 の 1 番ピンが P20 と書かれた図がありました。テキスト④の割当て表と配布コード（PDR7 へ出力）では **P70** なので、LED3 は P70（PDR7 の bit0）として扱います。

---

## 12-2. 外付け LED 回路の準備

負論理 LED の原理は「**確認済み Vcc → 電流制限抵抗 → LED → GPIO**」です。

- GPIO が **L** のとき点灯する回路（負論理）。
- 各 LED に適切な抵抗を使う（LED 1 個に抵抗 1 本）。
- 拡張基板を装着しているときは、端子・既存回路・電源を確認してから配線する。
- 配布資料の写真は部品配置の参考で、正しい完成配線を示すものではない。

![外付け LED 8 灯の配線（CN10）](images/h50_led8_wiring.svg)

| 配線 | つなぐ場所 |
|---|---|
| 赤のジャンパ線 | CN5 の 25 番（+3V3）→ **上の＋レール** |
| 抵抗 2.7 kΩ（8 本） | 上の＋レール ↔ 各 LED の**アノードの列（上半分）** |
| LED（8 個） | 溝をまたいで縦に挿す：アノード（長い足）＝ e 段、カソード（短い足）＝ f 段 |
| 信号線（8 本） | 各 LED の**カソードの列（下半分の j 段）** → CN10 の 8・7・6・1・5・4・3・2 番 |

> **フォロー：抵抗の値（2.7 kΩ）の根拠**
> ポート 1・ポート 7 は、Vcc ＝ 3.3 V のとき 1 端子あたり **0.5 mA** までしか吸い込めません（第10章 [P50〜P57 の DC 特性](10_switch_input.md#p50p57-の-dc-特性ハードウェアマニュアル-表-212) の「ポート 6・SCL・SDA 以外の出力端子」）。LED の VF を 2.0 V とすると、R ≧ (3.3 − 2.0) V ÷ 0.5 mA ＝ 2.6 kΩ なので、市販の **2.7 kΩ（赤・紫・赤・金）** を使うと約 0.48 mA になります。暗い場合は高輝度 LED を使います。実習で抵抗の指定があれば、その値に従ってください。

> **フォロー：LED の向き**
> LED は向きのある部品です。アノード（A・足が長い）を＋レール側（抵抗側）、カソード（K・足が短い・ふちが平らな側）をマイコンの端子側にします。逆に挿すと、端子が L になっても電流が流れず点灯しません。

> **フォロー：GND の線は要らないのか**
> 負論理 LED の電流は「＋レール → 抵抗 → LED → マイコンの端子 → マイコンの中を通って GND」と流れます。LED の回路だけなら −レールへの配線は不要ですが、SW を同じボードに組む第13章では下の −レールに 26 番（GND）をつなぎます。

---

## 12-3. 配線実習と LED 演習の対応

| シリーズ | 使う LED |
|---|---|
| asm02_led シリーズ（第9章） | 基板上の LED 2 個（P60・P64） |
| **asm03_led シリーズ（この章）** | **外付け LED 4 個または 8 個**（CN10） |

- 配線前に電源を切り、使用する端子・抵抗・電源を確認する。
- 実機の接続と配布コードのポート定義（PCR1・PDR1・PCR7・PDR7 のアドレス）が一致することを確認する。

| レジスタ | アドレス | この章での設定 |
|---|---|---|
| PCR1 | H'FFE4 | 4 灯：H'F0（P14〜P17 を出力）、8 灯：H'F7（P10〜P12・P14〜P17 を出力） |
| PDR1 | H'FFD4 | LED0〜2・LED4〜7 のデータ |
| PCR7 | H'FFEA | H'01（P70 を出力） |
| PDR7 | H'FFDA | LED3 のデータ（bit0） |

> **フォロー：PCR1 ＝ H'F7 の意味**
> H'F7 ＝ 1111 0111。1 のビットが出力なので、bit3 以外の 7 本（P10〜P12・P14〜P17）が出力になります。bit3（P13）は存在しないので 0 にしておきます。

---

## 12-4. シフト命令の具体的な記述方法

| 命令 | 動き | 例 |
|---|---|---|
| `shll.b R0L` | 左へ 1 ビット移動（**SH**ift **L**ogical **L**eft） | 0000 0001 → 0000 0010 |
| `shlr.b R0L` | 右へ 1 ビット移動（**SH**ift **L**ogical **R**ight） | 1000 0000 → 0100 0000 |

論理シフトでは、**空いた位置に 0 が入ります**。押し出されたビットは C フラグに入ります。

![シフト命令と順次点灯のデータ](images/h51_shift.svg)

> **フォロー：シフトは 2 倍・2 分の 1**
> 左へ 1 ビットシフトすると値は 2 倍、右へ 1 ビットシフトすると 2 分の 1（余りは捨てる）になります。01 → 02 → 04 → … と「1 の位置が 1 つずつ動く」ので、LED を 1 個ずつ順番に点ける用途にぴったりです。

> **フォロー：シフトで Z フラグが変わる**
> SHLL・SHLR も、結果が 0 なら Z フラグが 1 になります。80H を SHLL すると 00H（Z ＝ 1）になるので、`bne` で「まだ端を越えていない」を判定できます（12-7）。

---

## 12-5. 負論理 LED の順次点灯

| 方式 | データの並び | 作り方 |
|---|---|---|
| **4 灯（負論理データ）** | EF → DF → BF → 7F | SHLL のあと **OR 0FH** で下位 4bit を 1 にする |
| **8 灯（点灯マスク）** | 01 → 02 → 04 → 08 → 10 → 20 → 40 → 80 | **1 の位置を移す**。出力の前に **NOT** で負論理へ |

どちらも、端を越えると初期パターンへ戻ります。

> **フォロー：4 灯で OR 0FH が必要な理由**
> EF（1110 1111）を SHLL すると DE（1101 1110）になり、空いた bit0 に 0 が入ります。bit0 は LED0 なので、0 のままだと LED0 まで点灯してしまいます。OR 0FH で下位 4bit を 1（消灯）にそろえて DF にします。

> **フォロー：負論理データと点灯マスクの違い**
> 4 灯は「出力する値そのもの（0 ＝ 点灯）」を動かし、8 灯は「点灯させたい bit を 1 にした値」を動かします。点灯マスクは人が読みやすく、シフトで空いた位置に入る 0 が「消灯」の意味になるので OR の後始末が要りません。その代わり、出力の直前に NOT で負論理へ変換します。

---

## 12-6. 8 ビットの点灯データを 2 ポートへ出力

```
        mov.b    @LED8_DATA,R0L
        not.b    R0L
        mov.b    R0L,@PDR1
        shlr.b   R0L
        shlr.b   R0L
        shlr.b   R0L
        mov.b    R0L,@PDR7
```

| 行 | 説明 |
|---|---|
| `mov.b @LED8_DATA,R0L` | LED8_DATA ＝ FB80H（RAM）。点灯させたい bit を 1 で管理 |
| `not.b R0L` | NOT で反転して負論理にする |
| `mov.b R0L,@PDR1` | PDR1 へ出力する。P13 はない（bit3 は端子に出ない） |
| `shlr.b R0L` × 3 | 3 回右シフトし、元の bit3 を bit0 へ移動 |
| `mov.b R0L,@PDR7` | PDR7 へ出力する。P70（LED3）を使用 |

LED8_ON サブルーチンでは、PUSH・POP でレジスタ（ER0）を保護します。

![8 ビットの点灯データを 2 ポートへ出力](images/h52_two_ports.svg)

> **フォロー：PDR7 のほかのビットは気にしなくてよいのか**
> 3 回右シフトした R0L の bit1〜7 には、LED4〜7 の値や 0 が入っています。しかし PCR7 ＝ H'01 で出力にしているのは bit0（P70）だけなので、ほかのビットの値は端子に出ません。

> **フォロー：LED8_DATA を RAM に置く理由**
> レジスタ R0L は計算・出力・時間待ちなどで次々に使われるので、点灯パターンを入れっぱなしにできません。RAM（FB80H）に保存しておけば、どの処理の後でも `mov.b @LED8_DATA,R0L` で取り出せます。

---

## 12-7. 実習：4 灯・8 灯の順次点灯

| ソース | 内容 |
|---|---|
| asm03_led01 | P14〜P17 に対応する 4 灯を順次点灯 |
| asm03_led02 | 8 灯の点灯パターンを RAM に保存し、PDR1 と PDR7 へ出力する |
| asm03_led03 | LED8_ON サブルーチンを使って 8 灯を順次点灯する |

各コードで**初期値・シフト命令・比較・繰返し・時間待ち**の位置を確認します。外付け部品と接続が確認できた場合のみ実機で実施します。

### asm03_led01.asm（4 灯）

同じファイルが [src/asm03_led01.asm](src/asm03_led01.asm) にあります。

```asm
; asm03_led01.asm（想定ソース：P14〜P17 の 4 灯を左へ順次点灯）
; 外付け LED4〜7（P14〜P17、CN10 の 5・4・3・2 番）を負論理で使う
; 点灯データ：EF → DF → BF → 7F → EF …（SHLL のあと OR 0FH で下位 4bit を 1 にする）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f0,R0L       ; h'f0 = b'11110000
        mov.b    R0L,@PCR1       ; P14〜P17（LED4〜7）を出力

        mov.b    #h'ef,R0L       ; 初期パターン：b'11101111（LED4 点灯）
loop:   mov.b    R0L,@PDR1       ; LED へ出力
        jsr      @timer          ; 約 0.1 秒待つ（ER0 は timer の中で保護される）
        shll.b   R0L             ; 左へ 1 ビット移動（空いた bit0 には 0 が入る）
        or.b     #h'0f,R0L       ; 下位 4bit を 1 にする（LED0〜2 は消灯のまま）
        cmp.b    #h'ff,R0L       ; 全部消灯（端を越えた）？
        bne      loop            ; まだなら続ける
        mov.b    #h'ef,R0L       ; 端を越えたら初期パターンへ戻る
        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
```

### asm03_led02.asm（8 灯・RAM に保存）

同じファイルが [src/asm03_led02.asm](src/asm03_led02.asm) にあります。

```asm
; asm03_led02.asm（想定ソース：8 灯の点灯パターンを RAM に保存し、PDR1 と PDR7 へ出力）
; LED8_DATA（FB80H）は点灯させたい bit を 1 にした正論理。01 → 02 → … → 80 → 01 …
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）
PCR7     .equ    h'ffea          ; ポート 7 の入出力設定
PDR7     .equ    h'ffda          ; ポート 7 のデータ（LED3 ＝ P70）
LED8_DATA .equ   h'fb80          ; RAM：8 灯の点灯パターン（点灯させたい bit を 1）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f7,R0L       ; h'f7 = b'11110111
        mov.b    R0L,@PCR1       ; P10〜P12・P14〜P17 を出力（P13 は存在しない）
        mov.b    #h'01,R0L
        mov.b    R0L,@PCR7       ; P70 を出力

        mov.b    #h'01,R0L       ; 初期パターン：LED0
        mov.b    R0L,@LED8_DATA  ; RAM に保存

loop:   mov.b    @LED8_DATA,R0L  ; 点灯パターンを読む
        not.b    R0L             ; NOT で反転して負論理に
        mov.b    R0L,@PDR1       ; PDR1 へ出力（P13 はない）
        shlr.b   R0L             ; 3 回右シフトし、
        shlr.b   R0L             ;   元の bit3 を bit0 へ移動して
        shlr.b   R0L
        mov.b    R0L,@PDR7       ;   PDR7 へ出力する（P70 ＝ LED3）
        jsr      @timer          ; 約 0.1 秒待つ

        mov.b    @LED8_DATA,R0L  ; 次のパターンを作る
        shll.b   R0L             ; 1 の位置を左へ移す
        bne      next            ; 0 でなければそのまま
        mov.b    #h'01,R0L       ; 80 の次（00）になったら初期パターンへ
next:   mov.b    R0L,@LED8_DATA  ; RAM に保存
        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
```

### asm03_led03.asm（8 灯・LED8_ON サブルーチン）

同じファイルが [src/asm03_led03.asm](src/asm03_led03.asm) にあります。

```asm
; asm03_led03.asm（想定ソース：LED8_ON サブルーチンを使って 8 灯を順次点灯）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）
PCR7     .equ    h'ffea          ; ポート 7 の入出力設定
PDR7     .equ    h'ffda          ; ポート 7 のデータ（LED3 ＝ P70）
LED8_DATA .equ   h'fb80          ; RAM：8 灯の点灯パターン（点灯させたい bit を 1）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f7,R0L       ; h'f7 = b'11110111
        mov.b    R0L,@PCR1       ; P10〜P12・P14〜P17 を出力（P13 は存在しない）
        mov.b    #h'01,R0L
        mov.b    R0L,@PCR7       ; P70 を出力

        mov.b    #h'01,R0L       ; 初期パターン：LED0
        mov.b    R0L,@LED8_DATA

loop:   jsr      @LED8_ON        ; LED8_DATA を LED へ出力
        jsr      @timer          ; 約 0.1 秒待つ
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; 1 の位置を左へ移す
        bne      next
        mov.b    #h'01,R0L       ; 端を越えたら初期パターンへ
next:   mov.b    R0L,@LED8_DATA
        bra      loop

; ---- LED8_ON：LED8_DATA（1 ＝ 点灯）を負論理にして PDR1 と PDR7 へ出力 ----
LED8_ON:
        push.l   ER0             ; 呼び出し元の ER0 を保護
        mov.b    @LED8_DATA,R0L  ; 点灯パターン（正論理）を読む
        not.b    R0L             ; 負論理に変換（点灯させる bit を 0 に）
        mov.b    R0L,@PDR1       ; LED0〜2・LED4〜7 へ（P13 はないので bit3 は端子に出ない）
        shlr.b   R0L             ; 3 回右シフトして、
        shlr.b   R0L             ;   元の bit3（LED3）を
        shlr.b   R0L             ;   bit0 へ移す
        mov.b    R0L,@PDR7       ; LED3（P70）へ
        pop.l    ER0
        rts

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
```

### 実習の解答：初期値・シフト・比較・繰返し・時間待ちの位置

| 確認する箇所 | asm03_led01（4 灯） | asm03_led02（8 灯） | asm03_led03（8 灯・サブルーチン） |
|---|---|---|---|
| **初期値** | `mov.b #h'ef,R0L`（LED4） | `mov.b #h'01,R0L` → LED8_DATA（LED0） | 同左 |
| **出力** | `mov.b R0L,@PDR1` | loop 内で NOT → PDR1、SHLR × 3 → PDR7 | `jsr @LED8_ON` |
| **時間待ち** | `jsr @timer`（約 0.1 秒） | `jsr @timer` | `jsr @timer` |
| **シフト命令** | `shll.b R0L` ＋ `or.b #h'0f,R0L` | `shll.b R0L` | `shll.b R0L` |
| **比較（端の判定）** | `cmp.b #h'ff,R0L` ／ `bne loop` | `bne next`（SHLL の結果が 0 か） | 同左 |
| **繰返し** | `bra loop` | `bra loop` | `bra loop` |

### 実習の解答：点灯の順番（シミュレーションで確認）

| ソース | PDR1 などへの出力 | 点灯する LED |
|---|---|---|
| asm03_led01 | EF → DF → BF → 7F → EF … | LED4 → LED5 → LED6 → LED7 → LED4 … |
| asm03_led02・03 | LED8_DATA ＝ 01 → 02 → … → 80 → 01 … | LED0 → LED1 → … → LED7 → LED0 …（LED3 は P70 で点灯） |

1 個あたり約 0.1 秒なので、4 灯は約 0.4 秒、8 灯は約 0.8 秒で 1 周します。

> **フォロー：timer の中で R0L が壊れないのはなぜか**
> asm03_led01 は点灯データを R0L に入れたまま `jsr @timer` を呼びます。timer は ER0（R0L を含む）を数え用に使いますが、最初に `push.l ER0`、最後に `pop.l ER0` で元に戻すので、戻ってきたとき R0L は呼ぶ前の値のままです。

---

## 12-8. 追加実習：逆方向・待ち時間の比較

| ソース | 内容 |
|---|---|
| asm03_led012・013 | 4 灯の逆方向（LED7 → LED4）の順次点灯。**NOT を使う方式**と **OR を使う方式**を比較する |
| ask_asm03_led03 | 順次点灯の部分コード。単独実行する完全なプログラムではない。asm03_led03 の該当部分と照合する |
| asm03_led03ex | TIME_DATA（FB81H）に 5 を保存し、時間待ちサブルーチンを 5 回繰り返す（約 0.5 秒を想定） |

既存プログラムを変更せず、処理の違いと実行結果を比較します。

### asm03_led012.asm（NOT を使う方式）

同じファイルが [src/asm03_led012.asm](src/asm03_led012.asm) にあります。

```asm
; asm03_led012.asm（想定ソース：4 灯を逆方向へ順次点灯 ── NOT を使う方式）
; 点灯させたい bit を 1 にした正論理データ（80 → 40 → 20 → 10）を右へシフトし、
; 出力の直前に NOT で負論理にする
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f0,R0L       ; h'f0 = b'11110000
        mov.b    R0L,@PCR1       ; P14〜P17（LED4〜7）を出力

        mov.b    #h'80,R0L       ; 初期パターン：b'10000000（LED7 を点灯させたい）
loop:   mov.b    R0L,R0H         ; 正論理データを R0H にコピー
        not.b    R0H             ; 負論理に反転（80 → 7F）
        mov.b    R0H,@PDR1       ; LED へ出力
        jsr      @timer          ; 約 0.1 秒待つ
        shlr.b   R0L             ; 右へ 1 ビット移動（80 → 40 → 20 → 10 → 08）
        cmp.b    #h'08,R0L       ; LED4 を越えた（bit3 に来た）？
        bne      loop
        mov.b    #h'80,R0L       ; 初期パターンへ戻る
        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
```

### asm03_led013.asm（OR を使う方式）

同じファイルが [src/asm03_led013.asm](src/asm03_led013.asm) にあります。

```asm
; asm03_led013.asm（想定ソース：4 灯を逆方向へ順次点灯 ── OR を使う方式）
; 負論理データ（7F → BF → DF → EF）をそのまま右へシフトし、
; 空いた bit7 と下位 4bit を OR 8FH で 1（消灯）にする
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f0,R0L       ; h'f0 = b'11110000
        mov.b    R0L,@PCR1       ; P14〜P17（LED4〜7）を出力

        mov.b    #h'7f,R0L       ; 初期パターン：b'01111111（LED7 点灯）
loop:   mov.b    R0L,@PDR1       ; LED へ出力
        jsr      @timer          ; 約 0.1 秒待つ
        shlr.b   R0L             ; 右へ 1 ビット移動（空いた bit7 には 0 が入る）
        or.b     #h'8f,R0L       ; bit7 と下位 4bit を 1 にする
        cmp.b    #h'ff,R0L       ; 全部消灯（端を越えた）？
        bne      loop
        mov.b    #h'7f,R0L       ; 初期パターンへ戻る
        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
```

### 実習の解答：NOT 方式と OR 方式の比較

| | asm03_led012（NOT 方式） | asm03_led013（OR 方式） |
|---|---|---|
| 動かすデータ | 正論理（点灯させたい bit ＝ 1）：80 → 40 → 20 → 10 | 負論理（出力する値そのもの）：7F → BF → DF → EF |
| シフトのあと | そのまま（空いた bit7 の 0 は「消灯」の意味） | `or.b #h'8f,R0L`：空いた bit7 と下位 4bit を 1（消灯）に |
| 出力の前 | R0H にコピーして `not.b` で負論理へ | 何もしない |
| 端の判定 | `cmp.b #h'08,R0L`（bit3 に来たら越えた） | `cmp.b #h'ff,R0L`（全部消灯になったら越えた） |
| 実行結果（PDR1） | 7F → BF → DF → EF → 7F … | 7F → BF → DF → EF → 7F …（**同じ**） |

どちらも LED7 → LED6 → LED5 → LED4 の順に点灯し、実行結果は同じです。

> **フォロー：OR 8FH の意味**
> 右シフトでは空いた **bit7** に 0 が入るので、bit7 を 1（消灯）に戻します。また EF（1110 1111）を右シフトすると 0111 0111 になり、LED4 の 0 が **bit3** に移ります。bit3（P13）は端子に出ませんが、残しておくと「全部 1 ＝ 端を越えた」の判定（CMP FFH）ができません。そこで bit7 と下位 4bit（bit3〜0）を 1 にする 1000 1111 ＝ **8FH** で OR します。

### ask_asm03_led03.asm（部分コード）と照合

同じファイルが [src/ask_asm03_led03.asm](src/ask_asm03_led03.asm) にあります。

```asm
; ask_asm03_led03.asm（演習用の部分コード：単独では実行できない）
; asm03_led03.asm の順次点灯の部分と照合し、空欄（????）を埋める
;
loop:   jsr      @????           ; (1) LED8_DATA を LED へ出力するサブルーチン
        jsr      @timer
        mov.b    @????,R0L       ; (2) 点灯パターンを読む RAM
        ????     R0L             ; (3) 1 の位置を左へ移す命令
        bne      next
        mov.b    #h'??,R0L       ; (4) 端を越えたときの初期パターン
next:   mov.b    R0L,@LED8_DATA
        bra      loop

LED8_ON:
        push.l   ER0
        mov.b    @LED8_DATA,R0L
        ????     R0L             ; (5) 負論理に変換する命令
        mov.b    R0L,@PDR1
        shlr.b   R0L
        shlr.b   R0L
        shlr.b   R0L
        mov.b    R0L,@????       ; (6) LED3（P70）のデータレジスタ
        pop.l    ER0
        rts
```

<details><summary>解答（asm03_led03 の該当部分）</summary>

| 空欄 | 答え | 理由 |
|---|---|---|
| (1) | `LED8_ON` | LED8_DATA を 2 ポートへ出力するサブルーチン |
| (2) | `LED8_DATA` | 点灯パターンを保存している RAM（FB80H） |
| (3) | `shll.b` | 1 の位置を左（LED0 → LED7 の向き）へ移す |
| (4) | `01` | 80 の次（00）になったら LED0 へ戻す |
| (5) | `not.b` | 点灯マスク（正論理）を負論理に変換 |
| (6) | `PDR7` | LED3（P70）はポート 7 |
</details>

### asm03_led03ex.asm（約 0.5 秒）

同じファイルが [src/asm03_led03ex.asm](src/asm03_led03ex.asm) にあります。

```asm
; asm03_led03ex.asm（想定ソース：TIME_DATA に 5 を保存し、timer を 5 回繰り返す ≒ 0.5 秒）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）
PCR7     .equ    h'ffea          ; ポート 7 の入出力設定
PDR7     .equ    h'ffda          ; ポート 7 のデータ（LED3 ＝ P70）
LED8_DATA .equ   h'fb80          ; RAM：8 灯の点灯パターン（点灯させたい bit を 1）
TIME_DATA .equ   h'fb81          ; RAM：時間待ちの残り回数

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f7,R0L       ; h'f7 = b'11110111
        mov.b    R0L,@PCR1       ; P10〜P12・P14〜P17 を出力（P13 は存在しない）
        mov.b    #h'01,R0L
        mov.b    R0L,@PCR7       ; P70 を出力

        mov.b    #h'01,R0L
        mov.b    R0L,@LED8_DATA

loop:   jsr      @LED8_ON
        jsr      @wait05         ; 約 0.5 秒待つ
        mov.b    @LED8_DATA,R0L
        shll.b   R0L
        bne      next
        mov.b    #h'01,R0L
next:   mov.b    R0L,@LED8_DATA
        bra      loop

; ---- wait05：timer を TIME_DATA 回（5 回）繰り返す ----
wait05: push.l   ER0
        mov.b    #d'5,R0L
        mov.b    R0L,@TIME_DATA  ; TIME_DATA（FB81H）に 5 を保存
W1:     jsr      @timer          ; 約 0.1 秒
        mov.b    @TIME_DATA,R0L
        dec.b    R0L             ; 残り回数を 1 減らす
        mov.b    R0L,@TIME_DATA
        bne      W1              ; 0 になるまで繰り返す
        pop.l    ER0
        rts

; ---- LED8_ON：LED8_DATA（1 ＝ 点灯）を負論理にして PDR1 と PDR7 へ出力 ----
LED8_ON:
        push.l   ER0             ; 呼び出し元の ER0 を保護
        mov.b    @LED8_DATA,R0L  ; 点灯パターン（正論理）を読む
        not.b    R0L             ; 負論理に変換（点灯させる bit を 0 に）
        mov.b    R0L,@PDR1       ; LED0〜2・LED4〜7 へ（P13 はないので bit3 は端子に出ない）
        shlr.b   R0L             ; 3 回右シフトして、
        shlr.b   R0L             ;   元の bit3（LED3）を
        shlr.b   R0L             ;   bit0 へ移す
        mov.b    R0L,@PDR7       ; LED3（P70）へ
        pop.l    ER0
        rts

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
```

### 実習の解答：待ち時間の比較

| ソース | 1 個あたりの待ち | 8 灯 1 周 |
|---|---|---|
| asm03_led03 | timer 1 回 ≒ **0.1 秒** | 約 0.8 秒 |
| asm03_led03ex | timer 5 回 ≒ **0.5 秒** | 約 4 秒 |

timer 1 回は 10 ＋ 6 ＋ 8 × 150000 ＋ 10 ＝ 1,200,026 ステート ≒ 0.1 秒（12 MHz）。asm03_led03ex は TIME_DATA を 5 → 4 → … → 0 と減らしながら timer を 5 回呼ぶので約 0.5 秒です（TIME_DATA の読み書きや JSR・RTS の分だけ、ごくわずかに長くなります）。

> **フォロー：回数を RAM に置く理由**
> 回数をレジスタに置くと、途中で呼ぶサブルーチンがそのレジスタを使ったときに値が壊れるおそれがあります（timer は ER0 を PUSH・POP で保護しているので今回は大丈夫ですが、保護しないサブルーチンもあり得ます）。RAM（TIME_DATA ＝ FB81H）に置けば、ほかのサブルーチンを呼んでも「あと何回か」が確実に残ります。

---

## 確認問題

**問1** P13 が存在しないため、LED3 はどのポートの何ビットにつながっていますか。

<details><summary>解答</summary>

**P70**（ポート 7 の **bit0**、PDR7）。CN10 の 1 番ピンです。
</details>

**問2** 4 灯の順次点灯で、7F を SHLL して OR 0FH すると何になりますか。そのとき asm03_led01 はどうしますか。

<details><summary>解答</summary>

7F（0111 1111）→ SHLL → FE（1111 1110）→ OR 0F → **FF**（全消灯）。`cmp.b #h'ff,R0L` で一致するので、初期パターン **EF** に戻します。
</details>

**問3** 8 灯の点灯マスク 80H を SHLL すると何になり、Z フラグはどうなりますか。

<details><summary>解答</summary>

**00H** になり、**Z ＝ 1** です。`bne next` は分岐せず、`mov.b #h'01,R0L` で初期パターンに戻ります。
</details>

**問4** LED8_DATA ＝ 20H のとき、PDR1 と PDR7（bit0）に出力される値を答えてください。

<details><summary>解答</summary>

NOT 20H ＝ **DFH** → PDR1（LED5 ＝ P15 が L で点灯）。DFH を 3 回右シフト ＝ 1BH（0001 1011）→ PDR7 の bit0 ＝ **1**（LED3 は消灯）。
</details>

**問5** PCR1 に H'F7 を書く理由を答えてください。

<details><summary>解答</summary>

H'F7 ＝ 1111 0111。LED をつなぐ P10〜P12・P14〜P17 を出力にし、存在しない P13（bit3）は 0 にするためです。
</details>

**問6** asm03_led012（NOT 方式）と asm03_led013（OR 方式）で、端を越えたことを判定する比較値はそれぞれいくつですか。

<details><summary>解答</summary>

NOT 方式：**08H**（正論理の 1 が bit3 に来たら越えた）。OR 方式：**FFH**（負論理データが全部 1 ＝ 全消灯になったら越えた）。
</details>

**問7** ポート 1 の LED に 2.7 kΩ を使うのはなぜですか。

<details><summary>解答</summary>

Vcc ＝ 3.3 V のとき、ポート 1（ポート 6 以外の出力端子）の L 側許容電流は 1 端子 **0.5 mA** までです。(3.3 − 2.0) V ÷ 0.5 mA ＝ 2.6 kΩ 以上が必要なので、2.7 kΩ（約 0.48 mA）を使います。
</details>

**問8** asm03_led03ex で、待ち時間を約 1 秒にするにはどこを変えればよいですか。

<details><summary>解答</summary>

wait05 の `mov.b #d'5,R0L` を **`#d'10`** にします（timer を 10 回 ≒ 1 秒）。
</details>

---

[← 前の章：条件分岐でスイッチを判定する](11_switch_branch.md) ｜ [目次](README.md) ｜ [次の章：複数のスイッチで LED を制御する →](13_multi_switch.md)
