; ex3C_sw4.asm
; 問題 3-C：SW4 が ON なら両方点灯、OFF なら両方消灯（SW0 は無視）
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR5     .equ    h'ffe8         ; ポート 5 の向き
PCR6     .equ    h'ffe9         ; ポート 6 の向き
PDR5     .equ    h'ffd8         ; ポート 5 のデータ（外付け SW0〜5）
PDR6     .equ    h'ffd9         ; ポート 6 のデータ（内蔵 LED・SW6・SW7）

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
        mov.b   #h'00,r0l       ; ポート 5 はすべて入力（外付け SW）
        mov.b   r0l,@PCR5
loop:   mov.b   @PDR5,r0l
        and.b   #h'10,r0l       ; SW4（bit4）だけ残す
        cmp.b   #h'00,r0l       ; SW4 が ON（0）か？
        beq     on
        mov.b   #h'11,r0l       ; SW4 OFF → 両方消灯
        mov.b   r0l,@PDR6
        bra     loop
on:     mov.b   #h'00,r0l       ; SW4 ON → 両方点灯
        mov.b   r0l,@PDR6
        bra     loop

        .end
