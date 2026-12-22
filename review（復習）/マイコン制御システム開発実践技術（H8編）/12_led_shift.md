# 第12章　外付け LED とシフト命令

[← 前の章：条件分岐でスイッチを判定する](11_switch_branch.md) ｜ [目次](README.md) ｜ [次の章：複数のスイッチで LED を制御する →](13_multi_switch.md)

〜 外付け LED 4 灯・8 灯を、シフト命令で順番に点灯させる 〜

---

> **この章のソースについて**
> asm03_led01・012・013・02・03・03ex と ask_asm03_led03 は、配布されたプログラムをそのまま書き写したものです（コメントの明らかな誤字だけ直しています）。簡易シミュレータで点灯の順番を確認しました。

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
> H8/36064 のポート 1 には P13 がありません（P10〜P12・P14〜P17 の 7 本だけ）。8 個の LED を「LED0〜LED7 ＝ bit0〜bit7」と並べたいので、bit3 にあたる LED3 だけを P70 に回しています。このため、8 灯を出すときはポート 1 とポート 7 の **2 つのポートに分けて出力**します（12-6）。配布コードの末尾には、この並びが次のように図示されています。
>
> ```
> レジスタ  PDR17 PDR16 PDR15 PDR14 PDR70 PDR12 PDR11 PDR10
> LED         7     6     5     4     3     2     1     0
> ```

> **フォロー：CN10 の 1 番ピン**
> HEW 操作編の参考資料には、CN10 の 1 番ピンを P20 と書いた図がありました。テキスト④の割当て表と配布コード（PDR7 へ出力）では **P70** なので、LED3 は P70（PDR7 の bit0）として扱います。

---

## 12-2. 外付け LED 回路の準備

負論理 LED の原理は「**確認済み Vcc → 電流制限抵抗 → LED → GPIO**」です。GPIO が **L** のとき点灯します。

```
+3.3V（CN5-25）── 抵抗 R ── ▶|── 出力端子（CN10、LED ごとに別の端子）
                         A(+) K(−)
```

![外付け LED 8 灯の配線（CN10）](images/h50_led8_wiring.svg)

| 配線 | つなぐ場所 |
|---|---|
| 赤のジャンパ線 | CN5 の 25 番（+3V3）→ **上の＋レール**（GND は CN5 の 26 番 → 下の −レール） |
| 抵抗 **10 kΩ**（LED 1 個に 1 本） | 上の＋レール ↔ 各 LED の**アノード（A・長い足）と同じ列** |
| LED | アノードとカソードを**別の列**に挿す（図では溝をまたいで、A ＝ 上半分、K ＝ 下半分） |
| 信号線 | 各 LED の**カソード（K・短い足）の列** → 対応する CN10 の端子 |

全 LED で電源レールは共用しますが、**抵抗と信号線は共用しません**。

> **フォロー：抵抗が 10 kΩ になる理由（12-9 の計算のまとめ）**
> - 出力 L のときの電圧 VOL が 0.4 V 以下と保証されるのは **IOL ＝ 0.4 mA** の条件です（Vcc ＝ 3.3 V）。
> - 電流が流れ過ぎないよう、まず VF と VOL を 0 V と仮定して上限を見積もります：R ≧ 3.3 V ÷ 0.4 mA ＝ **8250 Ω**。
> - 8250 Ω 以上で入手しやすい値として **10 kΩ（茶・黒・橙・金）** を使います。このときの最大電流は 3.3 ÷ 10000 ＝ **0.33 mA**。
> - 実際は LED の VF（例 2.0 V）と VOL（最大 0.4 V）があるので、(3.3 − 2.0 − 0.4) ÷ 10000 ＝ **約 0.09 mA** しか流れません。**点灯が暗い可能性**があります。
>
> IOL ＝ 0.4 mA は VOL を保証する条件で、絶対最大定格ではありません（ハードウェアマニュアルの許容電流はポート 1 で 1 端子 0.5 mA）。10 kΩ は余裕をとった保守的な候補です。LED のデータシートにある IF ＝ 20 mA・30 mA は LED 側の値で、GPIO が流せる電流ではありません。もっと明るくしたいときは、トランジスタなどの駆動回路を使います。

> **フォロー：LED の向き**
> LED は向きのある部品です。アノード（A・足が長い）を＋レール側（抵抗側）、カソード（K・足が短い・ふちが平らな側）をマイコンの端子側にします。逆に挿すと、端子が L になっても電流が流れず点灯しません。

> **フォロー：配線の前に**
> 配線前はプログラムを停止し、デバッグ接続を解除して給電を止めます。供給電圧と抵抗を確認してから通電します。CN5 の **23 番（5V）・24 番（Vbat）へ誤接続しない**よう注意します。

---

## 12-3. 配線実習と LED 演習の対応

| シリーズ | 使う LED |
|---|---|
| asm02_led シリーズ（第9章） | 基板上の LED 2 個（P60・P64） |
| **asm03_led シリーズ（この章）** | **外付け LED 4 個または 8 個**（CN10） |

- 配線前に電源を切り、使用する端子・抵抗・電源を確認する。
- 実機の接続と配布コードのポート定義が一致することを確認する。

| レジスタ | アドレス | 配布コードでの設定 |
|---|---|---|
| PCR1 | H'FFE4 | **H'FF**（ポート 1 を全部出力。コメント：PDR1-4567 に LED を負論理接続） |
| PDR1 | H'FFD4 | LED0〜2・LED4〜7 のデータ |
| PCR7 | H'FFEA | **H'01**（PDR7 の 0 ビット目のみ出力 ＝ P70） |
| PDR7 | H'FFDA | LED3 のデータ（bit0） |
| LED8_DATA | H'FB80 | RAM（ユーザ用 FB80〜FF7F の 1 KB の先頭）に置く 8 ビットの点灯パターン |
| TIME_DATA | H'FB81 | asm03_led03ex で使う時間待ちの回数 |

> **フォロー：PCR1 ＝ H'FF でよいのか**
> P13 は存在しないので、bit3 に 1 を書いても何も起きません。4 灯演習（led01）でも PCR1 ＝ H'FF ですが、LED をつなぐのは P14〜P17 だけです。「設定されたポート全部に LED を付けるとは限らない」ので、使う bit はコメント・初期値・シフト処理から読み取ります（12-9）。

> **フォロー：PCR7 を H'01 にする理由（P74・P76 を出力にしない）**
> 配布コードの末尾には「ボード上で PDR7x が NMI に接続されているので、出力に設定するとその信号で NMI（ノンマスカブル割込み）がかかってしまう。よって入力に設定する必要がある」と書かれています（asm03_led02 では PDR76、asm03_led03・03ex では PDR74 と書かれています）。PCR7 ＝ 0000 0001 なら P70 だけが出力で、ほかはすべて入力のままなので安全です。なお P74 は第10章で見た基板内蔵 SW1 の端子でもあります。

---

## 12-4. シフト命令の具体的な記述方法

| 命令 | 動き | 例 |
|---|---|---|
| `SHLL.B R0L` | 左へ 1 ビット移動（**SH**ift **L**ogical **L**eft） | 0000 0001 → 0000 0010 |
| `SHLR.B R0L` | 右へ 1 ビット移動（**SH**ift **L**ogical **R**ight） | 1000 0000 → 0100 0000 |

論理シフトでは、**空いた位置に 0 が入ります**。押し出されたビットは C フラグに入ります。

![シフト命令と順次点灯のデータ](images/h51_shift.svg)

> **フォロー：シフトは 2 倍・2 分の 1**
> 左へ 1 ビットシフトすると値は 2 倍、右へ 1 ビットシフトすると 2 分の 1（余りは捨てる）になります。01 → 02 → 04 → … と「1 の位置が 1 つずつ動く」ので、LED を 1 個ずつ順番に点ける用途にぴったりです。

> **フォロー：シフトで Z フラグが変わる**
> SHLL・SHLR も、結果が 0 なら Z ＝ 1 になります。配布コードの 8 灯版は、80H を SHLL した 00H を `cmp.b #h'00,R0L` で調べて「左端にたどり着いたか」を判定しています。

---

## 12-5. 負論理 LED の順次点灯

| 方式 | データの並び | 作り方 |
|---|---|---|
| **4 灯（負論理データ）** | EF → DF → BF → 7F | SHLL のあと **OR 0FH** で下位 4bit を 1 にする |
| **8 灯（点灯マスク）** | 01 → 02 → 04 → 08 → 10 → 20 → 40 → 80 | **1 の位置を移す**。LED8_ON の中で **NOT** して負論理出力に変換 |

どちらも、端を越えると初期パターンへ戻ります。

> **フォロー：4 灯で OR 0FH が必要な理由**
> EF（1110 1111）を SHLL すると DE（1101 1110）になり、空いた bit0 に 0 が入ります。下位 4bit を OR 0FH で 1 にそろえて DF にしておかないと、7F の次（FE → FF）で「全部 1 ＝ 端を越えた」を CMP で判定できません（LED0〜2 はつないでいないので点灯への影響はありませんが、判定の値がずれます）。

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
| `mov.b R0L,@PDR1` | PDR1 へ出力する（P10・11・12・14・15・16・17）。P13 はない |
| `shlr.b R0L` × 3 | 3 回右シフトし、元の bit3 を bit0 へ移動 |
| `mov.b R0L,@PDR7` | PDR7 へ出力する。0 ビット目（P70）だけが反映される |

LED8_ON サブルーチンでは、PUSH・POP でレジスタを保護します（配布コードは ER0〜ER6 を全部退避し、逆順に復帰）。

![8 ビットの点灯データを 2 ポートへ出力](images/h52_two_ports.svg)

> **フォロー：LED8_ON がレジスタを全部退避する理由**
> 呼び出し元（loop）は、LED8_ON から戻った後も R0L の点灯パターンを使って `shll.b R0L` しています。LED8_ON の中で R0L を NOT・シフトで壊しても、最後に POP で元に戻すので問題ありません。配布コードは「定型」として ER0〜ER6 を全部退避しています（ER7 は SP なので触らない）。**LIFO なので、PUSH と逆の順（ER6 → ER0）で POP** します。

> **フォロー：RAM の領域確保（.section USER_DATA）**
> 配布コードの末尾の `.section USER_DATA,data,locate=h'FB80` で、FB80 番地以降をデータエリアとして確保しています。`.data.b h'55` はコメントアウトされていますが、「.data 命令で初期値を設定しなくても領域としては確保されている」という説明です。

---

## 12-7. 実習：4 灯・8 灯の順次点灯

> **配線図**：[付録 図 2](15_wiring_by_program.md#2-asm03_led01012013第12章)、[付録 図 3](15_wiring_by_program.md#3-asm03_led020303ex第12章)

| ソース | 内容 |
|---|---|
| asm03_led01 | P14〜P17 に対応する 4 灯を順次点灯 |
| asm03_led02 | 8 灯の点灯パターンを RAM に保存し、PDR1 と PDR7 へ出力する |
| asm03_led03 | LED8_ON サブルーチンを使って 8 灯を順次点灯する |

各コードで**初期値・シフト命令・比較・繰返し・時間待ち**の位置を確認します。外付け部品と接続が確認できた場合のみ実機で実施します。

### asm03_led01.asm（4 灯）

同じファイルが [src/asm03_led01.asm](src/asm03_led01.asm) にあります。

```asm
; asm03_led01.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
;PDR5、PDR6 の設定は残しておいても問題ない。

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
rest:   mov.b    #b'11101111,R0L ; PDR1 の初期値を設定
loop:   mov.b    R0L,@PDR1       ; PDR1 に点灯データを出力（LED を点灯）
        jsr      @timer1s        ; 1s 時間待ち
        SHLL.B   R0L             ; R0L のデータを左へ 1bit シフト
        or.b     #b'00001111,R0L ; R0L の下位 4bit を 1 でマスク
        cmp.b    #b'11111111,R0L ; b'11111111 と R0L を比較
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

timer1s:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .end
```

### asm03_led02.asm（8 灯・RAM に保存）

同じファイルが [src/asm03_led02.asm](src/asm03_led02.asm) にあります。

```asm
; asm03_led02.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
PCR7     .equ    H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7     .equ    H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保する。（70 行目の .section 命令で確保）

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #b'00000001,R0L ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続

rest:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
loop:   not.b    R0L             ; R0L のデータを反転
        mov.b    R0L,@PDR1       ; PDR1 の 7654*210 に点灯データを出力
                                 ; PDR13 がないので、PDR70 を代用する。
        SHLR.B   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト。
        SHLR.B   R0L             ; 出力したい 3bit 目のデータが 0bit 目に移動したので、
        SHLR.B   R0L             ; R0L のデータを PDR7 へ出力。
        MOV.B    R0L,@PDR7       ; PDR70 に R0L の 3bit 目にあったデータが出力される。

        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @LED8_DATA,R0L  ; 保全していた LED8_DATA のデータを取り出す。
        SHLL.B   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか?）
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

timer1s:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .section USER_DATA,data,locate=h'FB80   ; FB80 番地以降の領域を
                                                ; データエリアとして確保。
;       .data.b  h'55            ; .data 命令を用いて初期値を設定しなくても、
                                 ; 領域としては確保されている。
        .end

;ボード上で PDR76 が NMI に接続されているので、PDR76 を出力に設定すると、
;その瞬間に PDR76 に出力が得られ、その信号で NMI がかかってしまう。
;よって、PDR76 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;配線については、マイコンボードの配線図（回路図）を参照のこと。

;PDR1 と PDR7 を使って 8 ビット出力をする
;
;レジスタ □□□□■□□□
;          PPPPPPPP
;          DDDDDDDD
;          RRRRRRRR
;          11117111
;          76540210
;
;LED       ○○○○○○○○
;          76543210
```

### asm03_led03.asm（8 灯・LED8_ON サブルーチン）

同じファイルが [src/asm03_led03.asm](src/asm03_led03.asm) にあります。

```asm
; asm03_led03.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
PCR7     .equ    H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7     .equ    H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #b'00000001,R0L ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続

rest:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
loop:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか?）
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

timer1s:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .section USER_DATA,data,locate=h'FB80   ; FB80 番地以降の領域を
                                                ; データエリアとして確保。
;       .data.b  h'55            ; .data 命令を用いて初期値を設定しなくても、
                                 ; 領域としては確保されている。
        .end

;ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
;その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
;よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;配線については、マイコンボードの配線図（回路図）を参照のこと。

;PDR1 と PDR7 を使って 8 ビット出力をする
;
;レジスタ □□□□■□□□
;          PPPPPPPP
;          DDDDDDDD
;          RRRRRRRR
;          11117111
;          76540210
;
;LED       ○○○○○○○○
;          76543210
```

### 実習の解答：初期値・シフト・比較・繰返し・時間待ちの位置

| 確認する箇所 | asm03_led01（4 灯） | asm03_led02（8 灯） | asm03_led03（8 灯・サブルーチン） |
|---|---|---|---|
| **初期値** | rest：`#b'11101111`（EF ＝ LED4） | rest：`#b'00000001` → LED8_DATA（LED0） | 同左 |
| **出力** | `mov.b R0L,@PDR1` | loop：NOT → PDR1、SHLR × 3 → PDR7 | `jsr @LED8_ON` |
| **時間待ち** | `jsr @timer1s`（**約 1 秒**） | `jsr @timer1s` | `jsr @timer1s` |
| **シフト命令** | `SHLL.B R0L` ＋ `or.b #b'00001111,R0L` | `SHLL.B R0L`（LED8_DATA から取り出して） | `shll.b R0L` |
| **比較（端の判定）** | `cmp.b #b'11111111,R0L` | `cmp.b #h'00,R0L`（左端にたどり着いたか） | 同左 |
| **繰返し** | `bne loop` ／ 端なら `bra rest` | 同左 | 同左 |

### 実習の解答：点灯の順番（シミュレーションで確認）

| ソース | 出力 | 点灯する LED |
|---|---|---|
| asm03_led01 | PDR1 ＝ EF → DF → BF → 7F → EF … | LED4 → LED5 → LED6 → LED7 → LED4 … |
| asm03_led02・03 | LED8_DATA ＝ 01 → 02 → … → 80 → 01 … | LED0 → LED1 → … → LED7 → LED0 …（LED3 は P70 で点灯） |

1 個あたり約 1 秒（timer1s ＝ 0.1 秒の timer を 10 回）なので、4 灯は約 4 秒、8 灯は約 8 秒で 1 周します。

> **フォロー：timer1s と timer の関係**
> timer は 10 ＋ 6 ＋ 8 × 150000 ＋ 10 ＝ 1,200,026 ステート ≒ 0.1 秒（12 MHz）。timer1s は R0L を 10 から数え下げながら timer を 10 回呼ぶので約 1 秒です。timer1s・timer はどちらも ER0 を PUSH・POP で保護しているので、loop で R0L に入れている点灯データは壊れません。

> **フォロー：asm03_led02 の loop の 1 周目**
> loop の先頭は `not.b R0L` です。1 周目は rest で R0L ＝ 01 を入れた直後なのでそのまま使え、2 周目以降は直前の `SHLL.B R0L` の結果（LED8_DATA と同じ値）が R0L に残っているので、毎回 RAM から読み直さなくても正しく出力できます。

---

## 12-8. 追加実習：逆方向・待ち時間の比較

> **配線図**：[付録 図 2](15_wiring_by_program.md#2-asm03_led01012013第12章)、[付録 図 3](15_wiring_by_program.md#3-asm03_led020303ex第12章)

| ソース | 内容 |
|---|---|
| asm03_led012・013 | 4 灯の逆方向の順次点灯。**NOT を使う方式**と **OR を使う方式**を比較する |
| ask_asm03_led03 | 順次点灯の部分コード。単独実行する完全なプログラムではない。asm03_led03 の該当部分と照合する |
| asm03_led03ex | TIME_DATA（FB81H）に 5 を保存し、時間待ちサブルーチンを 5 回繰り返す（約 0.5 秒を想定） |

既存プログラムを変更せず、処理の違いと実行結果を比較します。2 本とも配線を変更せず、ビルド対象だけ変更して動作を比較します。

### asm03_led012.asm（NOT で反転して右へ移動）

同じファイルが [src/asm03_led012.asm](src/asm03_led012.asm) にあります。

```asm
; asm03_led012.asm  〜asm03_led01.asm の演習問題。右シフト 1〜
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
;PDR5、PDR6 の設定は残しておいても問題ない。

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
rest:   mov.b    #b'01111111,R0L ; PDR1 の初期値を設定
loop:   mov.b    R0L,@PDR1       ; PDR1 に点灯データを出力（LED を点灯）
        jsr      @timer1s        ; 1s 時間待ち
        not.b    R0L             ; R0L の全 bit を反転
        SHLR.B   R0L             ; R0L のデータを右へ 1bit シフト
        not.b    R0L             ; R0L の全 bit を反転
        cmp.b    #b'11110111,R0L ; b'11110111 と R0L を比較
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

timer1s:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .end
```

### asm03_led013.asm（OR で補正して右へ移動）

同じファイルが [src/asm03_led013.asm](src/asm03_led013.asm) にあります。

```asm
; asm03_led013.asm  〜asm03_led01.asm の演習問題。右シフト 2〜
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
;PDR5、PDR6 の設定は残しておいても問題ない。

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
rest:   mov.b    #b'01111111,R0L ; PDR1 の初期値を設定
loop:   mov.b    R0L,@PDR1       ; PDR1 に点灯データを出力（LED を点灯）
        jsr      @timer1s        ; 1s 時間待ち
        SHLR.B   R0L             ; R0L のデータを右へ 1bit シフト
        or.b     #b'10001111,R0L ; R0L の下位 4bit を 1 でマスクと同時に MSB に 1 をセット
        cmp.b    #b'11111111,R0L ; b'11111111 と R0L を比較
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

timer1s:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .end
```

### 実習の解答：NOT 方式と OR 方式の比較

| R0L の変化 | asm03_led012（NOT → SHLR → NOT） | asm03_led013（SHLR → OR 8FH） |
|---|---|---|
| 1 回目 | 7F → NOT 80 → SHLR 40 → NOT **BF** | 7F → SHLR 3F → OR 8F → **BF** |
| 2 回目 | BF → 40 → 20 → **DF** | BF → 5F → **DF** |
| 3 回目 | DF → 20 → 10 → **EF** | DF → 6F → **EF** |
| 4 回目 | EF → 10 → 08 → **F7** ＝ 比較値 → rest へ | EF → 77 → **FF** ＝ 比較値 → rest へ |
| 点灯順 | LED7 → LED6 → LED5 → LED4 → LED7 … | **同じ** |

| | asm03_led012 | asm03_led013 |
|---|---|---|
| 考え方 | 負論理データを NOT で正論理（点灯 ＝ 1）に戻してから SHLR し、また NOT で負論理へ | 負論理データのまま SHLR し、空いた bit7 と下位 4bit を OR で 1（消灯）に補正 |
| 端の判定 | `cmp.b #b'11110111,R0L`（F7：0 が bit3 ＝ 存在しない P13 に来た） | `cmp.b #b'11111111,R0L`（FF：全部 1） |
| 命令数（loop 内） | NOT・SHLR・NOT の 3 命令 | SHLR・OR の 2 命令 |

> **フォロー：OR 8FH（b'10001111）の意味**
> 右シフトでは空いた **bit7（MSB）** に 0 が入るので 1（消灯）に戻します。さらに、EF を右シフトすると LED4 の 0 が **bit3** に移るので、下位 4bit も 1 にそろえます。こうすると 4 灯を越えたとき全部 1（FF）になり、CMP で判定できます。コメントの「下位 4bit を 1 でマスクと同時に MSB に 1 をセット」はこのことです。

> **フォロー：NOT 方式の比較値が F7 になる理由**
> NOT 方式では、正論理の 1 が bit4 → bit3 と移ったところで止めます。bit3 は P13（存在しない）なので、負論理に戻した値 1111 0111 ＝ **F7** が「LED4 を越えた」印になります。

### ask_asm03_led03.asm（部分コード）と照合

同じファイルが [src/ask_asm03_led03.asm](src/ask_asm03_led03.asm) にあります。

```asm
; ask_asm03_led03.asm（部分コード：単独でビルド・実行しない）
;
rest:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
loop:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか?）
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット
```

### 実習の解答：asm03_led03 との照合

| ask の行 | asm03_led03 の該当行 | 内容 |
|---|---|---|
| rest：`mov.b #b'00000001,R0L` ／ `mov.b R0L,@LED8_DATA` | 36〜37 行 | 初期値 01（LED0）を LED8_DATA に保存 |
| loop：`jsr @LED8_ON` | 38 行 | 呼び出し先 LED8_ON は完成版の 55〜61 行（NOT → PDR1、SHLR × 3 → PDR7） |
| `jsr @timer1s` | 39 行 | 約 1 秒待つ |
| `shll.b R0L` 〜 `bra rest` | 40 行以降 | 1 の位置を左へ。00 になったら rest |

部分コードには **PCR1・PCR7 の設定（31〜34 行）、LED8_ON、timer1s・timer の本体、.equ の定義がない**ので、単独ではビルドも実行もできません。端子は完成版と同じ 8 灯の接続で、抵抗の下限も同じく R ≧ 3.3 V ÷ 0.4 mA ＝ **8250 Ω** です。動作は完成版で観察します。

### asm03_led03ex.asm（待ち時間変更）

同じファイルが [src/asm03_led03ex.asm](src/asm03_led03ex.asm) にあります。

```asm
; asm03_led03ex.asm
;タイマサブルーチンを、任意に時間が変更できる形にする。
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
PCR7     .equ    H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7     .equ    H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
TIME_DATA .equ   H'FB81
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #b'00000001,R0L ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続

rest:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
loop:   jsr      @LED8_ON
        mov.b    #d'5,R0L        ; 0.5 秒の時間待ちをしたい
        mov.b    R0L,@TIME_DATA  ; 時間データを TIME_DATA にセット
        jsr      @timer_val      ; 任意時間待ち
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか?）
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

timer_val:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを任意の回数繰返す。
        mov.b    @TIME_DATA,R0L  ; 任意の回数：TIME_DATA
T_val:  jsr      @timer
        dec.b    R0L
        bne      T_val
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .section USER_DATA,data,locate=h'FB80   ; FB80 番地以降の領域を
                                                ; データエリアとして確保。
;       .data.b  h'55            ; .data 命令を用いて初期値を設定しなくても、
                                 ; 領域としては確保されている。
        .end

;ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
;その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
;よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;配線については、マイコンボードの配線図（回路図）を参照のこと。

;PDR1 と PDR7 を使って 8 ビット出力をする
;
;レジスタ □□□□■□□□
;          PPPPPPPP
;          DDDDDDDD
;          RRRRRRRR
;          11117111
;          76540210
;
;LED       ○○○○○○○○
;          76543210
```

### 実習の解答：待ち時間の比較

| ソース | 待ちのサブルーチン | 1 個あたり | 8 灯 1 周 |
|---|---|---|---|
| asm03_led03 | timer1s（timer を 10 回） | 0.1 秒 × 10 ＝ **約 1 秒** | 約 8 秒 |
| asm03_led03ex | timer_val（timer を TIME_DATA 回 ＝ 5 回） | 0.1 秒 × 5 ＝ **約 0.5 秒** | 約 4 秒 |

変わったのは **loop の中の `mov.b #d'5,R0L` ／ `mov.b R0L,@TIME_DATA` ／ `jsr @timer_val`** と、timer_val（`mov.b @TIME_DATA,R0L` で回数を読み、timer を呼ぶ回数を変えられる）です。電圧や端子ではなく待ち時間が変わる演習なので、配線は変更しません。

> **フォロー：「任意に時間が変更できる形」とは**
> timer1s は回数 10 が中に書き込まれていますが、timer_val は回数を TIME_DATA（RAM）から読みます。呼ぶ前に TIME_DATA へ 5 を書けば約 0.5 秒、20 を書けば約 2 秒、と呼び出し側で時間を決められます。R0L は 8 ビットなので、最大 255 回（約 25.5 秒）まで指定できます（0 を書くと dec.b で FF になり 256 回）。

---

## 12-9. 配線実習のヒントと解答

### asm03_led01 ① 使用端子と正負論理

**1 出力か入力か**　26 行の FF を 2 進数にすると **1111 1111**。27 行の書込み先は PCR1 で、PCR は 1 ＝ 出力なので、**ポート 1 は全部出力**です。

**2 実際に使う bit**　27 行のコメント「PDR1-4567 に LED を負論理接続」、28 行の初期値 EF、31〜33 行（SHLL・OR 0F・CMP FF）から、使うのは **bit4〜7** です。

| bit 番号 | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| 28 行の値（EF） | 1 | 1 | 1 | **0** | 1 | 1 | 1 | 1 |
| 点灯？ | × | × | × | **○** | — | — | — | — |

（bit3〜0 は LED をつないでいない）

**3 負論理を判断**　28 行の 0 は bit4 だけで、29 行では反転せずそのまま PDR1 に書きます。**点灯は 0**（負論理）。4 灯の変化は EF → DF → BF → 7F なので、0 の位置は **bit4 → bit5 → bit6 → bit7** の順に動きます。

**4 端子に読み替える**

| LED | 4 | 5 | 6 | 7 |
|---|---|---|---|---|
| 信号 | P14 | P15 | P16 | P17 |
| CN10 | 5 | 4 | 3 | 2 |

### asm03_led01 ② 4 灯の DC 特性・配線

**5 データシートの出力特性を読む**（H8/36064 ハードウェアマニュアル 表 21.2(1) 21-6）

| 項目・記号 | 適用端子（対象部分） | 測定条件 | Min | Max | 3.3 V で使うか |
|---|---|---|---|---|---|
| 出力 High VOH | P10〜P12、P14〜P17、P70〜P72 | Vcc 4.0〜5.5 V・−IOH 5.0 mA | Vcc − 1.0 | — | ×（4.0 V 以上の条件） |
| 出力 High VOH | 同じ端子のまとまり | −IOH 0.1 mA | **Vcc − 0.5** | — | **○** |
| 出力 Low VOL | P10〜P12、P14〜P17、P70〜P72 | Vcc 4.0〜5.5 V・IOL 1.6 mA | — | 0.6 V | ×（4.0 V 以上の条件） |
| 出力 Low VOL | 同じ端子のまとまり | IOL 0.4 mA | — | **0.4 V** | **○** |

- 行の選択：VOH は **0.1 mA**、VOL は **0.4 mA** の行を使う（Vcc 4.0〜5.5 V の行は 3.3 V に適用できない）。
- 規格値と計算：VOH の Min ＝ 3.3 − **0.5** ＝ **2.8 V**。VOL の Max は **0.4 V**。端子に流れ込む電流 IOL は **0.4 mA**。

**6 抵抗値を計算する**　点灯時の電流 I ＝ (Vcc − VF − VOL) ÷ R。

| 計算 | 式 | 結果 |
|---|---|---|
| 抵抗の下限（VF・VOL ＝ 0 V と仮定） | R ≧ 3.3 ÷ 0.0004 | **8250 Ω** |
| 10 kΩ 候補での最大電流 | 3.3 ÷ 10,000 × 1000 | **0.33 mA**（IOL 0.4 mA 以下 ✓） |
| LED の電圧を考慮（VF ＝ 2.0 V、VOL ＝ 0.4 V） | (3.3 − 2.0 − **0.4**) ÷ 10000 × 1000 | **0.09 mA** |

**7 回路を作る**　電源は CN5-25（+3.3 V）、GND は CN5-26。

| 対象 | 電源側 | 各 LED 専用 | LED の向き | 出力側 |
|---|---|---|---|---|
| LED4 | +3.3 V | 抵抗 1 本 | A → K | CN10-**5** |
| LED5 | +3.3 V | 抵抗 1 本 | A → K | CN10-**4** |
| LED6 | +3.3 V | 抵抗 1 本 | A → K | CN10-**3** |
| LED7 | +3.3 V | 抵抗 1 本 | A → K | CN10-**2** |

**電気的な理由**　出力 **0** のとき端子は VOL ≦ 0.4 V（≒ 0 V）なので、+3.3 V → 抵抗 → LED → 端子 の向きに電圧がかかり **LED に電流が流れて点灯**します。出力 **1** のとき端子は VOH ≧ 2.8 V（≒ 3.3 V）なので、抵抗と LED の両端の電圧差は 0.5 V 以下になり、LED の VF（約 2 V）に届かず**電流は流れません（消灯）**。

**8 動作確認**　予想した点灯順：**LED4 → LED5 → LED6 → LED7**（約 1 秒ごと、くり返し）。出力が Low の端子をテスターで測ると約 0 V（0.4 V 以下）、ほかの消灯している LED の端子は約 3.3 V です。

### asm03_led012 ／ asm03_led013

- 端子・方向：26〜27 行は led01 と同じ（PCR1 ＝ FF、コメント PDR1-4567）。使用端子は **P14〜P17**。28 行の初期値 0111 1111 の最初の 0 は **bit7**（LED7 から始まる）。
- 論理と移動（led012）：0111 1111 → NOT → 1000 0000 → SHLR → 0100 0000 → NOT → **1011 1111**（BF）。0 は bit7 → bit6 と右へ動くので、点灯順は **LED7 → LED6 → LED5 → LED4**。
- 論理と移動（led013）：0111 1111 → SHLR → 0011 1111 → OR 1000 1111 → **1011 1111**（BF）。led012 と**同じ点灯順**。
- DC・回路：端子が led01 と同じ P14〜P17 なので、21-6 の行・測定条件・規格値も同じ（VOH ≧ 2.8 V、VOL ≦ 0.4 V、IOL 0.4 mA、R ≧ 8250 Ω）。**led01 の 4 灯の回路をそのまま使え、回路変更は不要**です。

### asm03_led02 ① 8 灯の使用端子を導く

**1 PCR1 と PCR7**　PCR1 ＝ **H'FF**（ポート 1 を全部出力）、PCR7 ＝ **b'00000001**（1 は bit0 だけ ＝ **P70 だけ出力**）。ほかのポート 7 の端子（P74 など）を出力にしないのは、末尾コメントのとおり **NMI に接続されていて、出力にした瞬間に NMI がかかってしまう**ため。

**2 出力の行**　39 行 → **PDR1**、43 行 → **PDR7**。32 行のコメントは「PDR1-4567」のままですが、ポート 1 に **bit3（P13）は存在しない**ので、40 行のコメントのとおり **PDR70（P70）を代用**します。

**3 RAM の値と正負論理**　36〜37 行の初期値は 0000 0001（1 は bit0）。38 行の NOT で 1111 1110 になり、39 行で P10 だけが 0 → **LED0 が点灯**（負論理：0 ＝ 点灯）。

**4 LED3 のデータが P70 へ移ることを確認**

| 処理 | 見る値 | 確認結果 |
|---|---|---|
| LED8_DATA（例） | 0000 1000 | bit3 ＝ 1（点灯指定） |
| 38 行 NOT | **1111 0111** | 出力用の 0 へ反転 |
| 39 行 PDR1 出力 | P13 がないため **bit3 の 0 はどの端子にも出ない**（LED0〜2・4〜7 は 1 で消灯） | 使う bit だけ見る |
| 40〜42 行 SHLR × 3 | **0001 1110** | bit3 が bit0 に移る |
| 43 行 PDR7 出力 | bit0 ＝ **0**、P70 の状態 **L（LED3 点灯）** | PCR7 の bit0 のみ出力 |

**5 信号名と番号を対応**

| LED | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 信号 | P10 | P11 | P12 | **P70** | P14 | P15 | P16 | P17 |
| CN10 | 8 | 7 | 6 | **1** | 5 | 4 | 3 | 2 |

### asm03_led02 ② 8 灯の DC 特性・配線

**6 増えた端子も同じ DC 特性になるか**　表 21.2(1) の適用端子は「P10〜P12、P14〜P17、P70〜P72」で、増えた P10〜P12・P70 も**同じ行**に入ります。

- 行の選択：VOH **0.1 mA**、VOL **0.4 mA**。
- 規格値と計算：VOH ＝ 3.3 − 0.5 ＝ **2.8 V**、VOL の Max ＝ **0.4 V**、IOL ＝ **0.4 mA**。
- 抵抗の確認：R ≧ 3.3 ÷ 0.0004 ＝ **8250 Ω**。10 kΩ 候補の最大電流 ＝ **0.33 mA**。8 灯同時に点灯させる別演習では合計 0.33 × 8 ≒ **2.64 mA**（ポート 6 等以外の L 側許容電流の総和 20 mA に対して十分小さい）。

**7 4 灯を 8 灯に拡張する**

| 対象 | 電源側 | 各 LED 専用 | LED の向き | 出力側 |
|---|---|---|---|---|
| LED0 | +3.3 V | 抵抗 1 本 | A → K | CN10-**8** |
| LED1 | +3.3 V | 抵抗 1 本 | A → K | CN10-**7** |
| LED2 | +3.3 V | 抵抗 1 本 | A → K | CN10-**6** |
| LED3 | +3.3 V | 抵抗 1 本 | A → K | CN10-**1** |

既存の LED4〜7 はそのまま残し、LED0〜3 を 4 組追加します。LED0〜2 はポート 1、LED3 はポート 7 に接続します。P10・P12 は拡張基板のモータ制御にも使われるため、競合がないか確認します。

**8 動作確認**　36 行の初期値と 47 行の SHLL、38 行の NOT から、点灯順は **LED0 → LED1 → LED2 → LED3 → LED4 → LED5 → LED6 → LED7**（約 1 秒ずつ、1 つずつ）。LED3 の点灯を他の LED と比較し、P70 への出力を確認します。

### asm03_led03 ／ ask_asm03_led03

1. 端子・入出力：31〜34 行の設定値は led02 と同じ（PCR1 ＝ FF、PCR7 ＝ 01）。38 行の LED8_ON（55〜61 行）の出力先は **PDR1 と PDR7 の 2 つ**。p.2 の割当てにより、元の bit3 は **P70（LED3）**の信号になる。
2. 負論理：36 行の初期値 0000 0001 に 56 行の NOT → 1111 1110。57 行で PDR1 の bit0（P10）が 0 → **LED0 が点灯**。P70 には 1111 1110 を 3 回右シフトした 0001 1111 の bit0 ＝ 1 → LED3 は消灯。
3. DC・配線：21-6 の適用端子・測定条件・VOL Max ／ IOL・VOH Min は led02 と同じ。8 灯の配線は**変更不要**。
4. 動作：led02 と同様の順次点灯（LED0 → … → LED7）。出力処理を LED8_ON にまとめても実機の動作は変わらない。
5. ask_asm03_led03：4 行の呼び出し先 LED8_ON と PCR 設定は**部分コードの中にはない**（完成版の 31〜34 行・55〜61 行）。DC は完成版の 8 灯と同じで、R ≧ 3.3 ÷ 0.0004 ＝ **8250 Ω**。部分コードは単独でビルド・実行しない。

### asm03_led03ex 待ち時間変更

1. 信号と方向：PCR1 ＝ FF、PCR7 ＝ 01、LED8_ON の PDR1 ／ PDR7 への書込みは led03 と同じ。出力の信号名も同じ（P10〜P12・P14〜P17・P70）。
2. 正負論理：60 行の NOT の前後で、LED8_DATA ＝ 01H → FEH。0 になるのは **bit0（P10 ＝ LED0）**。43〜45 行（SHLR × 3）で bit3 の値が bit0 へ移り P70 に出る。
3. DC 特性：led03 と同じ行（VOH **0.1 mA**・VOL **0.4 mA**、3.3 − 0.5 ＝ **2.8 V**、VOL **0.4 V**、IOL **0.4 mA**）。抵抗の下限も同じ式で計算できる（**8250 Ω**）ので、**8 灯配線を維持**できる。
4. 待ち時間：40〜42 行で TIME_DATA に **5** が入る。78〜81 行で timer を 5 回呼ぶので、0.1 秒 × 5 ＝ **0.5 秒**。led03（約 1 秒）の半分の間隔で点灯が移る。

---

## 確認問題

**問1** P13 が存在しないため、LED3 はどのポートの何ビットにつながっていますか。

<details><summary>解答</summary>

**P70**（ポート 7 の **bit0**、PDR7）。CN10 の 1 番ピンです。
</details>

**問2** asm03_led01 で、7F を SHLL して OR 0FH すると何になりますか。そのときプログラムはどうしますか。

<details><summary>解答</summary>

7F（0111 1111）→ SHLL → FE → OR 0F → **FF**。`cmp.b #b'11111111,R0L` で一致するので `bne loop` は分岐せず、`bra rest` で初期値 **EF** に戻ります。
</details>

**問3** asm03_led012 で、R0L ＝ DF のとき次に PDR1 へ書く値を求めてください。

<details><summary>解答</summary>

DF → NOT → 20 → SHLR → 10 → NOT → **EF**（LED4 点灯）。
</details>

**問4** LED8_DATA ＝ 20H のとき、PDR1 と PDR7（bit0）に出力される値を答えてください。

<details><summary>解答</summary>

NOT 20H ＝ **DFH** → PDR1（LED5 ＝ P15 が L で点灯）。DFH を 3 回右シフト ＝ 1BH（0001 1011）→ PDR7 の bit0 ＝ **1**（LED3 は消灯）。
</details>

**問5** PCR7 を H'01 にして、P74・P76 などを出力にしないのはなぜですか。

<details><summary>解答</summary>

ボード上でそれらの端子が **NMI に接続されている**ため、出力に設定するとその瞬間の出力信号で NMI（マスクできない割込み）がかかってしまうからです。LED3 に使う P70 だけを出力にします。
</details>

**問6** 外付け LED の抵抗の下限を、VOL の保証条件 IOL ＝ 0.4 mA から求めてください（VF・VOL は 0 V と仮定）。10 kΩ にしたときの最大電流も答えてください。

<details><summary>解答</summary>

R ≧ 3.3 V ÷ 0.4 mA ＝ **8250 Ω**。10 kΩ のとき 3.3 ÷ 10000 ＝ **0.33 mA**。
</details>

**問7** 出力が 1（H）のとき LED が点灯しない理由を、VOH を使って説明してください。

<details><summary>解答</summary>

H のとき端子は VOH ≧ 2.8 V（≒ 3.3 V）なので、+3.3 V との差は 0.5 V 以下しかなく、LED の VF（約 2 V）に届かないため電流が流れません。
</details>

**問8** asm03_led03ex で、待ち時間を約 2 秒にするにはどこを変えればよいですか。

<details><summary>解答</summary>

loop の `mov.b #d'5,R0L` を **`#d'20`** にします（TIME_DATA ＝ 20 → timer を 20 回 ≒ 2 秒）。
</details>

---

[← 前の章：条件分岐でスイッチを判定する](11_switch_branch.md) ｜ [目次](README.md) ｜ [次の章：複数のスイッチで LED を制御する →](13_multi_switch.md)
