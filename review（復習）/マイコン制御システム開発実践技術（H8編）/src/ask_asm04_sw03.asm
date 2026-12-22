; ask_asm04_sw03.asm（演習用：SW_SCAN の中身が空欄。単独では実行せず、完成版と比較する）
;
SW_SCAN:
        push.l   ER0
        mov.b    @????,R0L       ; (1) SW0〜SW5 のポート
        and.b    #h'??,R0L       ; (2) bit0〜5 を残すマスク
        mov.b    @????,R0H       ; (3) SW6・SW7 のポート
        and.b    #h'??,R0H       ; (4) bit6・7 を残すマスク
        ????     R0H,R0L         ; (5) 2 つを 1 バイトに結合する命令
        ????     R0L             ; (6) 押した SW を 1 にする命令
        mov.b    R0L,@SW8_DATA
        pop.l    ER0
        rts
