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
