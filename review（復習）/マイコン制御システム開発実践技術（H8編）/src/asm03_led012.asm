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
