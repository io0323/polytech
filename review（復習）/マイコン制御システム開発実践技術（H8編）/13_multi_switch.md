# 第13章　複数のスイッチで LED を制御する

[← 前の章：外付け LED とシフト命令](12_led_shift.md) ｜ [目次](README.md) ｜ [次の章：割込み処理 →](14_interrupt.md)

〜 8 個の SW を読み、LED の移動方向や点灯パターンを切り替える 〜

---

> **この章のソースについて**
> asm04_sw01〜04 の全文は配布資料に載っていないため、第12章の LED8_ON・timer を使った**想定ソース**です。資料に載っている SW_SCAN の命令列はそのまま使っています。動作は簡易シミュレータで確認していますが、HEW でのビルドは未確認です。

## 13-1. 複数 SW の信号割当て

| 演習用名称 | CPU 側信号 | CPU 基板 CN5 | ビット |
|---|---|---|---|
| SW0 | P50 | 16 ピン | PDR5 の bit0 |
| SW1 | P51 | 15 ピン | PDR5 の bit1 |
| SW2 | P52 | 14 ピン | PDR5 の bit2 |
| SW3 | P53 | 13 ピン | PDR5 の bit3 |
| SW4 | P54 | 12 ピン | PDR5 の bit4 |
| SW5 | P55 | 11 ピン | PDR5 の bit5 |
| SW6 | **P66** | **8 ピン** | **PDR6 の bit6** |
| SW7 | **P67** | **7 ピン** | **PDR6 の bit7** |

- 負論理入力（押すと 0）を想定します。
- **使う SW の数による割当て**：SW を **2 個**使う場合は **SW0・SW2**、**3 個**使う場合は **SW0・SW1・SW2** を使います。

| 使う SW の数 | 使う SW | 信号 | CN5 のピン | 使う実習 |
|---|---|---|---|---|
| 2 個 | SW0・SW2 | P50・P52 | 16・14 | asm04_sw01（方向切替え）、第10・11章の asm02_sw01〜04 |
| 3 個 | SW0・SW1・SW2 | P50・P51・P52 | 16・15・14 | asm04_sw01ex（SW0 で右方向、SW2 で左方向、SW1 で全消灯） |
| 8 個 | SW0〜SW7 | P50〜P55・P66・P67 | 16〜11・8・7 | asm04_sw02〜04 |

> **フォロー：2 個・3 個のときに SW0〜SW2 を使う理由**
> SW0〜SW2（P50〜P52）は CN5 の 16・15・14 番で隣り合っていて、第10章で配線した SW0・SW2 に SW1（15 番）を足すだけで 3 個になります。また、P54・P55 は拡張基板のモータ制御にも使われるので、少ない数で足りる実習では避けておくと安全です。
- **P54・P55・P66・P67 は拡張基板のモータ制御にも使われます**。接続点、競合、プルアップを事前に確認します。

![8 個の SW の配線（CN5）](images/h53_sw8_wiring.svg)

> **フォロー：SW6・SW7 がポート 6 にある理由**
> P56・P57 は H の出力電圧が低く（3.3 V 時 1.3 V 以上しか保証されない）、内蔵プルアップもない特殊な端子です（第10章の DC 特性）。そのため SW6・SW7 はポート 6 の P66・P67 に割り当てられています。この結果、8 個の SW は**PDR5 と PDR6 の 2 つのポート**に分かれるので、判定も 2 回に分けるか（asm04_sw02）、1 バイトにまとめる（asm04_sw03 の SW_SCAN）必要があります。

> **フォロー：プルアップと PCR6**
> 8 個とも第10章と同じく **4.7 kΩ** で上の＋レールへプルアップし、SW の反対側を下の −レール（GND）へつなぎます。ポート 6 にはプルアップ MOS がないので、SW6・SW7 の外付け抵抗は必須です。また、P66・P67 を入力にするため PCR6 の bit6・7 は 0 にします。想定ソースでは PCR6 ＝ H'00 として、内蔵 LED（P60・P64）は使いません。

> **フォロー：LED と SW を同じボードに組むとき**
> この章の実習は、第12章の外付け LED 8 灯（CN10）と、この章の SW 8 個（CN5）を同時に使います。EIC-102B は 63 列あるので、例えば左半分に SW（4 列 × 8 個）、右半分に LED（3 列 × 8 個）を並べると収まります。電源は上の＋レール（25 番）、GND は下の −レール（26 番）で共通です。

---

## 13-2. 実習：SW で LED の移動方向を切り替える（asm04_sw01）

> **配線図**：[付録 図 4](15_wiring_by_program.md#4-asm04_sw01第13章)

- asm04_sw01：**SW0 で右方向、SW2 で左方向**へ順次点灯。待ち処理の後に反対側の SW を確認する。
- **マスク 05H**（bit0・bit2）で単独押下を比較するため、両方同時押しは通常の方向選択に一致しない。

> **フォロー：配布資料からの変更点**
> テキスト⑤のスライドでは「SW0 と SW4」「マスク 11H」となっていますが、SW を 2 個使う場合の割当て（SW0・SW2）に合わせて、ここでは（asm04_sw01ex も同じく） **SW2（P52・bit2）** を使い、マスクを **05H**（0000 0101）にしています。考え方は同じで、残すビットの位置が bit4 から bit2 に変わるだけです（第10章 10-8 の AND 05H の表と同じ値になります）。

| 状態 | AND 05H の結果 | 動き |
|---|---|---|
| SW0 のみ ON | **04H** | 右方向（LED7 → LED0 の向き） |
| SW2 のみ ON | **01H** | 左方向（LED0 → LED7 の向き） |
| 両方 ON | 00H | どちらにも一致しない |
| 両方 OFF | 05H | どちらにも一致しない（今の動きを続ける） |

### asm04_sw01.asm

同じファイルが [src/asm04_sw01.asm](src/asm04_sw01.asm) にあります。

```asm
; asm04_sw01.asm（想定ソース：SW0 で右方向、SW2 で左方向へ 8 灯を順次点灯）
; SW0 ＝ P50（bit0）、SW2 ＝ P52（bit2）、負論理。マスク 05H で単独押下を比較する
;   AND 05H の結果：SW0 のみ ON ＝ 04H、SW2 のみ ON ＝ 01H、両方 ON ＝ 00H、両方 OFF ＝ 05H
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
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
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
        mov.b    #h'c0,R0L       ; h'c0 = b'11000000
        mov.b    R0L,@PCR5       ; P50〜P55 を入力（SW0〜SW5）
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR6       ; ポート 6 を全部入力（P66・P67 ＝ SW6・SW7）
        mov.b    #h'01,R0L       ; 初期パターン：LED0
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON

loop:   mov.b    @PDR5,R0L       ; SW の状態を読む
        and.b    #h'05,R0L       ; SW0（bit0）と SW2（bit2）だけ残す
        cmp.b    #h'04,R0L       ; SW0 のみ ON？
        beq      right
        cmp.b    #h'01,R0L       ; SW2 のみ ON？
        beq      left
        bra      loop            ; どちらでもない（同時押しを含む）→ 待ち続ける

right:  jsr      @LED8_ON        ; ---- 右方向（LED7 → LED0 の向き） ----
        jsr      @timer
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; 1 の位置を右へ
        bne      r_save
        mov.b    #h'80,R0L       ; 右端を越えたら LED7 から
r_save: mov.b    R0L,@LED8_DATA
        mov.b    @PDR5,R0L       ; 待ち処理の後に反対側（SW2）を確認
        and.b    #h'05,R0L
        cmp.b    #h'01,R0L       ; SW2 のみ ON？
        beq      left            ; → 左方向へ切り替え
        bra      right

left:   jsr      @LED8_ON        ; ---- 左方向（LED0 → LED7 の向き） ----
        jsr      @timer
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; 1 の位置を左へ
        bne      l_save
        mov.b    #h'01,R0L       ; 左端を越えたら LED0 から
l_save: mov.b    R0L,@LED8_DATA
        mov.b    @PDR5,R0L       ; 待ち処理の後に反対側（SW0）を確認
        and.b    #h'05,R0L
        cmp.b    #h'04,R0L       ; SW0 のみ ON？
        beq      right           ; → 右方向へ切り替え
        bra      left

; ---- LED8_ON：asm03_led03.asm と同じ（全レジスタを退避・復帰） ----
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

```mermaid
flowchart TD
    A["loop：PDR5 AND 05H"] -->|"04H（SW0）"| R["right：表示 → 0.1 秒 → SHLR"]
    A -->|"01H（SW2）"| L["left：表示 → 0.1 秒 → SHLL"]
    A -->|"それ以外"| A
    R --> RC{"待ちの後に<br>SW2 のみ ON？"}
    RC -->|"はい"| L
    RC -->|"いいえ"| R
    L --> LC{"待ちの後に<br>SW0 のみ ON？"}
    LC -->|"はい"| R
    LC -->|"いいえ"| L
```

> **フォロー：この流れ図の読み方（ソースとの対応）**
> - ひし形（◇）は判定で、ソースの `cmp.b` ＋ `beq` に当たります。loop の「04H（SW0）」「01H（SW2）」は `cmp.b #h'04,R0L` ／ `beq right`、`cmp.b #h'01,R0L` ／ `beq left` です。
> - 「それ以外」で A に戻る矢印は、どちらにも一致しなかったときの `bra loop` です（両方 OFF の 05H、両方 ON の 00H）。
> - right・left の四角は「LED8_ON で表示 → timer で待つ → シフト」、その後のひし形が「待ち処理の後に反対側の SW を確認」する部分です。いいえのときは自分自身（right なら right）に戻り、同じ向きに動き続けます。

### 実習の解答（シミュレーションで確認）

| 操作 | LED8_DATA の変化 |
|---|---|
| 起動 | 01（LED0 点灯）のまま SW を待つ |
| SW0 を押す | 80 → 40 → 20 → 10 → 08 → 04 → 02 → 01 → 80 …（右方向、離しても続く） |
| 右方向の途中で SW2 を押す | その場から 80 → 01 → 02 → 04 …（左方向へ切り替わる） |
| SW0 と SW2 を同時に押す | AND 05H ＝ 00H で一致せず、何も起きない |

> **フォロー：「待ち処理の後に」確認する意味**
> right・left の中で SW を見るのは、表示と約 0.1 秒の待ちが終わった後の 1 回だけです。待ちの最中に反対側の SW を押してすぐ離すと見逃します（第11章 asm02_sw04 と同じ）。方向を変えたいときは、少し長め（0.1 秒以上）押します。

> **フォロー：右方向で SW0 を押し続けたら**
> right の中で確認するのは「反対側（SW2）」だけなので、SW0 を押し続けても何も変わりません。同じ方向の SW は無視される作りです。

---

## 13-3. 発展：SW1 の全消灯を追加（asm04_sw01ex）

> **配線図**：[付録 図 5](15_wiring_by_program.md#5-asm04_sw01ex第13章)

- asm04_sw01ex：**SW0 で右方向、SW2 で左方向、SW1 で全消灯**する（asm04_sw01 に SW1 の消灯処理を追加したコード）。

| 押す SW | 判定のしかた | 動き |
|---|---|---|
| SW0 のみ | PDR5 AND **05H** ＝ **04H** | 右方向（LED7 → LED0 の向き）へ順次点灯 |
| SW2 のみ | PDR5 AND **05H** ＝ **01H** | 左方向（LED0 → LED7 の向き）へ順次点灯 |
| SW1 | `btst #1,R0L` → Z ＝ 1（bit1 ＝ 0） | **全消灯**（LED8_DATA ＝ 00）して監視ループへ戻る……はず |
| SW0 と SW2 を同時 | AND 05H ＝ 00H | どちらにも一致しない |

SW1 は、順次点灯の待ち処理の後（right・left の中）で確認します。
- 消灯処理後の **BEQ loop は条件分岐**。Z フラグ次第では監視ループへ戻らない可能性がある。実機で観察する。
- 配布コードを変更せず、実際の分岐条件と動作を確認する。

### asm04_sw01ex.asm

同じファイルが [src/asm04_sw01ex.asm](src/asm04_sw01ex.asm) にあります。

```asm
; asm04_sw01ex.asm（想定ソース：SW0 で右方向、SW2 で左方向、SW1 で全消灯する）
; SW0 ＝ P50（bit0）、SW1 ＝ P51（bit1）、SW2 ＝ P52（bit2）、負論理。SW は 3 個
; 方向はマスク 05H で単独押下を比較する：SW0 のみ ON ＝ 04H、SW2 のみ ON ＝ 01H
; SW1 は BTST #1 で判定し、押されていたら全消灯して監視ループ（loop）へ戻る……つもりのコード。
; 消灯処理の後の BEQ loop は「条件分岐」なので、Z フラグ次第では loop へ戻らない。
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
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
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
        mov.b    #h'c0,R0L       ; h'c0 = b'11000000
        mov.b    R0L,@PCR5       ; P50〜P55 を入力（SW0〜SW5）
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR6       ; ポート 6 を全部入力（P66・P67 ＝ SW6・SW7）
        mov.b    #h'01,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON

loop:   mov.b    @PDR5,R0L
        and.b    #h'05,R0L
        cmp.b    #h'04,R0L       ; SW0 のみ ON？（右方向）
        beq      right
        cmp.b    #h'01,R0L       ; SW2 のみ ON？（左方向）
        beq      left
        bra      loop

kesu:   mov.b    #h'00,R0H       ; ---- SW1：全消灯処理 ----
        mov.b    R0H,@LED8_DATA  ; 点灯パターンを 00（全消灯）に
        jsr      @LED8_ON        ; LED8_ON の最後の pop.l ER0 が Z フラグを決める
        beq      loop            ; Z ＝ 1 のときだけ loop へ（条件分岐）
                                 ; Z ＝ 0 なら下の right へそのまま進んでしまう

right:  jsr      @LED8_ON
        jsr      @timer
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L
        bne      r_save
        mov.b    #h'80,R0L
r_save: mov.b    R0L,@LED8_DATA
        mov.b    @PDR5,R0L       ; 待ち処理の後に SW を確認
        btst     #1,R0L          ; SW1（P51）が押されている？（0 なら Z ＝ 1）
        beq      kesu
        and.b    #h'05,R0L
        cmp.b    #h'01,R0L       ; SW2 のみ ON？（左方向）
        beq      left
        bra      right

left:   jsr      @LED8_ON
        jsr      @timer
        mov.b    @LED8_DATA,R0L
        shll.b   R0L
        bne      l_save
        mov.b    #h'01,R0L
l_save: mov.b    R0L,@LED8_DATA
        mov.b    @PDR5,R0L
        btst     #1,R0L          ; SW1 が押されている？
        beq      kesu
        and.b    #h'05,R0L
        cmp.b    #h'04,R0L       ; SW0 のみ ON？（右方向へ）
        beq      right
        bra      left

; ---- LED8_ON：asm03_led03.asm と同じ（全レジスタを退避・復帰） ----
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

### 実習の解答：BEQ loop で戻らない理由

| 順番 | 処理 | Z フラグ |
|---|---|---|
| ① | right の後半で `mov.b @PDR5,R0L` → SW1 を押していると R0L ＝ FDH など | — |
| ② | `btst #1,R0L` → bit1 ＝ 0 なので Z ＝ 1 → `beq kesu` | 1 |
| ③ | kesu：LED8_DATA ＝ 00 にして `jsr @LED8_ON` | — |
| ④ | LED8_ON の最後の **`pop.l ER0`** は、取り出した ER0 の値でフラグを変える。ER0 には ① の FDH などが入っているので 0 ではない | **0** |
| ⑤ | `beq loop` は Z ＝ 0 なので**分岐しない** → そのまま下の **right** へ進む | — |

シミュレーションでは、SW1 を押すと 1 回だけ全消灯（00）になり、その後 right に入って 80 → 40 → … と**右方向の順次点灯が再開**しました。「消灯して監視ループへ戻る」つもりが、戻らないのです。

> **フォロー：POP もフラグを変える**
> H8 の `pop.l ERn`（＝ `mov.l @SP+,ERn`）は、取り出した値に応じて N・Z フラグを変えます。JSR・RTS はフラグを変えないので、サブルーチンから戻った直後の Z は「サブルーチンの中で最後にフラグを変えた命令」の結果です。呼び出し元の分岐条件として使うのは危険です。

> **フォロー：確実に戻すには**
> 消灯処理の後は、条件分岐ではなく**無条件分岐 `bra loop`** にします。「必ず戻る」ところに BEQ・BNE を使わないのが原則です（配布コードは変更せず、違いを観察するのが実習のねらいです）。

---

## 13-4. 2 つのポートを 1 バイトの SW データにまとめる（SW_SCAN）

```
        mov.b    @PDR5,R0L
        and.b    #h'3f,R0L
        mov.b    @PDR6,R0H
        and.b    #h'c0,R0H
        or.b     R0H,R0L
        not.b    R0L
        mov.b    R0L,@SW8_DATA
```

| 行 | 説明 |
|---|---|
| `mov.b @PDR5,R0L` ／ `and.b #h'3f,R0L` | PDR5 から **bit0〜5** を残す（SW0〜SW5） |
| `mov.b @PDR6,R0H` ／ `and.b #h'c0,R0H` | PDR6 から **bit6・7** を残す（SW6・SW7） |
| `or.b R0H,R0L` ／ `not.b R0L` | **OR で 1 バイトへ結合**し、**NOT で ON ＝ 1 に変換** |
| `mov.b R0L,@SW8_DATA` | **SW8_DATA（FB81H）へ保存**し、比較処理で使う |

![SW_SCAN：2 つのポートを 1 バイトにまとめる](images/h54_sw_scan.svg)

> **フォロー：マスクが「3FH」と「C0H」で重ならない理由**
> 3F ＝ 0011 1111、C0 ＝ 1100 0000 は、ちょうど 8 ビットを分け合っています。それぞれ自分の担当以外を 0 にしてから OR するので、PDR5 の bit6・7（P56・P57）や PDR6 の bit0〜5（内蔵 LED など）の値が混ざりません。

> **フォロー：NOT で正論理にすると何がうれしいか**
> 負論理のままだと「SW3 だけ押した」は F7H、「SW0 だけ」は FEH と、1 の中に 0 が 1 つある形になります。NOT すると 08H・01H のように**押した SW の bit だけが 1** になり、「何も押していない ＝ 00H」も `beq` で簡単に判定できます。

---

## 13-5. 実習：複数 SW による LED パターン制御

> **配線図**：[付録 図 6](15_wiring_by_program.md#6-asm04_sw020304第13章)

| ソース | 内容 |
|---|---|
| asm04_sw02 | PDR5・PDR6 を**別々に判定**。SW0〜6 は隣接 2 灯、SW7 は消灯 |
| asm04_sw03 | **SW_SCAN で 8 ビットに統合**して判定する。同時押しは単独押下の値と一致しない |
| ask_asm04_sw03 | SW_SCAN が空欄の演習ファイル。単独実行せず完成版と処理を比較する |
| asm04_sw04 | SW0〜7 で**複数の点灯パターン**を選択。時間待ち・一部の処理中は入力確認が遅れる場合がある |

### asm04_sw02.asm（別々に判定）

同じファイルが [src/asm04_sw02.asm](src/asm04_sw02.asm) にあります。

```asm
; asm04_sw02.asm（想定ソース：PDR5・PDR6 を別々に判定。SW0〜6 は隣接 2 灯、SW7 は消灯）
;   SW0〜SW5 ＝ P50〜P55（PDR5 の bit0〜5）、SW6・SW7 ＝ P66・P67（PDR6 の bit6・7）、負論理
;   SWn を押すと LEDn と LED(n＋1) が点灯（n ＝ 0〜6）。同時押しは番号の小さい SW が優先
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
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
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
        mov.b    #h'c0,R0L       ; h'c0 = b'11000000
        mov.b    R0L,@PCR5       ; P50〜P55 を入力（SW0〜SW5）
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR6       ; ポート 6 を全部入力（P66・P67 ＝ SW6・SW7）
        mov.b    #h'00,R0L       ; 最初は全消灯
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON

loop:   mov.b    @PDR5,R0L       ; ---- PDR5（SW0〜SW5）を判定 ----
        btst     #0,R0L          ; SW0（P50）が押されている？（0 なら Z ＝ 1）
        beq      sw0
        btst     #1,R0L          ; SW1（P51）が押されている？（0 なら Z ＝ 1）
        beq      sw1
        btst     #2,R0L          ; SW2（P52）が押されている？（0 なら Z ＝ 1）
        beq      sw2
        btst     #3,R0L          ; SW3（P53）が押されている？（0 なら Z ＝ 1）
        beq      sw3
        btst     #4,R0L          ; SW4（P54）が押されている？（0 なら Z ＝ 1）
        beq      sw4
        btst     #5,R0L          ; SW5（P55）が押されている？（0 なら Z ＝ 1）
        beq      sw5
        mov.b    @PDR6,R0L       ; ---- PDR6（SW6・SW7）を判定 ----
        btst     #6,R0L          ; SW6（P66）
        beq      sw6
        btst     #7,R0L          ; SW7（P67）
        beq      sw7
        bra      loop            ; どれも押されていない → 今の点灯のまま

sw0:    mov.b    #h'03,R0L       ; SW0：LED0・LED1 を点灯
        bra      disp
sw1:    mov.b    #h'06,R0L       ; SW1：LED1・LED2 を点灯
        bra      disp
sw2:    mov.b    #h'0c,R0L       ; SW2：LED2・LED3 を点灯
        bra      disp
sw3:    mov.b    #h'18,R0L       ; SW3：LED3・LED4 を点灯
        bra      disp
sw4:    mov.b    #h'30,R0L       ; SW4：LED4・LED5 を点灯
        bra      disp
sw5:    mov.b    #h'60,R0L       ; SW5：LED5・LED6 を点灯
        bra      disp
sw6:    mov.b    #h'c0,R0L       ; SW6：LED6・LED7 を点灯
        bra      disp
sw7:    mov.b    #h'00,R0L       ; SW7：消灯
disp:   mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        bra      loop

; ---- LED8_ON：asm03_led03.asm と同じ（全レジスタを退避・復帰） ----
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

        .end
```

### asm04_sw03.asm（SW_SCAN で統合して判定）

同じファイルが [src/asm04_sw03.asm](src/asm04_sw03.asm) にあります。

```asm
; asm04_sw03.asm（想定ソース：SW_SCAN で 8 ビットに統合して判定。点灯は asm04_sw02 と同じ）
;   SW8_DATA（FB81H）は押した SW の bit が 1。同時押しは単独押下の値（01・02・…・80）と一致しない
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
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
LED8_DATA .equ   h'fb80          ; RAM：8 灯の点灯パターン（点灯させたい bit を 1）
SW8_DATA .equ    h'fb81          ; RAM：8 個の SW の状態（押した SW の bit が 1）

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
        mov.b    #h'c0,R0L       ; h'c0 = b'11000000
        mov.b    R0L,@PCR5       ; P50〜P55 を入力（SW0〜SW5）
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR6       ; ポート 6 を全部入力（P66・P67 ＝ SW6・SW7）
        mov.b    #h'00,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON

loop:   jsr      @SW_SCAN        ; 8 個の SW を 1 バイトにまとめる（押した SW ＝ 1）
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'01,R0L       ; SW0 だけ押されている？
        beq      sw0
        cmp.b    #h'02,R0L       ; SW1 だけ押されている？
        beq      sw1
        cmp.b    #h'04,R0L       ; SW2 だけ押されている？
        beq      sw2
        cmp.b    #h'08,R0L       ; SW3 だけ押されている？
        beq      sw3
        cmp.b    #h'10,R0L       ; SW4 だけ押されている？
        beq      sw4
        cmp.b    #h'20,R0L       ; SW5 だけ押されている？
        beq      sw5
        cmp.b    #h'40,R0L       ; SW6 だけ押されている？
        beq      sw6
        cmp.b    #h'80,R0L       ; SW7 だけ押されている？
        beq      sw7
        bra      loop            ; 押していない・同時押し → 一致しないので何もしない

sw0:    mov.b    #h'03,R0L
        bra      disp
sw1:    mov.b    #h'06,R0L
        bra      disp
sw2:    mov.b    #h'0c,R0L
        bra      disp
sw3:    mov.b    #h'18,R0L
        bra      disp
sw4:    mov.b    #h'30,R0L
        bra      disp
sw5:    mov.b    #h'60,R0L
        bra      disp
sw6:    mov.b    #h'c0,R0L
        bra      disp
sw7:    mov.b    #h'00,R0L
disp:   mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        bra      loop

; ---- SW_SCAN：PDR5 の bit0〜5 と PDR6 の bit6・7 を 1 バイトにまとめる ----
SW_SCAN:
        push.l   ER0
        mov.b    @PDR5,R0L       ; SW0〜SW5（P50〜P55）
        and.b    #h'3f,R0L       ; PDR5 から bit0〜5 を残す
        mov.b    @PDR6,R0H       ; SW6・SW7（P66・P67）
        and.b    #h'c0,R0H       ; PDR6 から bit6・7 を残す
        or.b     R0H,R0L         ; OR で 1 バイトに結合
        not.b    R0L             ; 負論理 → 正論理（押した SW ＝ 1）
        mov.b    R0L,@SW8_DATA   ; SW8_DATA へ保存し、比較処理で使う
        pop.l    ER0
        rts

; ---- LED8_ON：asm03_led03.asm と同じ（全レジスタを退避・復帰） ----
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

        .end
```

### 実習の解答：SW と点灯する LED（asm04_sw02・03 共通）

| 押す SW | LED8_DATA | 点灯する LED |
|---|---|---|
| SW0 | 03H | LED0・LED1 |
| SW1 | 06H | LED1・LED2 |
| SW2 | 0CH | LED2・LED3 |
| SW3 | 18H | LED3・LED4 |
| SW4 | 30H | LED4・LED5 |
| SW5 | 60H | LED5・LED6 |
| SW6 | C0H | LED6・LED7 |
| SW7 | 00H | 全消灯 |

離しても点灯はそのまま残ります（次に SW を押すまで LED8_DATA を書き換えないため）。

### 実習の解答：asm04_sw02 と asm04_sw03 の違い

| | asm04_sw02（別々に判定） | asm04_sw03（SW_SCAN で統合） |
|---|---|---|
| 判定方法 | `btst #n,R0L` で 1 ビットずつ調べる（PDR5 → PDR6 の順） | SW8_DATA を 01H・02H・…・80H と `cmp.b` で比べる |
| 同時押し（例：SW2 と SW5） | 先に調べた **SW2 が優先**されて 0CH | 24H はどれとも**一致しない** → 何もしない |
| 追加・変更のしやすさ | ポートごとに書き分けが必要 | SW_SCAN を通せば 8 個を同じ形で扱える |

シミュレーションでも、SW2 と SW5 の同時押しは asm04_sw02 で 0CH、asm04_sw03 では変化なし、となりました。

> **フォロー：BTST 命令**
> `btst #n,R0L` は R0L の bit n を調べ、**0 なら Z ＝ 1、1 なら Z ＝ 0** にします（値は変えない）。負論理 SW は押すと 0 なので、`btst` → `beq` で「押されていたら分岐」と書けます。AND と CMP を使うより 1 命令少なく、1 個の SW を調べるのに向いています。

### ask_asm04_sw03.asm（SW_SCAN が空欄）

同じファイルが [src/ask_asm04_sw03.asm](src/ask_asm04_sw03.asm) にあります。

```asm
; ask_asm04_sw03.asm（演習用：SW_SCAN の中身が空欄。単独では実行せず、完成版と比較する）
;
SW_SCAN:
        push.l   ER0
        mov.b    @????,R0L       ; (1) SW0〜SW5 のポート
        and.b    #h'??,R0L       ; (2) bit0〜5 を残すマスク
        mov.b    @????,R0H       ; (3) SW6・SW7 のポート
        and.b    #h'??,R0H       ; (4) bit6・7 を残すマスク
        ????     R0H,R0L         ; (5) 2 つを 1 バイトに結合する命令
        ????     R0L             ; (6) 押した SW を 1 にする命令
        mov.b    R0L,@SW8_DATA
        pop.l    ER0
        rts
```

<details><summary>解答（完成版の SW_SCAN）</summary>

| 空欄 | 答え |
|---|---|
| (1) | `PDR5` |
| (2) | `3f`（bit0〜5 を残す） |
| (3) | `PDR6` |
| (4) | `c0`（bit6・7 を残す） |
| (5) | `or.b` |
| (6) | `not.b` |
</details>

### asm04_sw04.asm（8 種類の点灯パターン）

同じファイルが [src/asm04_sw04.asm](src/asm04_sw04.asm) にあります。

```asm
; asm04_sw04.asm（想定ソース：SW0〜SW7 で 8 種類の点灯パターンを選ぶ）
;   SW0 左へ順次／SW1 右へ順次／SW2 交互点滅／SW3 全点滅／SW4 2 灯ずつ左へ／
;   SW5 積み上げ／SW6 2 進数カウント／SW7 停止（全消灯）
;   SW は 1 周（約 0.1 秒）に 1 回だけ確認するので、入力確認が遅れる場合がある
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
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
LED8_DATA .equ   h'fb80          ; RAM：8 灯の点灯パターン（点灯させたい bit を 1）
SW8_DATA .equ    h'fb81          ; RAM：8 個の SW の状態（押した SW の bit が 1）
MODE_DATA .equ   h'fb82          ; RAM：選ばれている点灯モード（0〜7）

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
        mov.b    #h'c0,R0L       ; h'c0 = b'11000000
        mov.b    R0L,@PCR5       ; P50〜P55 を入力（SW0〜SW5）
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR6       ; ポート 6 を全部入力（P66・P67 ＝ SW6・SW7）
        mov.b    #d'7,R0L        ; 最初は停止モード
        mov.b    R0L,@MODE_DATA
        mov.b    #h'00,R0L
        mov.b    R0L,@LED8_DATA

loop:   jsr      @SW_SCAN        ; ---- 入力確認（1 周に 1 回だけ） ----
        mov.b    @SW8_DATA,R0L
        beq      run             ; 何も押していなければ今のモードを続ける
        cmp.b    #h'01,R0L       ; SW0：左へ順次点灯（01 → 02 → … → 80）
        beq      set0
        cmp.b    #h'02,R0L       ; SW1：右へ順次点灯（80 → 40 → … → 01）
        beq      set1
        cmp.b    #h'04,R0L       ; SW2：交互点滅（55 ↔ AA）
        beq      set2
        cmp.b    #h'08,R0L       ; SW3：全点滅（FF ↔ 00）
        beq      set3
        cmp.b    #h'10,R0L       ; SW4：2 灯ずつ左へ（03 → 0C → 30 → C0）
        beq      set4
        cmp.b    #h'20,R0L       ; SW5：積み上げ（01 → 03 → 07 → … → FF → 00）
        beq      set5
        cmp.b    #h'40,R0L       ; SW6：2 進数カウント（00 → 01 → 02 → …）
        beq      set6
        cmp.b    #h'80,R0L       ; SW7：停止（全消灯）
        beq      set7
        bra      run             ; 同時押しは無視

set0:   mov.b    #d'0,R1L       ; モード 0
        mov.b    #h'01,R1H       ; 最初のパターン
        bra      setm
set1:   mov.b    #d'1,R1L       ; モード 1
        mov.b    #h'80,R1H       ; 最初のパターン
        bra      setm
set2:   mov.b    #d'2,R1L       ; モード 2
        mov.b    #h'55,R1H       ; 最初のパターン
        bra      setm
set3:   mov.b    #d'3,R1L       ; モード 3
        mov.b    #h'ff,R1H       ; 最初のパターン
        bra      setm
set4:   mov.b    #d'4,R1L       ; モード 4
        mov.b    #h'03,R1H       ; 最初のパターン
        bra      setm
set5:   mov.b    #d'5,R1L       ; モード 5
        mov.b    #h'01,R1H       ; 最初のパターン
        bra      setm
set6:   mov.b    #d'6,R1L       ; モード 6
        mov.b    #h'00,R1H       ; 最初のパターン
        bra      setm
set7:   mov.b    #d'7,R1L       ; モード 7
        mov.b    #h'00,R1H       ; 最初のパターン
        bra      setm
setm:   mov.b    R1L,@MODE_DATA
        mov.b    R1H,@LED8_DATA
        bra      show            ; 最初のパターンをすぐ表示

run:    mov.b    @MODE_DATA,R0L  ; ---- 今のモードで次のパターンを作る ----
        mov.b    @LED8_DATA,R1L
        cmp.b    #d'0,R0L
        beq      m0
        cmp.b    #d'1,R0L
        beq      m1
        cmp.b    #d'2,R0L
        beq      m2
        cmp.b    #d'3,R0L
        beq      m3
        cmp.b    #d'4,R0L
        beq      m4
        cmp.b    #d'5,R0L
        beq      m5
        cmp.b    #d'6,R0L
        beq      m6
        cmp.b    #d'7,R0L
        beq      m7
        bra      show

m0:     shll.b   R1L             ; 左へ順次
        bne      save
        mov.b    #h'01,R1L
        bra      save
m1:     shlr.b   R1L             ; 右へ順次
        bne      save
        mov.b    #h'80,R1L
        bra      save
m2:     xor.b    #h'ff,R1L       ; 交互点滅：55 ↔ AA
        bra      save
m3:     xor.b    #h'ff,R1L       ; 全点滅：FF ↔ 00
        bra      save
m4:     shll.b   R1L             ; 2 灯ずつ左へ
        shll.b   R1L
        bne      save
        mov.b    #h'03,R1L
        bra      save
m5:     cmp.b    #h'ff,R1L       ; 積み上げ：全部点いたら
        beq      m5z
        shll.b   R1L
        or.b     #h'01,R1L
        bra      save
m5z:    mov.b    #h'00,R1L       ;   全消灯からやり直す
        bra      save
m6:     add.b    #h'01,R1L       ; 2 進数カウント
        bra      save
m7:     mov.b    #h'00,R1L       ; 停止：全消灯
save:   mov.b    R1L,@LED8_DATA
show:   jsr      @LED8_ON        ; ---- 出力と時間待ち ----
        jsr      @timer          ; この約 0.1 秒の間は SW を見ていない
        bra      loop

; ---- SW_SCAN：PDR5 の bit0〜5 と PDR6 の bit6・7 を 1 バイトにまとめる ----
SW_SCAN:
        push.l   ER0
        mov.b    @PDR5,R0L       ; SW0〜SW5（P50〜P55）
        and.b    #h'3f,R0L       ; PDR5 から bit0〜5 を残す
        mov.b    @PDR6,R0H       ; SW6・SW7（P66・P67）
        and.b    #h'c0,R0H       ; PDR6 から bit6・7 を残す
        or.b     R0H,R0L         ; OR で 1 バイトに結合
        not.b    R0L             ; 負論理 → 正論理（押した SW ＝ 1）
        mov.b    R0L,@SW8_DATA   ; SW8_DATA へ保存し、比較処理で使う
        pop.l    ER0
        rts

; ---- LED8_ON：asm03_led03.asm と同じ（全レジスタを退避・復帰） ----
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

### 実習の解答：SW と点灯パターン（シミュレーションで確認）

| SW | モード | LED8_DATA の変化（約 0.1 秒ごと） |
|---|---|---|
| SW0 | 左へ順次点灯 | 01 → 02 → 04 → … → 80 → 01 … |
| SW1 | 右へ順次点灯 | 80 → 40 → 20 → … → 01 → 80 … |
| SW2 | 交互点滅 | 55 ↔ AA |
| SW3 | 全点滅 | FF ↔ 00 |
| SW4 | 2 灯ずつ左へ | 03 → 0C → 30 → C0 → 03 … |
| SW5 | 積み上げ | 01 → 03 → 07 → 0F → … → FF → 00 → 01 … |
| SW6 | 2 進数カウント | 00 → 01 → 02 → 03 → … |
| SW7 | 停止 | 00（全消灯） |

```mermaid
flowchart TD
    A["loop：SW_SCAN"] --> B{"SW8_DATA ＝ 00？"}
    B -->|"はい（押していない）"| R["run：今のモードで次のパターン"]
    B -->|"いいえ"| C{"01・02・…・80 の<br>どれかと一致？"}
    C -->|"はい"| S["MODE_DATA と最初のパターンを設定"]
    C -->|"同時押し"| R
    S --> D["show：LED8_ON → timer（約 0.1 秒）"]
    R --> D
    D --> A
```

> **フォロー：この流れ図の読み方（ソースとの対応）**
> - 「SW8_DATA ＝ 00？」は SW_SCAN の後の `mov.b @SW8_DATA,R0L` ／ `beq run` です。何も押していなければ、今のモードの次のパターンを作ります（run → m0〜m7 → save）。
> - 「どれかと一致？」は `cmp.b #h'01,R0L` ／ `beq set0` … `cmp.b #h'80,R0L` ／ `beq set7` の 8 回の比較です。同時押し（例：09H）はどれとも一致しないので `bra run` へ進み、無視されます。
> - set0〜set7 は MODE_DATA（モード番号）と LED8_DATA（最初のパターン）を書き込み、すぐに show で表示します。
> - どの道を通っても最後は show（LED8_ON → timer）を通って loop に戻るので、SW を見るのは約 0.1 秒に 1 回です。

> **フォロー：入力確認が遅れる理由**
> SW を見るのは loop の先頭の SW_SCAN だけで、その後 LED8_ON と timer（約 0.1 秒）の間は SW を見ていません。待ちの最中に押してすぐ離すと見逃し、押した瞬間からモードが変わるまで最大で約 0.1 秒遅れます。待ち時間を長くするほど反応は鈍くなります。これが、第14章の**割込み**を使う理由の 1 つです。

> **フォロー：押している間はパターンが動かない**
> SW を押したままにすると、毎周「最初のパターンを設定 → 表示」をくり返すので、パターンが進みません。離した次の周から run に入って動き始めます。

> **フォロー：ADD 命令**
> SW6 の 2 進数カウントでは `add.b #h'01,R1L` で 1 を足しています。FF に 1 を足すと 00 に戻ります（8 ビットからあふれた分は C フラグへ）。

---

## 確認問題

**問1** SW6・SW7 の CPU 側信号と CN5 のピン番号を答えてください。

<details><summary>解答</summary>

SW6 ＝ **P66・8 番**、SW7 ＝ **P67・7 番**（どちらもポート 6）。
</details>

**問2** asm04_sw01 で、PDR5 を AND 05H した結果が 01H でした。どの SW が押されていて、どう動きますか。

<details><summary>解答</summary>

bit0 ＝ 1（SW0 は OFF）、bit2 ＝ 0（**SW2 が ON**）。**左方向**へ順次点灯します。
</details>

**問3** asm04_sw01ex で、消灯処理の後の `beq loop` が分岐しないことがあるのはなぜですか。

<details><summary>解答</summary>

BEQ は Z フラグで分岐する条件分岐です。直前の `jsr @LED8_ON` の中で最後に実行される `pop.l ER0` が、取り出した ER0 の値（0 でない）で **Z ＝ 0** にするため、分岐せずに下の処理（right）へ進んでしまいます。確実に戻すなら `bra loop` を使います。
</details>

**問4** SW_SCAN で、PDR5 ＝ FBH、PDR6 ＝ 7FH のとき SW8_DATA はいくつになりますか。どの SW が押されていますか。

<details><summary>解答</summary>

FB AND 3F ＝ 3B、7F AND C0 ＝ 40、3B OR 40 ＝ 7B、NOT 7B ＝ **84H**（1000 0100）。**SW2 と SW7** が押されています。
</details>

**問5** 問4 の状態のとき、asm04_sw03 はどう動きますか。

<details><summary>解答</summary>

84H は 01H・02H・…・80H のどれとも一致しない（同時押し）ので、**何もしません**（点灯は前のまま）。
</details>

**問6** `btst #6,R0L` の結果 Z ＝ 1 になりました。R0L の bit6 はいくつですか。SW6 は押されていますか。

<details><summary>解答</summary>

bit6 ＝ **0**。負論理なので **SW6 は押されています**。
</details>

**問7** asm04_sw04 で、SW を押してからパターンが変わるまで遅れることがあるのはなぜですか。

<details><summary>解答</summary>

SW を確認するのは loop の先頭（SW_SCAN）だけで、LED 表示と約 0.1 秒の時間待ちの間は SW を見ていないためです。
</details>

**問8** ポート 6 の SW6・SW7 に外付けプルアップが必須なのはなぜですか。

<details><summary>解答</summary>

ポート 6 には**プルアップ MOS（内蔵プルアップ）がない**ためです（内蔵プルアップがあるのはポート 1・ポート 5 の一部）。抵抗がないと、離しているときの入力が浮いて値が決まりません。
</details>

---

[← 前の章：外付け LED とシフト命令](12_led_shift.md) ｜ [目次](README.md) ｜ [次の章：割込み処理 →](14_interrupt.md)
