; ask_asm03_led03.asm（演習用の部分コード：単独では実行できない）
; asm03_led03.asm の順次点灯の部分と照合し、空欄（????）を埋める
;
loop:   jsr      @????           ; (1) LED8_DATA を LED へ出力するサブルーチン
        jsr      @timer
        mov.b    @????,R0L       ; (2) 点灯パターンを読む RAM
        ????     R0L             ; (3) 1 の位置を左へ移す命令
        bne      next
        mov.b    #h'??,R0L       ; (4) 端を越えたときの初期パターン
next:   mov.b    R0L,@LED8_DATA
        bra      loop

LED8_ON:
        push.l   ER0
        mov.b    @LED8_DATA,R0L
        ????     R0L             ; (5) 負論理に変換する命令
        mov.b    R0L,@PDR1
        shlr.b   R0L
        shlr.b   R0L
        shlr.b   R0L
        mov.b    R0L,@????       ; (6) LED3（P70）のデータレジスタ
        pop.l    ER0
        rts
