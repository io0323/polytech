; asm04_sw01ex.asm（想定ソース：SW0 で右方向、SW2 で左方向、SW1 で全消灯する）
; SW0 ＝ P50（bit0）、SW1 ＝ P51（bit1）、SW2 ＝ P52（bit2）、負論理。SW は 3 個
; 方向はマスク 05H で単独押下を比較する：SW0 のみ ON ＝ 04H、SW2 のみ ON ＝ 01H
; SW1 は BTST #1 で判定し、押されていたら全消灯して監視ループ（loop）へ戻る……つもりのコード。
; 消灯処理の後の BEQ loop は「条件分岐」なので、Z フラグ次第では loop へ戻らない。
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）
PCR7     .equ    h'ffea          ; ポート 7 の入出力設定
PDR7     .equ    h'ffda          ; ポート 7 のデータ（LED3 ＝ P70）
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
LED8_DATA .equ   h'fb80          ; RAM：8 灯の点灯パターン（点灯させたい bit を 1）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f7,R0L       ; h'f7 = b'11110111
        mov.b    R0L,@PCR1       ; P10〜P12・P14〜P17 を出力（P13 は存在しない）
        mov.b    #h'01,R0L
        mov.b    R0L,@PCR7       ; P70 を出力
        mov.b    #h'c0,R0L       ; h'c0 = b'11000000
        mov.b    R0L,@PCR5       ; P50〜P55 を入力（SW0〜SW5）
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR6       ; ポート 6 を全部入力（P66・P67 ＝ SW6・SW7）
        mov.b    #h'01,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON

loop:   mov.b    @PDR5,R0L
        and.b    #h'05,R0L
        cmp.b    #h'04,R0L       ; SW0 のみ ON？（右方向）
        beq      right
        cmp.b    #h'01,R0L       ; SW2 のみ ON？（左方向）
        beq      left
        bra      loop

kesu:   mov.b    #h'00,R0H       ; ---- SW1：全消灯処理 ----
        mov.b    R0H,@LED8_DATA  ; 点灯パターンを 00（全消灯）に
        jsr      @LED8_ON        ; LED8_ON の最後の pop.l ER0 が Z フラグを決める
        beq      loop            ; Z ＝ 1 のときだけ loop へ（条件分岐）
                                 ; Z ＝ 0 なら下の right へそのまま進んでしまう

right:  jsr      @LED8_ON
        jsr      @timer
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L
        bne      r_save
        mov.b    #h'80,R0L
r_save: mov.b    R0L,@LED8_DATA
        mov.b    @PDR5,R0L       ; 待ち処理の後に SW を確認
        btst     #1,R0L          ; SW1（P51）が押されている？（0 なら Z ＝ 1）
        beq      kesu
        and.b    #h'05,R0L
        cmp.b    #h'01,R0L       ; SW2 のみ ON？（左方向）
        beq      left
        bra      right

left:   jsr      @LED8_ON
        jsr      @timer
        mov.b    @LED8_DATA,R0L
        shll.b   R0L
        bne      l_save
        mov.b    #h'01,R0L
l_save: mov.b    R0L,@LED8_DATA
        mov.b    @PDR5,R0L
        btst     #1,R0L          ; SW1 が押されている？
        beq      kesu
        and.b    #h'05,R0L
        cmp.b    #h'04,R0L       ; SW0 のみ ON？（右方向へ）
        beq      right
        bra      left

; ---- LED8_ON：asm03_led03.asm と同じ（全レジスタを退避・復帰） ----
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

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
