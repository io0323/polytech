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
