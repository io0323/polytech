; ex2E_blink.asm
; 問題 2-E：点灯待ちだけ 2 倍（点灯 2t・消灯 t、周期 3t）
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR6     .equ    h'ffe9         ; ポート 6 の向き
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
TIME_OFF .equ   d'750000        ; 消灯待ち t
TIME_ON  .equ   d'1500000       ; 点灯待ち 2t（元は TIME_OFF と同じ値）
        mov.b   #h'92,r0l       ; WDT を止める（同じ値を 2 回書く）
        mov.b   r0l,@TCSRWD     ; 1 回目：TCSRWE＝1（書込み許可）
        mov.b   r0l,@TCSRWD     ; 2 回目：WDON＝0（停止）
        mov.b   #h'11,r0l       ; P64（緑）・P60（橙）を出力に
        mov.b   r0l,@PCR6
        mov.b   #h'11,r0l       ; 最初は両方消灯
        mov.b   r0l,@PDR6
loop:   mov.b   #h'11,r0l       ; 両方消灯
        mov.b   r0l,@PDR6
        mov.l   #TIME_OFF,er0   ; 消灯待ち（T1 の前）
T1:     dec.l   #1,er0
        nop
        bne     T1
        mov.b   #h'00,r0l       ; 両方点灯
        mov.b   r0l,@PDR6
        mov.l   #TIME_ON,er0    ; 点灯待ち（T2 の前）← ここだけ 2 倍
T2:     dec.l   #1,er0
        nop
        bne     T2
        bra     loop

        .end
