; ex2D_led_seq.asm
; 問題 2-D：PDR6 に 11・10・01・00 を順に書く（ステップ実行で 1 つずつ確認）
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR6     .equ    h'ffe9         ; ポート 6 の向き
PDR6     .equ    h'ffd9         ; ポート 6 のデータ（内蔵 LED・SW6・SW7）

TIME_CNT .equ    d'750000       ; 待ちループの回数（約 0.5 秒の目安）

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset    ; リセットベクタ

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
_PowerON_Reset:
        mov.l    #h'ff80,sp
        ldc.b    #CCR_Init,ccr
        jsr      @_main

_loop:
        bra      _loop    ; BRAnch

        .section P,code,locate=h'0800
_main:
        mov.b   #h'92,r0l       ; WDT を止める（同じ値を 2 回書く）
        mov.b   r0l,@TCSRWD     ; 1 回目：TCSRWE＝1（書込み許可）
        mov.b   r0l,@TCSRWD     ; 2 回目：WDON＝0（停止）
        mov.b   #h'11,r0l       ; P64（緑）・P60（橙）を出力に
        mov.b   r0l,@PCR6
        mov.b   #h'11,r0l       ; 最初は両方消灯
        mov.b   r0l,@PDR6
loop:   mov.b   #h'11,r0l       ; 両方消灯
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'10,r0l       ; 橙だけ
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'01,r0l       ; 緑だけ
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'00,r0l       ; 両方点灯
        mov.b   r0l,@PDR6
        jsr     @timer
        bra     loop

; ---- timer：約 0.5 秒待つ（ER0 は保存・復帰する） ----
timer:  push.l  er0
        mov.l   #TIME_CNT,er0
T1:     dec.l   #1,er0
        nop
        bne     T1
        pop.l   er0
        rts

        .end
