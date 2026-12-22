; asm04_sw01ex.asm（想定ソース：asm04_sw01 に SW1 の消灯処理を追加）
; SW1 ＝ P51（bit1）を押すと全消灯して監視ループへ戻る……つもりのコード。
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
        and.b    #h'11,R0L
        cmp.b    #h'10,R0L       ; SW0 のみ ON？
        beq      right
        cmp.b    #h'01,R0L       ; SW4 のみ ON？
        beq      left
        bra      loop

kesu:   mov.b    #h'00,R0H       ; ---- SW1：消灯処理 ----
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
        and.b    #h'11,R0L
        cmp.b    #h'01,R0L       ; SW4 のみ ON？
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
        and.b    #h'11,R0L
        cmp.b    #h'10,R0L       ; SW0 のみ ON？
        beq      right
        bra      left

; ---- LED8_ON：LED8_DATA（1 ＝ 点灯）を負論理にして PDR1 と PDR7 へ出力 ----
LED8_ON:
        push.l   ER0             ; 呼び出し元の ER0 を保護
        mov.b    @LED8_DATA,R0L  ; 点灯パターン（正論理）を読む
        not.b    R0L             ; 負論理に変換（点灯させる bit を 0 に）
        mov.b    R0L,@PDR1       ; LED0〜2・LED4〜7 へ（P13 はないので bit3 は端子に出ない）
        shlr.b   R0L             ; 3 回右シフトして、
        shlr.b   R0L             ;   元の bit3（LED3）を
        shlr.b   R0L             ;   bit0 へ移す
        mov.b    R0L,@PDR7       ; LED3（P70）へ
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
