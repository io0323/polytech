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
