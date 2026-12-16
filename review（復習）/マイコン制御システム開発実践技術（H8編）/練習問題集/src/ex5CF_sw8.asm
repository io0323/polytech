; ex5CF_sw8.asm
; 問題 5-C・5-E・5-F：SW8_DATA で判定、SW7 で交互 4 灯（BRA で必ず戻る）
; SW0 だけ → 全点灯、SW7 だけ → LED0・2・4・6（5-F。元は H'00＝消灯）
; 5-C：表示後は BEQ ではなく BRA で戻る
; 5-E：SW8_READ が PDR5・PDR6 を 1 バイトにまとめる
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
loop:   jsr     @SW8_READ       ; R0L = SW8_DATA（押下＝1）
        cmp.b   #h'01,r0l       ; SW0 だけ
        beq     pat0
        cmp.b   #h'80,r0l       ; SW7 だけ
        beq     pat7
        bra     loop
pat0:   mov.b   #h'ff,r0l       ; 全点灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        bra     loop
pat7:   mov.b   #h'55,r0l       ; 5-F：LED0・2・4・6（元は #h'00）
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        bra     loop            ; 5-C：BEQ loop ではなく BRA loop

; ---- SW8_READ：SW0〜7 を 1 バイトにまとめて R0L と SW8_DATA へ（押下＝1） ----
SW8_READ:
        push.l  er1
        mov.b   @PDR5,r0l
        and.b   #h'3f,r0l       ; SW5〜SW0（P55〜P50）
        mov.b   @PDR6,r1l
        and.b   #h'c0,r1l       ; SW7・SW6（P67・P66）
        or.b    r1l,r0l         ; 負論理のまま 1 バイトに
        not.b   r0l             ; 押下＝1 にする
        mov.b   r0l,@SW8_DATA
        pop.l   er1
        rts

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
SW8_DATA:
        .res.b  1               ; SW0〜7（押下＝1）

        .end
