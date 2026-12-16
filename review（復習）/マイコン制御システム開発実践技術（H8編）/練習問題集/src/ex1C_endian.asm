; ex1C_endian.asm
; 問題 1-C：ビッグエンディアンと .B・.W・.L（シミュレータで確認）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset    ; リセットベクタ

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
_PowerON_Reset:
        mov.l    #h'ff80,sp
        ldc.b    #CCR_Init,ccr
        jsr      @_main

_loop:
        bra      _loop    ; BRAnch

        .section P,code,locate=h'0800
_main:
        mov.l   #h'12345678,er0
        mov.l   er0,@h'fb80     ; FB80〜FB83 に 12 34 56 78
        mov.b   @h'fb80,r1l     ; .B → R1L = 12
        mov.w   @h'fb80,r2      ; .W → R2  = 1234
        mov.l   @h'fb80,er3     ; .L → ER3 = 12345678
        rts

        .end
