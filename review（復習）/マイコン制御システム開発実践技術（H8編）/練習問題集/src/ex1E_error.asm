; ex1E_error.asm
; 問題 1-E：わざとビルドエラーを出す（実機へ転送しない）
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
        bra      _loopx   ; ← 存在しないラベル（確認後 _loop に戻す）

        .section P,code,locate=h'0800
_main:
        rts

        .end
