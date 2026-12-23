; test_sw8_monitor.asm（確認用：SW0〜SW7 の入力をそのまま LED0〜LED7 に表示する）
;   押していないのに点いている LED → その番号の SW の端子が L（配線・ピン番号を確認）
;   押しても点かない LED → その SW が端子につながっていない
;   違う番号の LED が点く → 別のピンに挿している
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

loop:   jsr      @SW_SCAN        ; SW の状態を SW8_DATA へ（押した SW の bit ＝ 1）
        mov.b    @SW8_DATA,R0L
        mov.b    R0L,@LED8_DATA  ; そのまま LED に表示する
        jsr      @LED8_ON        ; SWn を押すと LEDn が点灯
        bra      loop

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
