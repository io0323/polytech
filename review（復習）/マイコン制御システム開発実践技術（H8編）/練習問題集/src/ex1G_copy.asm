; ex1G_copy.asm
; 問題 1-G：MOV は値のコピー（シミュレータで確認）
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
        mov.b   #h'01,r0l       ; R0L = 01
        mov.b   r0l,r1l         ; R1L = 01（コピー）
        mov.b   #h'02,r0l       ; R0L = 02（R1L は 01 のまま）
        rts

        .end
