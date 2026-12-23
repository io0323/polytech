; asm04_sw04_fix2.asm
;   ＊fix2：P54・P55・P66・P67（SW4〜SW7）が基板のモータ制御回路と共用で、
;     SW を押しても H のまま／離しても L のまま、になる環境向けの修正版。
;     SW4〜SW7 を無視し、SW0〜SW3（P50〜P53、CN5 の 16〜13 番）だけで判定する。
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR6      .equ   h'ffe9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6      .equ   h'ffd9          ; GPIO_6
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
SW8_DATA  .equ   H'FB81
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA と SW8_DATA という、それぞれ 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
        mov.b    #b'00010001,R0L ; PDR60,64 は出力に設定（オンボード LED）
        mov.b    R0L,@PCR6       ; PDR66,67 に SW を負論理接続

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'01,R0L       ; SW0 を評価
        beq      PAT0            ; SW0 が押されていたら PAT0 へジャンプ
        cmp.b    #h'02,R0L       ; SW1 を評価
        beq      PAT1            ; SW1 が押されていたら PAT1 へジャンプ
        cmp.b    #h'04,R0L       ; SW2 を評価
        beq      PAT2            ; SW2 が押されていたら PAT2 へジャンプ
        cmp.b    #h'08,R0L       ; SW3 を評価
        beq      PAT3            ; SW3 が押されていたら PAT3 へジャンプ
        cmp.b    #h'10,R0L       ; SW4 を評価
        beq      PAT4            ; SW4 が押されていたら PAT4 へジャンプ
        cmp.b    #h'20,R0L       ; SW5 を評価
        beq      PAT5            ; SW5 が押されていたら PAT5 へジャンプ
        cmp.b    #h'40,R0L       ; SW6 を評価
        beq      PAT6            ; SW6 が押されていたら PAT6 へジャンプ
        cmp.b    #h'80,R0L       ; SW7 を評価
        beq      PAT7            ; SW7 が押されていたら PAT7 へジャンプ
;       beq      PAT07:16        ; 相対アドレスのサイズを拡張したら、
                                 ; 直接ジャンプも可能。（-32768〜32767 まで）

        bra      loop            ; SW の状態をチェック

PAT0:   jmp      @PAT00
PAT1:   jmp      @PAT01
PAT2:   jmp      @PAT02
PAT3:   jmp      @PAT03
PAT4:   jmp      @PAT04
PAT5:   jmp      @PAT05
PAT6:   jmp      @PAT06
PAT7:   jmp      @PAT07

PAT00:  mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        bra      loop            ; 再度 SW の状態をチェック

PAT01:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit01          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（右端にたどり着いたか？）
        bne      r_loop          ;   等しくなければ r_loop へジャンプ
        bra      PAT01           ; 再度 LED の点灯データをセット
exit01: jmp      @loop

PAT02:  mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit02          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      l_loop          ;   等しくなければ l_loop へジャンプ
        bra      PAT02           ; 再度 LED の点灯データをセット
exit02: jmp      @loop

PAT03:  mov.b    #b'00011000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
o_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit03          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        mov.b    R0L,R0H
        and.b    #h'f0,R0H
        shll.b   R0H
        and.b    #h'0f,R0L
        shlr.b   R0L
        or.b     R0H,R0L
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      o_loop          ;   等しくなければ o_loop へジャンプ（open loop）
        bra      PAT03           ; 再度 LED の点灯データをセット
exit03: jmp      @loop

PAT04:  mov.b    #b'10000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
c_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit04          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        mov.b    R0L,R0H
        and.b    #h'f0,R0H
        shlr.b   R0H
        and.b    #h'0f,R0L
        shll.b   R0L
        or.b     R0H,R0L
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'18,R0L       ; 中央に集まったか？
        beq      single
        bra      c_loop
exit04: jmp      @loop
single: mov.b    #h'18,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s
        bra      PAT04           ; 再度 LED の点灯データをセット

PAT05:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_lp:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit05          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'01,R0L       ; h'01 と R0L を比較（右端にたどり着いたか？）
        bne      r_lp            ;   等しくなければ r_lp へジャンプ

        mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_lp:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'80,R0L       ; h'80 と R0L を比較（左端にたどり着いたか？）
        bne      l_lp            ;   等しくなければ l_lp へジャンプ
        bra      PAT05           ; 再度 LED の点灯データをセット
exit05: jmp      @loop

PAT06:  mov.b    #b'11110000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    #b'00001111,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit06          ; SW が押されていたら loop へジャンプ
        bra      PAT06
exit06: jmp      @loop

PAT07:  mov.b    #b'11111111,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit07          ; SW が押されていたら loop へジャンプ
        bra      PAT07
exit07: jmp      @loop

SW_SCAN:                         ; PDR50-55, PDR66-67 に接続された負論理接続 SW からの
                                 ; データを、SW8_DATA に正論理に変換して格納する。
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @PDR5,R0L
        and.b    #b'00111111,R0L
        mov.b    @PDR6,R0H
        and.b    #b'11000000,R0H
        or.b     R0H,R0L
        not.b    R0L
        and.b    #b'00001111,R0L ; fix2：SW0〜SW3 だけ残す（SW4〜SW7 は無視）
        mov.b    R0L,@SW8_DATA

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

timer1s:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ; 10 ステート：1 回
        mov.l    #d'150000,ER0   ;  6 ステート：1 回
T1:     dec.l    #1,ER0          ;  2 ステート：繰返し
        nop                      ;  2 ステート：繰返し
        bne      T1              ;  4 ステート：繰返し
        pop.l    ER0             ; 10 ステート：1 回
        rts

        .end
;
; ポート 5 と 6 を使って 8 ビットデータを入力する
;
; レジスタ  ■■□□□□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           66555555
;           76543210
;
; SW        ○○○○○○○○
;           76543210
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
