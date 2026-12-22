; ask_asm03_led03.asm（部分コード：単独でビルド・実行しない）
;
rest:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
loop:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか?）
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット
