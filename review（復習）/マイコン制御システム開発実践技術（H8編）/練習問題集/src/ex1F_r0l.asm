; ex1F_r0l.asm
; 問題 1-F：RTS のあとも R0L は残る（シミュレータで確認）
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
        mov.b   #h'5a,r0l       ; 追加した行：R0L = 5A
        rts                     ; 戻ったあとも R0L = 5A のまま

        .end
