; ex2F_stack.asm
; 問題 2-F：BSR・PUSH.L・POP.L・RTS と SP（シミュレータで確認）
; SP＝H'FF80 の状態で BSR を実行するため、リセット処理の中で試す。
; 戻り番地は実際の番地になる（問題の H'0810 は仮の値）。
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset    ; リセットベクタ

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
_PowerON_Reset:
        mov.l    #h'ff80,sp      ; SP = FF80
        ldc.b    #CCR_Init,ccr
        mov.l    #h'12345678,er0
        bsr      sub             ; BSR 直後  SP = FF7E（戻り番地 2 バイト）
        jsr      @_main

_loop:
        bra      _loop    ; BRAnch

        .section P,code,locate=h'0800
_main:
        rts

; ---- sub：ER0 を積んで戻す ----
sub:    push.l  er0             ; PUSH.L 直後 SP = FF7A（FF7A〜FF7D に 12 34 56 78）
        pop.l   er0             ; POP.L 直後  SP = FF7E
        rts                     ; RTS 直後    SP = FF80

        .end
