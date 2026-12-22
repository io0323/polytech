; asm03_led03ex.asm
;タイマサブルーチンを、任意に時間が変更できる形にする。
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR1     .equ    H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1     .equ    H'FFD4          ; GPIO_1
PCR7     .equ    H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7     .equ    H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
TIME_DATA .equ   H'FB81
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80, sp     ; スタックポインタの設定
        ldc.b    #CCR_Init, ccr  ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウオッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #b'00000001,R0L ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続

rest:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
loop:   jsr      @LED8_ON
        mov.b    #d'5,R0L        ; 0.5 秒の時間待ちをしたい
        mov.b    R0L,@TIME_DATA  ; 時間データを TIME_DATA にセット
        jsr      @timer_val      ; 任意時間待ち
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか?）
        bne      loop            ;   等しくなければ loop へジャンプ
        bra      rest            ; 再度 LED の点灯データをセット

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

timer_val:
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを任意の回数繰返す。
        mov.b    @TIME_DATA,R0L  ; 任意の回数：TIME_DATA
T_val:  jsr      @timer
        dec.b    R0L
        bne      T_val
        pop.l    ER0
        rts

timer:  push.l   ER0             ;10 ステート：1 回
        mov.l    #d'150000,ER0   ; 6 ステート：1 回
T1:     dec.l    #1,ER0          ; 2 ステート：繰返し
        nop                      ; 2 ステート：繰返し
        bne      T1              ; 4 ステート：繰返し
        pop.l    ER0             ;10 ステート：1 回
        rts

        .section USER_DATA,data,locate=h'FB80   ; FB80 番地以降の領域を
                                                ; データエリアとして確保。
;       .data.b  h'55            ; .data 命令を用いて初期値を設定しなくても、
                                 ; 領域としては確保されている。
        .end

;ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
;その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
;よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;配線については、マイコンボードの配線図（回路図）を参照のこと。

;PDR1 と PDR7 を使って 8 ビット出力をする
;
;レジスタ □□□□■□□□
;          PPPPPPPP
;          DDDDDDDD
;          RRRRRRRR
;          11117111
;          76540210
;
;LED       ○○○○○○○○
;          76543210
