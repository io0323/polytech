; asm02_sw01.asm
; 外付け SW2 個を使用する
; 使用端子：P50、P52
; 負論理接続
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR5     .equ    h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5     .equ    h'FFD8          ; GPIO_5
PCR6     .equ    h'FFE9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6     .equ    h'FFD9          ; GPIO_6

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コンディションコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'11,R0L       ; h'11 = b'00010001
        mov.b    R0L,@PCR6       ; PDR6-4,0bit を出力に設定
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        bld      #2,R0L          ; R0L の bit2（SW2）を C フラグへ
        bst      #4,R0L          ; C フラグを R0L の bit4 へ（SW2 → 緑 LED の位置）
        mov.b    R0L,@PDR6       ; 負論理接続 LED（PDR6）に R0L のデータを出力

        bra      loop
        .end
