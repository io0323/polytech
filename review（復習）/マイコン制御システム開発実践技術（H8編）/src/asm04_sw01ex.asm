; asm04_sw01ex.asm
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
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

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

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'07,R0L       ; PDR5 の情報を h'07 でマスク処理する
        cmp.b    #h'06,R0L       ; h'06 と PDR5 を比較
        beq      right           ; PDR50 の SW が押されていたら right（右シフト）へジャンプ
        cmp.b    #h'03,R0L       ; h'03 と PDR5 を比較
        beq      left            ; PDR52 の SW が押されていたら left（左シフト）へジャンプ
        cmp.b    #h'05,R0L       ; h'05 と PDR5 を比較
        beq      off             ; PDR51 の SW が押されていたら off（消灯）へジャンプ
        bra      loop            ; 再度 SW の状態をチェック

right:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'06,R0L       ; PDR50 以外の SW を評価
        cmp.b    #h'06,R0L       ; 右シフト以外の SW が押されていたら、
        bne      loop            ; loop へジャンプ（bne：等しくなければジャンプ）
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（右端にたどり着いたか？）
        bne      r_loop          ;   等しくなければ r_loop へジャンプ
        bra      right           ; 再度 LED の点灯データをセット

left:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'03,R0L       ; PDR52 以外の SW を評価
        cmp.b    #h'03,R0L       ; 左シフト以外の SW が押されていたら、
        bne      loop            ; loop へジャンプ（bne：等しくなければジャンプ）
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      l_loop          ;   等しくなければ l_loop へジャンプ
        bra      left           ; 再度 LED の点灯データをセット

off:    mov.b    #b'00000000,R0L ; 消灯データ
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON        ; 消灯処理
        bra      loop            ; 消灯処理が済んだら、スイッチ監視ループへ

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
