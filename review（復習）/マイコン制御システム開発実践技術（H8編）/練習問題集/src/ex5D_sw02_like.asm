; ex5D_sw02_like.asm
; 問題 5-D（ポートごとに判定する版）：先に見つかった SW を優先
; 押した SW と同じ番号の LED を 1 つ点灯する。
; SW0 と SW6 を同時に押すと、先に調べる PDR5 で SW0 が見つかり LED0 が点灯する。
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR1     .equ    h'ffe4         ; ポート 1 の向き（1＝出力）
PCR5     .equ    h'ffe8         ; ポート 5 の向き
PCR6     .equ    h'ffe9         ; ポート 6 の向き
PCR7     .equ    h'ffea         ; ポート 7 の向き
PDR1     .equ    h'ffd4         ; ポート 1 のデータ（外付け LED0〜2・4〜7）
PDR5     .equ    h'ffd8         ; ポート 5 のデータ（外付け SW0〜5）
PDR6     .equ    h'ffd9         ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
PDR7     .equ    h'ffda         ; ポート 7 のデータ（外付け LED3 ＝ P70）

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
        mov.b   #h'f7,r0l       ; P17〜P14・P12〜P10 を出力に（P13 はない）
        mov.b   r0l,@PCR1
        mov.b   #h'01,r0l       ; P70（LED3）を出力に
        mov.b   r0l,@PCR7
        mov.b   #h'00,r0l       ; 最初は全消灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        mov.b   #h'00,r0l       ; ポート 5 は入力（SW0〜5）
        mov.b   r0l,@PCR5
        mov.b   #h'00,r0l       ; ポート 6 は入力（SW6・SW7。内蔵 LED は使わない）
        mov.b   r0l,@PCR6
loop:   mov.b   @PDR5,r1l       ; 先にポート 5（SW0〜5）を調べる
        btst    #0,r1l          ; bit が 0（押下）なら Z＝1
        beq     sw0
        btst    #1,r1l
        beq     sw1
        btst    #2,r1l
        beq     sw2
        btst    #3,r1l
        beq     sw3
        btst    #4,r1l
        beq     sw4
        btst    #5,r1l
        beq     sw5
        mov.b   @PDR6,r1l       ; 見つからなければポート 6（SW6・7）
        btst    #6,r1l
        beq     sw6
        btst    #7,r1l
        beq     sw7
        bra     loop
sw0:    mov.b   #h'01,r0l       ; SW0 → LED0
        bra     show
sw1:    mov.b   #h'02,r0l       ; SW1 → LED1
        bra     show
sw2:    mov.b   #h'04,r0l       ; SW2 → LED2
        bra     show
sw3:    mov.b   #h'08,r0l       ; SW3 → LED3
        bra     show
sw4:    mov.b   #h'10,r0l       ; SW4 → LED4
        bra     show
sw5:    mov.b   #h'20,r0l       ; SW5 → LED5
        bra     show
sw6:    mov.b   #h'40,r0l       ; SW6 → LED6
        bra     show
sw7:    mov.b   #h'80,r0l       ; SW7 → LED7
        bra     show
show:   mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        bra     loop

; ---- LED8_ON：LED8_DATA（点灯＝1）を外付け LED0〜7 に表示 ----
LED8_ON:
        push.l  er0
        mov.b   @LED8_DATA,r0l
        not.b   r0l             ; 負論理にする（点灯＝0）
        mov.b   r0l,@PDR1       ; LED0〜2・4〜7（bit3 は端子なし）
        shlr.b  r0l
        shlr.b  r0l
        shlr.b  r0l             ; bit3 を bit0 へ
        mov.b   r0l,@PDR7       ; LED3（P70）
        pop.l   er0
        rts

; ---- RAM の変数（ユーザ RAM の先頭） ----
        .section B,data,locate=h'fb80
LED8_DATA:
        .res.b  1               ; LED の論理マスク（点灯＝1）

        .end
