; ex6_wkp.asm
; 問題 6-A〜6-E：SW0 を離すたびに WKP 割込みで緑 LED を切り替える（橙はメインで点滅）
; 6-A：H'0024 に wkp の番地を置く
; 6-B：IEGR2 bit0＝1 → 立上り（SW0 を離したとき）
; 6-C：PMR5 bit0＝1、IENR1＝H'20、CCR の I＝0
; 6-D・6-E：wkp の PUSH.L／POP.L を外すと、戻ったあと ER0 が壊れる
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR5     .equ    h'ffe8         ; ポート 5 の向き
PCR6     .equ    h'ffe9         ; ポート 6 の向き
PDR6     .equ    h'ffd9         ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
PMR5     .equ    h'ffe1         ; ポート 5 の機能選択（bit0：P50 を WKP0 に）
IEGR2    .equ    h'fff3         ; WKP のエッジ選択（bit0：0＝立下り、1＝立上り）
IENR1    .equ    h'fff4         ; 割込み許可（bit5：IENWP）
IWPR     .equ    h'fff8         ; WKP 割込み要求フラグ（bit0：IWPF0）

TIME_CNT .equ    d'750000       ; 待ちループの回数（約 0.5 秒の目安）

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset    ; リセットベクタ

        .section $vect18,data,locate=h'0024
        .data.w  wkp               ; WKP 割込みのベクタ（6-A）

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
        mov.b   #h'10,r0l       ; 緑の状態：消灯（bit4＝1）
        mov.b   r0l,@G_STATE
        mov.b   #h'01,r0l       ; 6-C：P50 を WKP0 端子に
        mov.b   r0l,@PMR5
        mov.b   #h'01,r0l       ; 6-B：WKP0 は立上り（SW0 を離したとき）
        mov.b   r0l,@IEGR2
        bclr    #0,@IWPR:8      ; 設定中に立ったフラグを消す
        mov.b   #h'20,r0l       ; 6-C：IENWP＝1（WKP 割込みを許可）
        mov.b   r0l,@IENR1
        andc    #h'7f,ccr       ; 6-C：I＝0（CPU が割込みを受け付ける）
loop:   mov.b   @G_STATE,r0l    ; 橙点灯（bit0＝0）＋緑の状態
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   @G_STATE,r0l
        or.b    #h'01,r0l       ; 橙消灯（bit0＝1）＋緑の状態
        mov.b   r0l,@PDR6
        jsr     @timer
        bra     loop

; ---- wkp：WKP 割込み処理（SW0 を離すたびに緑を反転） ----
wkp:    push.l  er0             ; 6-E：入った直後に保存
        bclr    #0,@IWPR:8      ; 要求フラグを消す（消さないと戻るたびに再び割込み）
        mov.b   @G_STATE,r0l
        xor.b   #h'10,r0l       ; 緑の点灯／消灯を反転
        mov.b   r0l,@G_STATE
        mov.b   #h'20,r0l
        mov.b   r0l,@IENR1      ; IENR1 へ H'20（6-D：ここで R0L＝20 になる）
        pop.l   er0             ; 6-E：RTE の直前に復帰
        rte

; ---- timer：約 0.5 秒待つ（ER0 は保存・復帰する） ----
timer:  push.l  er0
        mov.l   #TIME_CNT,er0
T1:     dec.l   #1,er0
        nop
        bne     T1
        pop.l   er0
        rts

; ---- RAM の変数（ユーザ RAM の先頭） ----
        .section B,data,locate=h'fb80
G_STATE:
        .res.b  1               ; 緑 LED の状態（bit4：0＝点灯、1＝消灯）

        .end
