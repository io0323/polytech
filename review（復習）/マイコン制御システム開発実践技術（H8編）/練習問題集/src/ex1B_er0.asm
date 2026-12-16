; ex1B_er0.asm
; 問題 1-B：ER0・E0・R0H・R0L（シミュレータで確認）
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
        mov.l   #h'12345678,er0 ; ER0 = 12345678（E0=1234、R0H=56、R0L=78）
        mov.b   #h'ab,r0h       ; R0H だけ変える → ER0 = 1234AB78
        rts

        .end
